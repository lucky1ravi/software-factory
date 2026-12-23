"""How well each agent does, counted from the records of all runs. No AI takes part."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from factory import limits
from factory.state import Attempt, RunState


@dataclass(frozen=True)
class Score:
    """One agent's numbers over all runs.

    A step is one job for the agent: a place in a run, for one task. `repeated` counts
    faults that showed up in more than one run, which a lesson should put right.
    """

    agent: str
    steps: int
    first_time: int
    sent_back: int
    crashed: int
    usd: float
    repeated: int


def score_cards(states: Iterable[RunState]) -> dict[str, Score]:
    """The numbers of every agent that has finished a try."""
    steps: dict[str, dict[tuple[str, int, str | None], list[Attempt]]] = defaultdict(
        lambda: defaultdict(list)
    )
    faults: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for state in states:
        for attempt in state.attempts:
            # A try that is still going on says nothing yet.
            if attempt.outcome is None:
                continue
            place = (state.run_id, attempt.position, attempt.task)
            steps[attempt.agent][place].append(attempt)
            if attempt.outcome == "failed":
                for problem in attempt.problems:
                    key = limits.failure_signature(problem)
                    faults[attempt.agent][key].add(state.run_id)
    return {
        agent: _score(agent, list(places.values()), faults[agent].values())
        for agent, places in steps.items()
    }


def _score(
    agent: str, places: list[list[Attempt]], faults: Iterable[set[str]]
) -> Score:
    tries = [attempt for place in places for attempt in place]
    return Score(
        agent,
        steps=len(places),
        first_time=sum(place[0].outcome in ("passed", "asked") for place in places),
        sent_back=sum(attempt.outcome == "failed" for attempt in tries),
        crashed=sum(attempt.outcome == "broken" for attempt in tries),
        usd=round(sum(attempt.usd for attempt in tries), 2),
        repeated=sum(len(runs) > 1 for runs in faults),
    )
