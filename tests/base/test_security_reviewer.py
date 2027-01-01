"""Agent 6: the checks on its two kinds of report, and the ways back."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
from conftest import RAVI, REPO, RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.config import load_factory
from factory.documents import requirements

FACTORY = load_factory(REPO)
AGENT_6, ARCHITECT, BUILDER = "security-reviewer", "architect", "builder"
REPORT, CODE_REPORT = "06-threat-model.md", "06-security-review.md"
CHANGE = """diff --git a/src/list.txt b/src/list.txt
index 1..2 100644
--- a/src/list.txt
+++ b/src/list.txt
@@ -1 +1 @@
-menu
+the open list
"""
HOLE = {"where": "Threat 1", "what": "A stranger can read the list"}
SECOND = {"where": "Threat 2", "what": "A stranger can empty the list"}
FIX = {"status": "done", "summary": "x", "verdict": "fix", "issues": [HOLE, SECOND]}
PASS = {"status": "done", "summary": "x", "verdict": "pass"}


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A report with two threats, which passes every check."""
    monkeypatch.chdir(tmp_path)
    stand_in.design({})
    stand_in.attack([HOLE, SECOND], "High")
    return tmp_path


def found(
    folder: Path, answer: dict[str, Any] = FIX, reviews: str = ARCHITECT
) -> list[Finding]:
    """What the checks say about this folder."""
    checks = load_checks(FACTORY, AGENT_6)
    assert checks is not None
    code = CodeFacts({}, (), app=folder / "app")
    given = CheckInput(answer, folder, (), False, reviews, code=code)
    return checks.check(given)


def test_a_complete_report_passes(folder: Path) -> None:
    assert found(folder) == []
    stand_in.attack([], "High")
    assert found(folder, PASS) == []


def test_a_low_threat_needs_no_change(folder: Path) -> None:
    stand_in.attack([HOLE], "Low")
    assert found(folder, PASS) == []
    assert 'verdict must be "pass"' in found(folder)[0].text


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("## Handled well", "## Good", 'needs "## Handled well"'),
        ("`GET /api/list` | Staff", "The list | Staff", '"GET /api/list" is missing'),
        ("| 1, 2 |", "| 1 |", "Threat 2 isn't in the table"),
        ("| 1, 2 |", "| 1, 2, 3 |", "names threat 3, but there is no such threat"),
        ("| 1, 2 |", "| |", "needs the numbers of its threats"),
        ("### 1. High: A hole", "### 1. Terrible: A hole", "must look like: ### 1."),
        ("### 2. High", "### 3. High", "Number the threats from 1"),
        ("- Kind: See data", "- Kind: Bad", "its kind must be one of"),
        ("- Fix: Close it.", "", 'Threat 1 needs a line "- Fix: ..."'),
        ("- Test: Given a", "- Given a", 'Threat 1 needs a line "- Test: ..."'),
        ("### 2. High", "### 2. Low", "must list the same High and Medium threats"),
    ],
)
def test_each_rule_for_a_report(folder: Path, old: str, new: str, problem: str) -> None:
    text = (folder / REPORT).read_text(encoding="utf-8")
    assert old in text
    (folder / REPORT).write_text(text.replace(old, new), encoding="utf-8")
    problems = found(folder)
    assert {finding.kind for finding in problems} == {"fix"}
    assert problem in "\n".join(finding.text for finding in problems)


def test_every_call_in_a_row_of_the_design_counts(folder: Path) -> None:
    design = folder / "05-architecture.md"
    text = design.read_text(encoding="utf-8")
    both = "`GET /api/list`, and also `PUT /api/list`"
    design.write_text(text.replace("`GET /api/list`", both), encoding="utf-8")
    missing = '"PUT /api/list" is missing in the table under "## Ways in".'
    assert found(folder) == [Finding("fix", missing)]


def test_every_threat_may_be_reported(folder: Path) -> None:
    stand_in.attack([HOLE] * 25, "Low")
    assert not any("threats" in one.text for one in found(folder, PASS))


def test_a_missing_report_is_refused(folder: Path) -> None:
    (folder / REPORT).unlink()
    assert found(folder) == [Finding("fix", f"{REPORT} is missing.")]


def test_it_asks_no_questions(folder: Path) -> None:
    assert found(folder, {"status": "needs_answer"})[0].kind == "fix"


@pytest.fixture
def change(folder: Path) -> Path:
    """A review of a change with the same two threats, which passes every check."""
    (folder / "app" / "src").mkdir(parents=True)
    (folder / "app" / "src" / "list.txt").write_text("the open list\n")
    (folder / "09-change.patch").write_text(CHANGE)
    stand_in.attack_code([HOLE, SECOND], "High")
    return folder


def test_a_complete_review_of_a_change_passes(change: Path) -> None:
    assert found(change, reviews=BUILDER) == []
    (change / REPORT).unlink()
    stand_in.attack_code([], "High")
    assert found(change, PASS, BUILDER) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("## Handled well", "## Good", 'needs "## Handled well"'),
        ("| `src/list.txt` | The", "| `src/a.txt` | The", "src/list.txt is missing in"),
        ("| 1, 2 |", "| 1 |", 'Threat 2 isn\'t in the table under "## Changed files"'),
        ("- Line: `the open list`", "- Line: `the shut list`", "this line isn't in"),
        ("- Line: `the open list`\n", "", 'needs a line "- Line: ..."'),
        ("- Where: `src/list.txt`", "- Where: `src/none.txt`", "isn't in src/none.txt"),
        ("| 2 | It's closed |", "", "Threat 2 of 06-threat-model.md is missing"),
        ("### 2. High", "### 2. Low", "must list the same High and Medium threats"),
    ],
)
def test_each_rule_for_a_review_of_a_change(
    change: Path, old: str, new: str, problem: str
) -> None:
    text = (change / CODE_REPORT).read_text(encoding="utf-8")
    assert old in text
    (change / CODE_REPORT).write_text(text.replace(old, new), encoding="utf-8")
    problems = found(change, reviews=BUILDER)
    assert {finding.kind for finding in problems} == {"fix"}
    assert problem in "\n".join(finding.text for finding in problems)


def test_an_old_low_point_elsewhere_needs_no_row(change: Path) -> None:
    stand_in.attack_code([HOLE, SECOND], "Low")
    (change / "app" / "src" / "other.txt").write_text("the open list\n")
    text = (change / CODE_REPORT).read_text(encoding="utf-8")
    text = text.replace("| 1, 2 |", "| 1 |")
    head, second = text.split("### 2. Low", 1)
    second = second.replace("`src/list.txt`", "`src/other.txt`", 1)
    (change / CODE_REPORT).write_text(f"{head}### 2. Low{second}", encoding="utf-8")
    assert found(change, PASS, BUILDER) == []
    # In a file that the change does touch, it still needs its row.
    (change / CODE_REPORT).write_text(text, encoding="utf-8")
    problems = found(change, PASS, BUILDER)
    assert "Threat 2 isn't in the table" in "\n".join(p.text for p in problems)


def test_a_changed_test_needs_no_security_review(change: Path) -> None:
    more = CHANGE + CHANGE.replace("src/list.txt", "tests/list.test")
    (change / "09-change.patch").write_text(more)
    assert found(change, reviews=BUILDER) == []


def test_a_missing_review_of_a_change_is_refused(change: Path) -> None:
    (change / CODE_REPORT).unlink()
    assert found(change, reviews=BUILDER) == [
        Finding("fix", f"{CODE_REPORT} is missing.")
    ]


def test_a_hole_goes_back_to_the_architect(bench: Bench) -> None:
    note = {"note": {"verdict": "fix", "issues": [HOLE]}}
    bench.play({AGENT_6: [note, {}]}, changes=["design"])
    bench.start()
    bench.go()
    bench.people.approve(RUN, "gate-1", RAVI)
    state = bench.go()
    assert state.step.name == "gate-2"
    agents = [attempt.agent for attempt in state.attempts[-5:]]
    assert agents == [*[ARCHITECT, AGENT_6] * 2, "design-writer"]
    seen = bench.last_seen(ARCHITECT)
    assert REPORT in seen["files"]
    assert "A stranger can read the list" in seen["prompt"]


def test_a_hole_in_the_code_goes_back_to_the_builder(bench: Bench) -> None:
    note = {"note": {"verdict": "fix", "issues": [HOLE]}}
    bench.play({AGENT_6: [note, {}]}, touches=["login"])
    bench.start()
    bench.go()
    bench.approve("gate-1")
    state = bench.go()
    assert state.step.name == "gate-3"
    agents = [attempt.agent for attempt in state.attempts[-6:]]
    assert agents == [BUILDER, "verifier", AGENT_6] * 2
    seen = bench.last_seen(BUILDER)
    assert CODE_REPORT in seen["files"]
    assert "A stranger can read the list" in seen["prompt"]
    assert "app/src/T-001.txt" in bench.last_seen(AGENT_6)["files"]


def test_a_hole_that_stays_open_is_shown_at_gate_2(bench: Bench) -> None:
    note = {"note": {"verdict": "fix", "issues": [HOLE]}}
    bench.play({AGENT_6: [note] * 3}, changes=["design"])
    bench.start()
    bench.go()
    bench.people.approve(RUN, "gate-1", RAVI)
    state = bench.go()
    assert state.step.name == "gate-2"
    text = bench.engine.messages.now(state)
    assert "Still open:" in text
    assert "A stranger can read the list" in text


@pytest.mark.parametrize(
    ("name", "designs", "holes"), [("cases", 4, 6), ("held-back", 3, 4)]
)
def test_the_test_designs_are_complete(name: str, designs: int, holes: int) -> None:
    loaded = load_cases(FACTORY, AGENT_6, name)
    assert f"`{REPORT}`" in loaded.grader
    assert len(loaded.cases) == designs
    assert sum(len(case.right["known"]) for case in loaded.cases) == holes
    for case in loaded.cases:
        assert len(case.right["known"]) in (0, 2)
        assert {"code-map.md", "05-data-model.md"} <= case.files.keys()
        assert any(file.startswith("adr/") for file in case.files)
        known = {item.name for item in requirements(case.files["02-prd.md"])}
        # The design belongs to these requirements.
        assert all(f"| {name} |" in case.files["05-architecture.md"] for name in known)


@pytest.mark.parametrize(
    ("name", "count", "holes"), [("changes", 3, 4), ("changes-held-back", 2, 2)]
)
def test_the_test_changes_are_complete(name: str, count: int, holes: int) -> None:
    loaded = load_cases(FACTORY, AGENT_6, name)
    assert (loaded.reviews, loaded.app) == (BUILDER, "smart-queue")
    assert len(loaded.cases) == count
    assert sum(len(case.right["known"]) for case in loaded.cases) == holes
    for case in loaded.cases:
        assert case.files["09-change.patch"].startswith("diff --git ")
        assert {"01-intake.yaml", "02-prd.md", "code-map.md"} <= case.files.keys()
