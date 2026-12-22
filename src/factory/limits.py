"""The fixed limits on money, time and repeated failures."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

from factory.config import AgentSpec, Limits
from factory.errors import LimitReachedError
from factory.state import RunState

ONE_CENT = 0.01


@dataclass(frozen=True)
class Allowance:
    """What the next try may use."""

    usd: float
    seconds: int


def spent_on(day: date, states: Iterable[RunState], timezone: ZoneInfo) -> float:
    """Money used by all runs on one day."""
    return sum(
        attempt.counted_usd
        for state in states
        for attempt in state.attempts
        if datetime.fromisoformat(attempt.started_at).astimezone(timezone).date() == day
    )


def allowance(
    spec: AgentSpec, state: RunState, spent_today: float, limits: Limits
) -> Allowance:
    """Work out what the next try may use, or say which limit is reached."""
    left_in_run = state.limit_usd - state.spent_usd
    left_today = limits.day_usd - spent_today
    left_seconds = state.limit_hours * 3600 - state.seconds_worked
    if left_in_run < ONE_CENT:
        raise LimitReachedError(f"This run has used its US${state.limit_usd:g}.")
    if left_today < ONE_CENT:
        raise LimitReachedError(
            f"All runs together have used today's US${limits.day_usd:g}."
        )
    if left_seconds < 1:
        unit = "hour" if state.limit_hours == 1 else "hours"
        raise LimitReachedError(
            f"This run has used its {state.limit_hours:g} {unit} of working time."
        )
    return Allowance(
        usd=round(min(spec.usd[state.size], left_in_run, left_today), 2),
        seconds=int(min(spec.minutes * 60, left_seconds)),
    )


def new_warnings(state: RunState, spent_today: float, limits: Limits) -> dict[str, str]:
    """Warnings for limits that have passed the warning mark, once each."""
    used = {
        "run money": (state.spent_usd, state.limit_usd, "US$"),
        "day money": (spent_today, limits.day_usd, "US$"),
        "run hours": (state.seconds_worked / 3600, state.limit_hours, ""),
    }
    texts = {
        "run money": "of this run's money",
        "day money": "of today's money for all runs",
        "run hours": "of this run's working hours",
    }
    return {
        name: f"{unit}{amount:.2f} of {unit}{limit:g} {texts[name]} is used."
        for name, (amount, limit, unit) in used.items()
        if amount >= limits.warn_at * limit and name not in state.warned
    }


def failure_signature(text: str) -> str:
    """The same failure keeps the same signature when only its numbers change."""
    without_numbers = re.sub(r"\d+", "#", text.lower())
    return re.sub(r"\s+", " ", without_numbers).strip()[:200]
