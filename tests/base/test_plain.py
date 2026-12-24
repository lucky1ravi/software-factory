"""A run that waits says why, and what each button does, in plain words."""

from __future__ import annotations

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
