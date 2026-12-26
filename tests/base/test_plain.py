"""A run that waits says why, and what each button does, in plain words."""

from __future__ import annotations

import pytest
from conftest import RUN, Bench

from factory.findings import HIDDEN_FAILS
from factory.plain import decision, why
from factory.state import RunState, Waiting

MAY = frozenset({"again", "stop", "change"})


def waits(kind: str, what: str, note: str = "") -> RunState:
    state = RunState(RUN, "lucky1ravi", "2026-12-22T09:00:00+00:00", "a", 5, 1, [])
    state.status = "waiting"
    since = "2026-12-22T09:00:00+00:00"
    state.waiting = Waiting(kind, what, since, note, 0)  # type: ignore[arg-type]
    return state


def test_a_failed_check_is_said_in_plain_words() -> None:
    note = f"The same failure came back:\n- {HIDDEN_FAILS}T-002 fails."
    said = decision("Builder", note)
    assert said.startswith("The Builder's work was turned down twice")
    assert "held-back test fails" in said
    assert "The Builder never sees these tests" in said


def test_an_agent_that_broke_off_is_said_so() -> None:
    said = decision("Architect", "It was still working after 60 minutes.")
    assert said == "The Architect stopped before it handed over its work."


def test_each_thing_that_can_be_done_says_what_it_leads_to() -> None:
    found = why(waits("decision", "builder", "It used all its tries:"), "Builder", MAY)
    assert found is not None
    assert [choice.name for choice in found.choices] == [
        "Try again",
        "Change the request",
        "Stop this run",
    ]
    assert all(choice.does.endswith(".") for choice in found.choices)


def test_a_run_that_is_working_has_nothing_to_explain(bench: Bench) -> None:
    bench.start()
    assert why(bench.state(), "agent", MAY) is None


def test_the_comment_on_the_issue_says_it_too(bench: Bench) -> None:
    bench.play({"product-analyst": [{"crash": True}] * 3})
    bench.start()
    state = bench.go()
    assert state.waiting is not None and state.waiting.kind == "decision"
    said = bench.engine.messages.now(state)
    assert "stopped before it handed over its work" in said


@pytest.mark.parametrize(
    "offered",
    [
        "Judge this test after the next task",
        "Skip the hidden test",
        "Change the test to expect 0",
    ],
)
def test_the_builder_may_not_offer_what_no_answer_can_do(
    bench: Bench, offered: str
) -> None:
    question = {"question": "A test fails. What now?", "suggested": offered}
    asks = {"status": "needs_answer", "summary": "A test.", "questions": [question]}
    bench.play({"builder": [{"answer": asks, "writes": False}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")
    bench.go()
    assert bench.state().status == "waiting"
    # The first try was turned down, and the second one did the work.
    tried = [a.outcome for a in bench.state().attempts if a.agent == "builder"]
    assert tried == ["failed", "passed"]


@pytest.mark.parametrize(
    "named, waits_for",
    [
        ("app/frontend/src/App.test.tsx", "answer"),
        ("app/backend/src/test/java/a/TeamTest.java", "answer"),
        ("app/backend/src/test/java/a/acceptance/Req01Test.java", "gate"),
        ("the sign-in test", "gate"),
    ],
)
def test_the_builder_may_ask_to_change_a_test_of_the_app(
    bench: Bench, named: str, waits_for: str
) -> None:
    question = {
        "question": f"{named} clicks a button that is gone. May I change it?",
        "choices": ["Yes, change that test", "No, keep the button"],
        "suggested": "Yes, change that test",
    }
    asks = {"status": "needs_answer", "summary": "A test.", "questions": [question]}
    bench.play({"builder": [{"answer": asks, "writes": False}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")
    waiting = bench.go().waiting
    # Turned down, the next try does the work, and the run goes on to a gate.
    assert waiting is not None and waiting.kind == waits_for


def test_the_builder_may_still_ask_a_real_question(bench: Bench) -> None:
    question = {"question": "Which colour?", "suggested": "Use the test's colour."}
    asks = {"status": "needs_answer", "summary": "A colour.", "questions": [question]}
    bench.play({"builder": [{"answer": asks, "writes": False}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")
    waiting = bench.go().waiting
    assert waiting is not None and waiting.kind == "answer"
    found = why(bench.state(), "Builder", frozenset({"answer"}))
    assert found is not None and not found.routine
    assert "change the request" in found.happened
