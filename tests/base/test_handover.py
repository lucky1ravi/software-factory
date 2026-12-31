"""Agent 12: the facts that a program collects, and the checks on both documents."""

from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
from conftest import RAVI, REPO, RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, load_checks
from factory.cli import lay_out_code
from factory.config import load_factory
from factory.facts import facts
from factory.workbench import run_agent

FACTORY = load_factory(REPO)
AGENT_12 = "handover-learning"
HANDOVER, LESSONS, FACTS = "12-handover.md", "12-lessons.md", "12-facts.md"
MONEY = "| Money | US$40.00 | US$1.20 |\n"
PROPOSAL = """### 1. Test both ends
- Where: `skills/test-designer/SKILL.md`
- Change: Test the first and the last value.
- Because: 09-build-log.md says so.
"""


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Both documents and the facts, which pass every check."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / FACTS).write_text(MONEY)
    (tmp_path / "app").mkdir()
    stand_in.hand_over({"README.md": "# App\n\nSee [the guide](guide.md).\n"})
    (tmp_path / "app" / "guide.md").write_text("# Guide\n")
    return tmp_path


def found(folder: Path, *changed: str, **answer: Any) -> list[str]:
    """What the checks say."""
    checks = load_checks(FACTORY, AGENT_12)
    assert checks is not None
    code = CodeFacts(
        dict.fromkeys(changed or ("README.md",), ""), (), app=folder / "app"
    )
    given = {"status": "done", **answer}
    return [
        f.text for f in checks.check(CheckInput(given, folder, (), False, code=code))
    ]


def change(folder: Path, name: str, old: str, new: str) -> None:
    """Replace something in one of the documents."""
    text = (folder / name).read_text()
    assert old in text
    (folder / name).write_text(text.replace(old, new))


def test_a_complete_handover_passes(folder: Path) -> None:
    assert found(folder) == []
    change(folder, LESSONS, "changes\nNone", f"changes\n{PROPOSAL}")
    assert found(folder) == []
    (folder / HANDOVER).unlink()
    assert found(folder, status="needs_answer") == []
    assert f'{HANDOVER} needs text under "## For users".' in found(folder)


@pytest.mark.parametrize(
    ("name", "old", "new", "problem"),
    [
        (
            HANDOVER,
            "## For users\nStaff",
            "## For users\n\n## More\nx",
            '"## For users"',
        ),
        (HANDOVER, "Add something", "Ask agent 9", 'so take out "agent 9"'),
        (HANDOVER, "It's empty", "It cost US$3", 'so take out "US$3"'),
        (LESSONS, "US$1.20", "US$1.30", f"says US$1.30, but {FACTS} doesn't"),
        (HANDOVER, "| README.md | The list |\n", "", "README.md has changed, but"),
    ],
)
def test_each_rule_for_the_documents(
    folder: Path, name: str, old: str, new: str, problem: str
) -> None:
    change(folder, name, old, new)
    assert problem in "\n".join(found(folder))


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("- Because: 09-build-log.md says so.\n", "", 'needs a line "- Because: ..."'),
        ("test-designer/SKILL.md", "nobody/SKILL.md", "there is no file skills/nobody"),
        (PROPOSAL, PROPOSAL * 4, "4 proposals are too many"),
    ],
)
def test_each_rule_for_a_proposal(
    folder: Path, old: str, new: str, problem: str
) -> None:
    text = PROPOSAL.replace(old, new)
    change(folder, LESSONS, "changes\nNone", f"changes\n{text}")
    assert problem in "\n".join(found(folder))


def test_a_link_must_lead_somewhere(folder: Path) -> None:
    (folder / "app" / "guide.md").unlink()
    assert found(folder) == ["README.md has a link to guide.md, and that isn't there."]


def test_the_facts_are_complete(bench: Bench) -> None:
    bench.play({"builder": [{"words": "empty"}, {}]}, type="small_fix")
    bench.start()
    bench.go()
    bench.approve("gate-3")
    text = facts(bench.state(), bench.engine.factory)
    assert "| Money | US$600.00 | US$0.50 |" in text
    assert "| 9 Builder | 2 | 1 | US$0.20 | 2 |" in text
    assert "- builder: A hidden test for REQ-1.a fails." in text
    assert f"{RAVI}: approved gate-3" in text


def test_the_last_step_ends_with_a_pull_request(bench: Bench) -> None:
    documents = {"README.md": "# Tiny app\n\nIt has a menu and a list.\n"}
    bench.play({AGENT_12: [{"documents": documents}]})
    bench.start()
    for gate in ("gate-1", "gate-3", "gate-3", "gate-4"):
        bench.go()
        bench.approve(gate)
    state = bench.go()
    assert state.status == "done"
    pull = bench.pulls[-1]
    assert (pull.branch, pull.title) == (
        f"factory/{RUN}-documents",
        "Documents for: Add a list of amenities",
    )
    assert "merge this here" in pull.body
    assert "wait for your merge: https://" in bench.engine.messages.now(state)
    seen = set(bench.last_seen(AGENT_12)["files"])
    assert {FACTS, "merged/T-001.patch", "tasks/T-002/09-build-log.md"} <= seen
    assert "state.json" not in seen
    # Without the right login for the app, nobody has to approve anything any more.
    said = bench.people.messages.no_pull(bench.state())
    assert "APPS_TOKEN" in said
    assert "/send-back" not in said


def test_a_change_outside_the_documents_stops_the_run(bench: Bench) -> None:
    bench.play({AGENT_12: [{"documents": {"src/words.txt": "x"}}]})
    bench.start()
    for gate in ("gate-1", "gate-3", "gate-3", "gate-4"):
        bench.go()
        bench.approve(gate)
    assert bench.go().status == "stopped"


@pytest.mark.parametrize(
    ("name", "count", "places"), [("cases", 2, 7), ("held-back", 1, 3)]
)
def test_every_test_change_makes_documents_untrue(
    name: str, count: int, places: int
) -> None:
    cases = load_cases(FACTORY, AGENT_12, name).cases
    assert len(cases) == count
    assert sum(len(case.right["known"]) for case in cases) == places
    for case in cases:
        # The builder didn't correct any document, so that is left for agent 12.
        assert "diff --git a/docs/" not in case.files["merged/gate-3.patch"]


DESCRIPTION = "## People\nStaff.\n\n## What it does\nStaff keep a list.\n"


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        (None, "Write 12-code-map.md"),
        ("## People\nStaff.\n", 'needs text under "## What it does"'),
        (DESCRIPTION.replace("Staff keep a list.", "Nothing yet."), "does nothing yet"),
        (DESCRIPTION + "x" * 12_000, "Keep it under 12000"),
        (DESCRIPTION, 'needs text under "## Known gaps"'),
    ],
)
def test_the_description_must_follow_merged_code(
    folder: Path, text: str | None, problem: str
) -> None:
    (folder / "code-map.md").write_text(f"{DESCRIPTION}\n## Known gaps\nNone.\n")
    assert found(folder) == []  # nothing was merged, so nothing has changed
    (folder / "merged").mkdir()
    (folder / "merged" / "gate-3.patch").write_text("diff --git a/x b/x\n")
    if text is not None:
        (folder / "12-code-map.md").write_text(text)
    assert problem in "\n".join(found(folder))
    (folder / "12-code-map.md").write_text(f"{DESCRIPTION}\n## Known gaps\nNone.\n")
    assert found(folder) == []


def finished(bench: Bench) -> str:
    """Play a whole change with a design, and say which try saved the last step."""
    described = bench.home / ".factory" / "maps" / "PropertyOS.md"
    described.parent.mkdir(exist_ok=True)
    described.write_text("## People\nStaff.\n\n## What it does\nNothing yet.\n")
    bench.apps = (replace(bench.apps[0], map=described), *bench.apps[1:])
    bench.reload()
    bench.play({}, type="migration")
    bench.start()
    for gate in ("gate-1", "gate-2", "gate-3", "gate-3", "gate-4"):
        bench.go()
        bench.approve(gate)
    assert bench.go().status == "done"
    return bench.state().attempts[-1].token


def test_the_new_description_is_the_next_runs_map(bench: Bench) -> None:
    token = finished(bench)
    assert "12-code-map.md" in bench.files()
    described = bench.engine.new_map(RUN, token)
    assert described is not None
    app, text = described
    assert app.name == "PropertyOS"
    assert text.startswith("## People\nA word.")
    assert bench.engine.new_map(RUN, "another try") is None


def test_the_design_is_made_from_the_code(bench: Bench) -> None:
    finished(bench)
    designer = next(seen for seen in bench.seen() if seen["agent"] == "architect")
    assert "app/src/words.txt" in designer["files"]
    order = designer["prompt"]
    assert "The app's code is in the folder app/, if it could be read." in order


def test_an_app_whose_code_cannot_be_read_is_still_designed(bench: Bench) -> None:
    bench.play({}, type="migration")
    bench.start()
    bench.go()
    bench.approve("gate-1")
    folder = bench.plan().folder
    assert folder is not None
    order = folder.order().code
    assert order is not None and order.optional and order.set_up == ""
    lay_out_code(argparse.Namespace(folder=folder.path, code=Path("/no/code")))
    assert folder.result() is None
    assert run_agent(bench.claude, folder).ok
