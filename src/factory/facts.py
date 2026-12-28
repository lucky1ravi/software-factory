"""The numbers and dates of a run, for its handover. No agent may guess these."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime

from factory.config import Factory
from factory.state import Attempt, RunState

FACTS = "12-facts.md"
HOW_LONG = 300


def facts(state: RunState, factory: Factory) -> str:
    """Everything about cost, time, rounds and decisions, as a document."""
    return "\n".join(
        [
            "# Facts of this run",
            "",
            "A program collected them. They are complete.",
            "",
            "## In numbers",
            "",
            "| What | Planned at most | Really |",
            "| --- | --- | --- |",
            f"| Money | US${state.limit_usd:.2f} | US${state.spent_usd:.2f} |",
            f"| Working time of the agents | {state.limit_hours * 60:.0f} minutes | "
            f"{state.seconds_worked / 60:.0f} minutes |",
            f"| From the request until now | no limit | {_days(state)} |",
            "",
            "## Agents",
            "",
            "| Agent | Sessions | Came back | Money | Minutes |",
            "| --- | --- | --- | --- | --- |",
            *_agents(state, factory),
            "",
            "## What came back, and why",
            "",
            *(list(_returns(state)) or ["Nothing"]),
            "",
            "## Known faults and gaps that are still there",
            "",
            *([f"- {one}" for one in state.left_over] or ["Nothing"]),
            "",
            "## What people decided",
            "",
            *(list(_decisions(state)) or ["Nothing"]),
            "",
        ]
    )


def _days(state: RunState) -> str:
    last = max((a.ended_at or a.started_at for a in state.attempts), default="")
    if not last:
        return "0.0 days"
    start = datetime.fromisoformat(state.started_at)
    took = datetime.fromisoformat(last) - start
    return f"{took.total_seconds() / 86400:.1f} days"


def _agents(state: RunState, factory: Factory) -> Iterator[str]:
    names = dict.fromkeys(attempt.agent for attempt in state.attempts)
    for name in names:
        tries = [attempt for attempt in state.attempts if attempt.agent == name]
        costs = [attempt for attempt in state.paid if attempt.agent == name]
        back = sum(attempt.outcome == "failed" for attempt in tries)
        spec = factory.agents[name]
        yield (
            f"| {spec.number} {spec.title} | {len(tries)} | {back} | "
            f"US${sum(one.usd for one in costs):.2f} | "
            f"{sum(one.seconds for one in costs) / 60:.0f} |"
        )


def _returns(state: RunState) -> Iterator[str]:
    """Work that a program or a reviewer sent back, in the order of the run."""
    for attempt in state.attempts:
        if attempt.outcome in ("failed", "broken"):
            what = " ".join(attempt.problems)[:HOW_LONG]
            yield f"- {_who(attempt)}: {what}"
    for pair, rounds in state.rounds.items():
        yield f"- Rounds between {pair}: {rounds}"


def _decisions(state: RunState) -> Iterator[str]:
    """What people did, from the audit log."""
    people = {approval.by for approval in state.approvals} | {state.started_by}
    for event in state.log:
        if event.by in people:
            yield f"- {event.at[:16].replace('T', ' ')} {event.by}: {event.what}"


def _who(attempt: Attempt) -> str:
    return f"{attempt.agent}, {attempt.task}" if attempt.task else attempt.agent
