"""The score card of each agent."""

from __future__ import annotations

from factory.scores import score_cards
from factory.state import Attempt, Outcome, RunState


def tried(
    agent: str,
    position: int,
    outcome: Outcome | None,
    problem: str = "",
    usd: float = 1,
) -> Attempt:
    attempt = Attempt(agent, position, "t", "2026-12-23T10:00:00+00:00", 5, 60)
    attempt.outcome, attempt.usd = outcome, usd
    attempt.problems = [problem] if problem else []
    return attempt


def run(run_id: str, *attempts: Attempt) -> RunState:
    state = RunState(run_id, "me", "2026-12-23T10:00:00+00:00", "x", 5, 1, [])
    state.attempts = list(attempts)
    return state


def test_steps_first_tries_cost_and_repeated_faults_are_counted() -> None:
    first = run(
        "1",
        tried("builder", 3, "failed", "Line 4 is too long"),
        tried("builder", 3, "passed"),
        tried("builder", 5, "passed", usd=2),
        tried("builder", 6, None),
    )
    second = run(
        "2",
        tried("builder", 3, "broken", usd=0),
        tried("builder", 3, "failed", "Line 90 is too long"),
        tried("intake-router", 0, "asked"),
    )
    scores = score_cards([first, second])
    builder = scores["builder"]
    assert (builder.steps, builder.first_time, builder.sent_back) == (3, 1, 2)
    assert (builder.crashed, builder.usd, builder.repeated) == (1, 5.0, 1)
    assert scores["intake-router"].first_time == 1
    assert score_cards([]) == {}
