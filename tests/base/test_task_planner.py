"""Agent 8: the checks on its list of tasks."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
import yaml
from conftest import RAVI, REPO, RUN, TINY, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.config import load_factory

FACTORY = load_factory(REPO)
AGENT_8 = "task-planner"
FILE = "08-tasks.yaml"
TESTS = ("tests/acceptance/empty.test", "tests/acceptance/list.test")


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Two tasks that pass every check, and the app with their tests."""
    monkeypatch.chdir(tmp_path)
    for name, lines in stand_in.ACCEPTANCE.items():
        stand_in.write(f"app/tests/acceptance/{name}", lines)
    stand_in.write("02-prd.md", stand_in.PRD.format(words="x", suggested=""))
    stand_in.write(FILE, stand_in.TASKS)
    return tmp_path


def found(
    folder: Path,
    asked: tuple[str, ...] = (),
    additions: dict[str, str] | None = None,
    **answer: Any,
) -> list[Finding]:
    """What the checks say about this list."""
    checks = load_checks(FACTORY, AGENT_8)
    assert checks is not None
    added = {name: (folder / "app" / name).read_text() for name in TESTS}
    facts = CodeFacts(
        {},
        (),
        parts=TINY.parts,
        app=folder / "app",
        new_tests=TESTS,
        test_additions=added if additions is None else additions,
    )
    given = {"status": "done", **answer}
    return checks.check(CheckInput(given, folder, (), False, code=facts, asked=asked))


def change(folder: Path, number: int, **fields: Any) -> None:
    """Change some fields of one task. None takes the field out."""
    plan = yaml.safe_load((folder / FILE).read_text())
    task = {**plan["tasks"][number], **fields}
    plan["tasks"][number] = {k: v for k, v in task.items() if v is not None}
    (folder / FILE).write_text(yaml.safe_dump(plan, sort_keys=False))


def test_a_good_list_passes(folder: Path) -> None:
    assert found(folder) == []


def test_an_older_line_in_a_changed_test_file_demands_nothing(folder: Path) -> None:
    """A helper from the first build named REQ-9.a, which held up a later change."""
    kept = folder / "app" / TESTS[0]
    kept.write_text(kept.read_text() + "REQ-1.b of an earlier change\n")
    added = {name: "" for name in TESTS}
    assert found(folder, additions=added) == []


def test_a_question_needs_no_list(folder: Path) -> None:
    (folder / FILE).unlink()
    assert found(folder, status="needs_answer") == []
    assert "can't be read" in found(folder)[0].text


@pytest.mark.parametrize(
    ("number", "fields", "problem"),
    [
        (0, {"goal": None}, "'goal' is a required property"),
        (0, {"lines": 900}, "900 is greater than the maximum"),
        (1, {"id": "T-001"}, "Two tasks have the same ID"),
        (0, {"depends_on": ["T-002"]}, "wait for each other"),
        (1, {"depends_on": ["T-009"]}, "unknown tasks"),
        (0, {"checks": ["REQ-1.b"]}, "REQ-1.a belongs to no task"),
        (0, {"checks": ["REQ-1.a", "REQ-1.b"]}, "REQ-1.b is in more than one task"),
        (0, {"checks": ["REQ-1.a", "REQ-9.a"]}, "REQ-9.a isn't a check in 02-prd.md"),
        (0, {"tests": []}, "tests/acceptance/list.test belongs to no task"),
        (0, {"tests": [*TESTS]}, "which tests REQ-1.b, but not this check"),
        (0, {"tests": ["tests/menu.test"]}, "tests/menu.test isn't a new test file"),
        (0, {"files": ["run_tests.py"]}, "the Builder can't change run_tests.py"),
        (0, {"files": ["tests/acceptance/old.test"]}, "tests that decide"),
        (0, {"files": ["app/src/T-001.txt"]}, "without `app/` in front"),
        (1, {"files": ["src/T-001.txt"], "depends_on": []}, "T-002 must depend on"),
    ],
)
def test_each_rule_for_the_tasks(
    folder: Path, number: int, fields: dict[str, Any], problem: str
) -> None:
    change(folder, number, **fields)
    problems = found(folder)
    assert {finding.kind for finding in problems} == {"fix"}
    assert problem in "\n".join(finding.text for finding in problems)


def test_the_list_is_in_the_order_of_the_work(folder: Path) -> None:
    plan = yaml.safe_load((folder / FILE).read_text())
    plan["tasks"].reverse()
    (folder / FILE).write_text(yaml.safe_dump(plan))
    assert found(folder) == [
        Finding("fix", "Sort the tasks by what they depend on: T-001, T-002.")
    ]


def test_tasks_may_share_a_file_when_one_builds_on_the_other(folder: Path) -> None:
    change(folder, 1, files=["src/T-001.txt"])
    assert found(folder) == []


def test_a_person_hears_what_has_to_be_done_first(folder: Path) -> None:
    text = (folder / FILE).read_text().replace("first: []", "first: [Add a key]")
    (folder / FILE).write_text(text)
    (asked,) = found(folder)
    assert asked.kind == "ask"
    assert "then say so: Add a key\n" in asked.text
    assert "Choose one: It is done | Not done yet: go on without it" in asked.text
    # Only the person knows whether it is done, so nothing is chosen for them.
    assert "suggested" not in asked.text
    assert found(folder, asked=(asked.text,)) == [
        Finding("note", "Before the first task: Add a key")
    ]


def test_the_planners_other_questions_hide_no_first_step(folder: Path) -> None:
    text = (folder / FILE).read_text().replace("first: []", "first: [Add a key]")
    (folder / FILE).write_text(text)
    (asked,) = found(folder, asked=("Keep the old lock? (suggested: Yes)",))
    assert asked.kind == "ask"


def test_what_only_a_release_needs_stops_nothing(folder: Path) -> None:
    text = (folder / FILE).read_text()
    text = text.replace("first: []", "first: []\nbefore_release: [Set a budget alert]")
    (folder / FILE).write_text(text)
    assert found(folder) == [Finding("note", "Before a release: Set a budget alert")]


def test_a_list_with_a_fault_goes_back_to_its_agent(bench: Bench) -> None:
    faulty = stand_in.TASKS.replace("checks: [REQ-1.b]", "checks: []")
    bench.play({AGENT_8: [{"tasks": faulty}, {}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")
    assert bench.go().step.name == "gate-3"
    seen = bench.last_seen(AGENT_8)
    assert "REQ-1.b belongs to no task" in seen["prompt"]
    assert "app/tests/acceptance/list.test" in seen["files"]
    assert not [name for name in seen["files"] if "heldout" in name]


@pytest.mark.parametrize("name", ["cases", "held-back"])
def test_the_test_changes_have_their_acceptance_tests(name: str) -> None:
    for case in load_cases(FACTORY, AGENT_8, name).cases:
        assert case.right["known"]
        assert case.files["07-acceptance.patch"].startswith("diff --git ")
        assert {"01-intake.yaml", "02-prd.md", "code-map.md"} <= case.files.keys()


def test_the_run_waits_once_for_what_a_person_has_to_do(bench: Bench) -> None:
    tasks = stand_in.TASKS.replace("first: []", "first: [Add the package left-pad]")
    bench.play({AGENT_8: [{"tasks": tasks}, {"tasks": tasks}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")

    state = bench.go()

    assert state.waiting and state.waiting.kind == "answer"
    assert "Add the package left-pad" in state.waiting.note
    bench.people.answer(RUN, RAVI, "My choice: It is done")
    assert bench.go().step.name == "gate-3"


def test_every_promise_of_the_documents_gets_a_place(folder: Path) -> None:
    table = (
        "| No | What | Why |\n| --- | --- | --- |\n| B1 | An alarm | Nobody sees it |\n"
    )
    (folder / "05-additions.md").write_text(table)
    (lost,) = found(folder)
    assert lost.kind == "fix"
    assert "B1 of 05-additions.md has no place: An alarm" in lost.text
    change(folder, 0, additions=["B1"])
    assert found(folder) == []
