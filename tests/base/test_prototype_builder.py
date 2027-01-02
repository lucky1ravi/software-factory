"""Agent 4's fixed checks, and how a prototype goes through the factory."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from conftest import RAVI, RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import load_factory, load_workflow
from factory.documents import requirements
from factory.messages import Messages
from factory.workbench import improve, looks_again, run_agent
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


def screen(name: str, role: str, *tags: str, **more: Any) -> dict[str, Any]:
    """One entry of the browser's report."""
    entry = {"name": name, "title": name.title(), "role": role, "tags": list(tags)}
    return entry | more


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
    folder: Path,
    status: str = "done",
    notes: str = NOTES,
    prd: str = PRD,
    **pages: Any,
) -> list[str]:
    """What the checks say about a prototype with this report."""
    (folder / "prototype" / "pictures").mkdir(parents=True)
    (folder / "prototype" / "parts").mkdir()
    (folder / "prototype" / "parts" / "1-data.js").touch()
    (folder / "prototype" / "pictures" / "laptop-list.png").touch()
    files = {
        "02-prd.md": prd,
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
    assert "prototype/style.css isn't used" in checked(tmp_path)[0]
    (tmp_path / "prototype" / "style.css").unlink()
    (tmp_path / "prototype" / "index.html").write_text("x" * 1_600_000)
    assert "Keep it under 1500 KB" in checked(tmp_path)[0]
    (tmp_path / "prototype" / "pages.json").unlink()
    assert "No browser has opened" in checked(tmp_path)[1]
    (tmp_path / "prototype" / "index.html").unlink()
    assert checked(tmp_path) == ["fix: prototype/index.html is missing."]


def test_parts_are_needed(tmp_path: Path) -> None:
    findings(tmp_path)
    (tmp_path / "prototype" / "parts" / "1-data.js").unlink()
    assert "prototype/parts/ is missing" in checked(tmp_path)[0]


MEMBERS = PRD.replace("cancels a class.\n", "signs in, and cancels a class.\n", 1)
DOOR = screen("door", "Gym member", "standard", door=True)
PROFILE = screen("me", "Gym member", "standard", parts={"photo": 1})
SCREENS = [screen("classes", "Gym member", "REQ-1"), screen("list", "Trainer", "REQ-3")]


def test_a_product_with_accounts_starts_at_a_sign_in(tmp_path: Path) -> None:
    assert "no page has `door: true`" in findings(tmp_path / "1", prd=MEMBERS)[0]
    good = [*SCREENS, DOOR, PROFILE]
    assert findings(tmp_path / "2", prd=MEMBERS, screens=good) == []


def test_whoever_signs_in_has_a_profile_with_a_photo(tmp_path: Path) -> None:
    found = findings(tmp_path, prd=MEMBERS, screens=[*SCREENS, DOOR])
    assert len(found) == 1
    assert '"Gym member" signs in, but has no profile' in found[0]
    # A person may keep no photos of people, so the way out is named too.
    assert "`none: true` shows the first letters" in found[0]
    # An app that exists already keeps the account pages that it has.
    (tmp_path / "brand.md").touch()
    assert checked(tmp_path) == []


@pytest.mark.parametrize(
    ("parts", "good"),
    [({"stat": 4, "chart": 1}, True), ({"stat": 4}, False), ({"table": 1}, False)],
)
def test_whoever_runs_the_business_gets_figures_and_a_chart(
    tmp_path: Path, parts: dict[str, int], good: bool
) -> None:
    prd = PRD.replace("- Trainer:", "- Gym owner: runs it.\n- Trainer:")
    first = screen("overview", "Gym owner", "REQ-3", home=True, parts=parts)
    found = findings(tmp_path, prd=prd, screens=[*SCREENS, first])
    assert (found == []) is good
    # An app that exists already keeps the first page that it has.
    (tmp_path / "brand.md").touch()
    assert checked(tmp_path) == []


def test_what_nobody_could_try_is_said_and_stops_nothing(tmp_path: Path) -> None:
    found = findings(tmp_path, untried=[f"Page {n}" for n in range(7)])
    assert found == [
        "note: There was no time to try everything in the prototype: Page 0; Page 1; "
        "Page 2; Page 3; Page 4 and 2 more."
    ]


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
    assert "prototype/parts" not in text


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
    # The Design Reviewer looks at each new version before the Spec Critic does.
    order = [a.agent for a in bench.state().attempts][4:]
    assert order == [AGENT_4, "design-reviewer", "spec-critic"] * 2
    assert len(prompts) == 3
    builder = bench.last_seen(AGENT_4)
    assert "- REQ-1: A button is missing" in builder["prompt"]
    assert "04-prototype-review.md" in builder["files"]


def test_a_weak_design_goes_back_and_after_four_rounds_to_a_person(
    bench: Bench,
) -> None:
    issue = {"where": "list", "title": "The list is bare", "what": "Only a bare list"}
    fix = {"note": {"verdict": "fix", "issues": [issue]}}
    bench.play({"design-reviewer": [fix] * 9}, type="demo")
    bench.start()
    state = bench.go()
    done = [attempt.agent for attempt in state.attempts]
    assert done.count(AGENT_4) == done.count("design-reviewer") == 4
    assert done[-1] == "spec-critic"
    assert state.waiting is not None
    assert state.waiting.kind == "gate"
    assert "Only a bare list" in state.open_points[0]
    assert "- list: Only a bare list" in bench.last_seen(AGENT_4)["prompt"]
    assert "04-design-review.md" in bench.last_seen(AGENT_4)["files"]


def test_the_builder_gets_the_kit_and_the_standard(bench: Bench) -> None:
    bench.play({}, type="demo")
    bench.start()
    bench.go()
    given = set(bench.last_seen(AGENT_4)["files"])
    assert {
        "screens.md",
        "kit/guide.md",
        "kit/kit.js",
        "kit/example/1-data.js",
    } <= given
    others = set(bench.last_seen("design-reviewer")["files"])
    assert {"screens.md", "prototype/pages.json"} <= others
    assert not any(name.startswith("kit/") for name in others)


def test_a_run_from_before_gets_the_new_steps(bench: Bench) -> None:
    """A run whose screens nobody has approved yet is brought up to date."""
    bench.play({}, type="demo")
    bench.start()
    state = bench.go()
    state.route = [step for step in state.route if step.name != "design-reviewer"]
    state.position -= 1
    state.attempts = [a for a in state.attempts if a.agent != "design-reviewer"]
    for attempt in state.attempts:
        attempt.position -= attempt.position > 4
    state.limit_usd, state.limit_hours = 50, 10
    bench.records.save(state)
    (bench.records.folder(RUN) / "screens.md").unlink()
    bench.people.send_back(RUN, "gate-1", RAVI, f"{AGENT_4} Think of the owner")
    state = bench.go()
    done = [attempt.agent for attempt in state.attempts]
    assert done[-3:] == [AGENT_4, "design-reviewer", "spec-critic"]
    assert (state.limit_usd, state.limit_hours) == (600, 90)
    places = [state.route[attempt.position].name for attempt in state.attempts]
    assert places == done
    assert "screens.md" in bench.last_seen(AGENT_4)["files"]
    assert [step.name for step in state.route].count("design-reviewer") == 1


def test_an_agent_sees_its_page_and_works_on_it_again(bench: Bench) -> None:
    bench.play({AGENT_4: [{}, {"report": {"total_cost_usd": 2.5}}]}, type="demo")
    bench.start()
    while bench.state().step.name != AGENT_4:
        bench.one_step()
    folder = bench.plan().folder
    assert folder is not None
    order = folder.order()
    first = run_agent(bench.claude, folder)
    assert looks_again(folder)
    second = improve(bench.claude, folder)
    assert second is not None
    assert second.usd == first.usd + 2.5
    assert second.turns > first.turns
    prompt = bench.last_seen(AGENT_4)["prompt"]
    assert "This is your second look." in prompt
    # The order of the step is the first one again, with all its limits.
    assert folder.order() == order
    limits = [seen["options"] for seen in bench.seen() if seen["agent"] == AGENT_4]
    spent = [float(one[one.index("--max-budget-usd") + 1]) for one in limits]
    assert spent[0] == pytest.approx(order.usd * 0.65, abs=0.01)
    assert spent[1] <= order.usd - first.usd + 0.01


def test_a_second_look_that_fails_leaves_the_first_page(bench: Bench) -> None:
    bench.play({AGENT_4: [{}, {"crash": True}]}, type="demo")
    bench.start()
    while bench.state().step.name != AGENT_4:
        bench.one_step()
    folder = bench.plan().folder
    assert folder is not None
    first = run_agent(bench.claude, folder)
    page = (folder.work / "prototype" / "parts" / "1-list.js").read_text("utf-8")
    result = improve(bench.claude, folder)
    assert result is not None
    assert result.ok
    assert result.answer == first.answer
    assert result.usd > first.usd
    assert (folder.work / "prototype/parts/1-list.js").read_text("utf-8") == page


def test_the_bench_opens_a_prototype_and_lets_the_others_judge_it(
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
        assert agents == [AGENT_4, "design-reviewer", "spec-critic"] * 2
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


@pytest.mark.parametrize(("name", "count"), [("cases", 7), ("held-back", 3)])
def test_the_test_documents_need_screens(name: str, count: int) -> None:
    cases = load_cases(FACTORY, AGENT_4, name).cases
    assert len(cases) == count
    for case in cases:
        bodies = [item.body for item in requirements(case.files["02-prd.md"])]
        assert sum("- Screen: yes" in body for body in bodies) >= 5
