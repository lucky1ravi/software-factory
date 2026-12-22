"""Agent 4's fixed checks, and how a prototype goes through the factory."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from conftest import RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import load_factory, load_workflow
from factory.documents import requirements
from factory.messages import Messages
from factory.written_tests import Bench as Player
from factory.written_tests import score_written

REPO = Path(__file__).parents[2]
FACTORY = load_factory(REPO)
AGENT_4 = "prototype-builder"
PRD = """# Cancel a class

## Users
- Gym member (also on a phone): cancels a class.
- Trainer: sees who comes.

## Requirements

### REQ-1: Cancel a class
- Screen: yes

### REQ-2: Tell the trainer
- Screen: no

### REQ-3: See who comes
- Screen: yes
"""
NOTES = """# Notes

## What I chose
- Two screens.

## Not in the prototype
- REQ-2: it's an email.

## Changes
- First version.
"""


def screen(name: str, role: str, *tags: str) -> dict[str, Any]:
    """One entry of the browser's report."""
    return {"name": name, "title": name.title(), "role": role, "tags": list(tags)}


PAGES: dict[str, Any] = {
    "screens": [
        screen("classes", "Gym member", "REQ-1"),
        screen("list", "Trainer", "REQ-3"),
    ],
    "tags": ["REQ-1", "REQ-3"],
    "paths": ["Cancel: click: Cancel; see: Cancelled"],
    "problems": [],
}


def findings(
    folder: Path, status: str = "done", notes: str = NOTES, **pages: Any
) -> list[str]:
    """What the checks say about a prototype with this report."""
    (folder / "prototype" / "pictures").mkdir(parents=True)
    (folder / "prototype" / "pictures" / "laptop-list.png").touch()
    files = {
        "02-prd.md": PRD,
        "04-prototype-notes.md": notes,
        "prototype/index.html": "<p>Sample data</p>",
        "prototype/pages.json": json.dumps(PAGES | pages),
    }
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")
    return checked(folder, status)


def checked(folder: Path, status: str = "done") -> list[str]:
    """What the checks say about the files in this folder."""
    checks = load_checks(FACTORY, AGENT_4)
    assert checks is not None
    given = CheckInput({"status": status}, folder, (), person_answered=False)
    return [f"{finding.kind}: {finding.text}" for finding in checks.check(given)]


def test_a_good_prototype_passes(tmp_path: Path) -> None:
    assert findings(tmp_path) == []


def test_a_tag_may_name_a_single_check(tmp_path: Path) -> None:
    assert findings(tmp_path, tags=["REQ-1.a", "REQ-3"]) == []


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"tags": ["REQ-1"]}, "REQ-3, See who comes, needs a screen"),
        ({"tags": ["REQ-1", "REQ-3", "REQ-9"]}, '"REQ-9" names no requirement'),
        ({"tags": ["REQ-1", "REQ-3", "x"]}, '"x" names no requirement'),
        ({"screens": [screen("x", "Trainer")]}, '"X" shows no requirement'),
        ({"screens": [screen("x", "Boss", "REQ-1")]}, '"Boss" isn\'t one of the users'),
        ({"paths": []}, "at least one main path"),
        ({"problems": ['"List": nothing happens.']}, "nothing happens"),
        ({"problems": [str(n) for n in range(25)]}, "There are 5 more problems"),
        ({"notes": NOTES.replace("- Two screens.", "")}, '"## What I chose"'),
        ({"status": "needs_answer"}, "A prototype asks no questions"),
    ],
)
def test_each_rule_for_a_prototype(
    tmp_path: Path, change: dict[str, Any], problem: str
) -> None:
    assert problem in "\n".join(findings(tmp_path, **change))


def test_everything_is_in_one_file_that_was_opened(tmp_path: Path) -> None:
    findings(tmp_path)
    (tmp_path / "prototype" / "style.css").touch()
    assert "prototype/style.css must go into" in checked(tmp_path)[0]
    (tmp_path / "prototype" / "style.css").unlink()
    (tmp_path / "prototype" / "index.html").write_text("x" * 700_000)
    assert "Keep it under 600 KB" in checked(tmp_path)[0]
    (tmp_path / "prototype" / "pages.json").unlink()
    assert "No browser has opened" in checked(tmp_path)[1]
    (tmp_path / "prototype" / "index.html").unlink()
    assert checked(tmp_path) == ["fix: prototype/index.html is missing."]


def test_the_gate_shows_the_screens_that_are_still_there(bench: Bench) -> None:
    pictures = "prototype/pictures"
    bench.play({}, type="demo")
    bench.start()
    bench.go()
    state = bench.state()
    assert state.waiting is not None
    assert state.waiting.kind == "gate"
    builder = next(a for a in state.attempts if a.agent == AGENT_4)
    names = ("overview-1", "overview-2", "phone-1", "laptop-list")
    builder.files |= {f"{pictures}/{name}.png": "x" for name in names}
    corrected = replace(builder, files={f"{pictures}/overview-1.png": "y"})
    corrected.removed = [f"{pictures}/overview-2.png"]
    state.attempts.append(corrected)
    messages = Messages(bench.engine.factory, bench.engine.workflow, "https://x/runs")
    text = messages.now(state)
    shown = f"https://x/runs/{RUN}/{pictures}/overview-1.png?raw=true"
    assert f'<img src="{shown}"' in text
    assert "phone-1.png" in text
    assert "overview-2.png" not in text
    assert "laptop-list.png" not in text
    assert "To click through the prototype, open [prototype/index.html]" in text
    assert "pages.json" not in text


def test_the_look_of_the_app_reaches_the_builder(bench: Bench) -> None:
    look = bench.home / "look.md"
    look.write_text("# Green", encoding="utf-8")
    bench.apps = (replace(bench.apps[0], brand=look), *bench.apps[1:])
    bench.reload()
    bench.play({}, type="demo")
    bench.start()
    bench.go()
    assert "brand.md" in bench.last_seen(AGENT_4)["files"]
    assert "brand.md" not in bench.last_seen("spec-critic")["files"]


def test_the_reviewer_knows_whose_work_it_gets(bench: Bench) -> None:
    issue = {"where": "REQ-1", "what": "A button is missing"}
    fix = {"note": {"verdict": "fix", "issues": [issue]}}
    bench.play({"spec-critic": [{}, fix]}, type="demo")
    bench.start()
    bench.go()
    prompts = [s["prompt"] for s in bench.seen() if s["agent"] == "spec-critic"]
    assert "Review the work of the product-analyst." in prompts[0]
    assert "Review the work of the prototype-builder." in prompts[1]
    assert len(prompts) == 3
    builder = bench.last_seen(AGENT_4)
    assert "- REQ-1: A button is missing" in builder["prompt"]
    assert "04-prototype-review.md" in builder["files"]


def test_the_bench_opens_a_prototype_and_lets_agent_3_judge_it(
    bench: Bench, tmp_path: Path
) -> None:
    cases = load_cases(FACTORY, AGENT_4)
    case = replace(cases.cases[0], files={**cases.cases[0].files, "02-prd.md": SHORT})
    cases = replace(cases, cases=(case,))
    settings = bench.home / ".factory" / "workflow.yaml"
    workflow = load_workflow(bench.engine.factory, settings)
    issue = {"where": "REQ-1", "what": "A button is missing"}
    fix = {"note": {"verdict": "fix", "issues": [issue]}}
    for moves, ready in (([fix, {}], True), ([fix, fix], False)):
        bench.scenario.with_suffix(".counts").unlink(missing_ok=True)
        bench.play({"spec-critic": moves})
        out = tmp_path / str(ready)
        tests = Player(bench.engine.factory, workflow, bench.apps, bench.claude, out)
        played = tests.play_all(cases, 5)
        report = score_written(cases, played)
        assert report.ready is ready, report.text()
        agents = [attempt["agent"] for attempt in played[case.name]["attempts"]]
        assert agents == [AGENT_4, "spec-critic"] * 2
        assert "data-screen" in played[case.name]["files"]["prototype/index.html"]
        # The run keeps the picture, and the reviewer got it too.
        places = {path.parts[-5] for path in out.rglob("laptop-list.png")}
        assert places == {"runs", "step"}
    assert "wrong: REQ-1: A button is missing" in report.text()


SHORT = """## Users
- Staff: use the list.

## Requirements

### REQ-1: Do what was asked
Staff can do what was asked.
- Screen: yes
"""


@pytest.mark.parametrize(("name", "count"), [("cases", 5), ("held-back", 3)])
def test_the_test_documents_need_screens(name: str, count: int) -> None:
    cases = load_cases(FACTORY, AGENT_4, name).cases
    assert len(cases) == count
    for case in cases:
        bodies = [item.body for item in requirements(case.files["02-prd.md"])]
        assert sum("- Screen: yes" in body for body in bodies) >= 5
