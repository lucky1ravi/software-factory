"""Agent 9: the checks on a change to an app, and the ways back to it."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
from conftest import RAVI, REPO, RUN, TINY, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.code import TestResult, TestRun
from factory.config import load_factory

FACTORY = load_factory(REPO)
AGENT_9, VERIFIER = "builder", "verifier"
LOG = "09-build-log.md"
GOOD = TestResult("list: req_1_a_shows_the_list", "passed")
HIDDEN = "more: req_1_a_shows_another_list"
SOURCE = "diff --git a/src/list.txt b/src/list.txt\n@@ -1 +1,2 @@\n menu\n+list\n"
FACTS = CodeFacts({"src/list.txt": SOURCE}, (TestRun(0, (GOOD,), "the log"),))


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A complete log, and the plan with the tasks."""
    (tmp_path / LOG).write_text(stand_in.BUILD_LOG)
    (tmp_path / "08-tasks.yaml").write_text(stand_in.TASKS)
    return tmp_path


def found(folder: Path, code: CodeFacts | None, **given: Any) -> list[Finding]:
    """What the checks say about this change."""
    checks = load_checks(FACTORY, AGENT_9)
    assert checks is not None
    answer = given.pop("answer", {"status": "done"})
    return checks.check(CheckInput(answer, folder, (), False, code=code, **given))


def failing(*names: str, **facts: Any) -> CodeFacts:
    """The same change, but these tests fail."""
    tests = tuple(TestResult(name, "failed", f"{name[:4]}!") for name in names)
    return replace(FACTS, runs=(TestRun(1, tests, "the log"),), **facts)


def test_a_change_with_green_tests_passes(folder: Path) -> None:
    assert found(folder, FACTS) == []
    assert found(folder, None, answer={"status": "needs_answer"}) == []


def test_every_part_of_the_log_is_needed(folder: Path) -> None:
    text = (folder / LOG).read_text()
    (folder / LOG).write_text(text.replace("## Risk\nLow.", "## Risk"))
    assert found(folder, FACTS) == [
        Finding("fix", f'{LOG} needs text under "## Risk".')
    ]
    (folder / LOG).unlink()
    assert len(found(folder, FACTS)) == 6


def test_no_change_and_no_tests_are_not_done(folder: Path) -> None:
    nothing = replace(FACTS, changed={})
    assert found(folder, nothing) == [Finding("fix", "Nothing in app/ has changed.")]
    broken = replace(FACTS, runs=(TestRun(1, (), "it doesn't compile"),))
    assert "it doesn't compile" in found(folder, broken)[0].text


def test_a_failed_test_comes_back_with_its_message(folder: Path) -> None:
    (one,) = found(folder, failing("list: req_1_a_shows"))
    assert (one.kind, one.text) == ("fix", "list: req_1_a_shows fails: list!")
    many = found(folder, failing(*(f"list: {n}" for n in range(12))))
    assert len(many) == 11
    assert many[-1].text == "2 more tests fail."


def test_a_hidden_test_stays_hidden(folder: Path) -> None:
    (one,) = found(folder, failing(HIDDEN, hidden=frozenset({HIDDEN})))
    assert one.text == "A hidden test for REQ-1.a fails."


def test_code_must_not_lose_its_tests(folder: Path) -> None:
    before = TestRun(0, (GOOD,), "", coverage=0.80)
    for coverage, problems in ((0.79, 0), (0.77, 1), (None, 0)):
        after = TestRun(0, (GOOD,), "", coverage=coverage)
        assert len(found(folder, replace(FACTS, runs=(after,), before=before))) == (
            problems
        )


def test_a_person_hears_about_files_outside_the_task(folder: Path) -> None:
    changed = {"src/T-001.txt": SOURCE, "infra/main.tf": SOURCE}
    notes = found(folder, replace(FACTS, changed=changed), task="T-001")
    assert notes == [
        Finding(
            "note",
            "infra/main.tf has changed, but it isn't in the plan for this task.",
        )
    ]
    assert found(folder, replace(FACTS, changed=changed)) == []


def test_a_person_hears_about_weaker_tests_and_big_changes(folder: Path) -> None:
    old = "diff --git a/tests/menu.test b/tests/menu.test\n@@ -1 +1 @@\n-a\n+b\n"
    facts = replace(
        FACTS,
        changed={"tests/menu.test": old, "tests/new.test": SOURCE},
        parts=TINY.parts,
    )
    (note,) = found(folder, facts, task="T-001")
    assert "tests/menu.test is an old test, and 1 of its lines" in note.text
    big = SOURCE + "+more\n" * 400
    (note,) = found(folder, replace(FACTS, changed={"src/list.txt": big}))
    assert note.text == "This is a big change, with 401 lines."


def test_a_person_hears_what_the_builder_left_alone(folder: Path) -> None:
    assert found(folder, FACTS) == []
    log = (folder / LOG).read_text()
    seen = "A double click can delete a task."
    (folder / LOG).write_text(log.replace("noticed\nNothing", f"noticed\n{seen}"))
    (note,) = found(folder, FACTS)
    assert note == Finding(
        "note", f"The Builder noticed this and left it as it is: {seen}"
    )
    (folder / LOG).write_text(
        log.replace("noticed\nNothing", "noticed\n" + "ab " * 300)
    )
    assert len(found(folder, FACTS)[0].text) < 460


def test_red_tests_send_the_builder_back_until_they_are_green(bench: Bench) -> None:
    bench.play({AGENT_9: [{"words": "empty"}, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    first, _ = (a for a in state.attempts if a.agent == AGENT_9)
    assert "list: req_1_a_shows_the_list fails: list is missing" in first.problems
    assert "A hidden test for REQ-1.a fails." in first.problems
    seen = bench.last_seen(AGENT_9)
    assert "A hidden test for REQ-1.a fails." in seen["prompt"]
    # Its own change from the last try is still there.
    assert "app/src/all.txt" in seen["files"]


def test_what_the_verifier_finds_goes_back_to_the_builder(bench: Bench) -> None:
    issue = {"where": "REQ-1.b", "what": "It says nothing"}
    note = {"note": {"verdict": "fix", "issues": [issue]}}
    bench.play({VERIFIER: [note]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    assert [a.agent for a in state.attempts][-4:] == [AGENT_9, VERIFIER] * 2
    seen = bench.last_seen(AGENT_9)
    assert "It says nothing" in seen["prompt"]
    assert {LOG, "09-test-results.md", "app/src/all.txt"} <= set(seen["files"])


def test_a_comment_at_gate_3_goes_to_the_builder(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    bench.people.send_back(RUN, "gate-3", RAVI, "Use the other word")
    state = bench.go()
    assert state.step.name == "gate-3"
    assert "comments/gate-3-1.md" in bench.last_seen(AGENT_9)["files"]
    assert len(bench.pulls) == 2
    assert bench.pulls[0].branch == bench.pulls[1].branch


def test_a_question_about_a_test_reaches_a_person(bench: Bench) -> None:
    question = {"question": "Is the test right?", "suggested": "No, change it"}
    asks = {"status": "needs_answer", "summary": "x", "questions": [question]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}]}, type="small_fix")
    bench.start()
    waiting = bench.go().waiting
    assert waiting is not None
    assert (waiting.kind, waiting.what) == ("answer", AGENT_9)


def test_a_question_about_a_hidden_test_goes_back_to_the_builder(bench: Bench) -> None:
    question = {
        "question": "The hidden tests fail. May I build the next task's screen now?",
        "suggested": "Yes",
    }
    asks = {"status": "needs_answer", "summary": "x", "questions": [question]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    assert "isn't a reason to ask" in bench.last_seen(AGENT_9)["prompt"]


def test_the_answer_reaches_the_builder(bench: Bench) -> None:
    """Without it the Builder asks the same question again."""
    question = {"question": "Who changes the server?", "suggested": "A person does"}
    asks = {"status": "needs_answer", "summary": "x", "questions": [question]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}, {}]}, type="small_fix")
    bench.start()
    bench.go()
    bench.people.answer(RUN, RAVI, "ok")
    assert bench.go().step.name == "gate-3"
    seen = bench.last_seen(AGENT_9)
    assert "00-answers.md" in seen["files"]
    assert "don't ask about it again" in seen["prompt"]


def test_the_rules_for_the_code_reach_the_builder(bench: Bench) -> None:
    rules = bench.home / "rules.md"
    rules.write_text("# Rules\n")
    bench.apps = (replace(bench.apps[0], rules=(rules,)), *bench.apps[1:])
    bench.reload()
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    assert "coding-rules.md" in bench.last_seen(AGENT_9)["files"]


@pytest.mark.parametrize("name", ["cases"])
def test_the_bugs_for_agent_9_come_with_their_tests(name: str) -> None:
    for case in load_cases(FACTORY, AGENT_9, name).cases:
        assert case.bug
        assert {"07-test-plan.md", "07-acceptance.patch"} <= case.files.keys()
        assert {"00-request.md", "coding-rules.md"} <= case.files.keys()
