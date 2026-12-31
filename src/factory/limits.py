"""The fixed limits on a run's money and time. No agent has a limit of its own."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from factory.config import AgentSpec, Limits
from factory.errors import LimitReachedError
from factory.pages import LOOK_MINUTES
from factory.state import RunState

ONE_CENT = 0.01
# GitHub ends every job after six hours. An agent may work until then.
JOB_MINUTES = 360
# One case of a test. One that hangs must not take the results of the others along.
TEST_MINUTES = 180
# Time for a machine to start, to open a prototype, and to hand the result back.
SPARE_MINUTES = 8
# Time to get the packages of an app before its agent starts.
CODE_MINUTES = 15
# Claude says when a used-up plan works again, such as "resets 3pm" or
# "resets Dec 29, 4:10am (Asia/Calcutta)", or in old ones "limit reached|<time>".
EPOCH = re.compile(r"limit reached\|(\d{9,11})")
RESETS = re.compile(
    r"resets(?: at)? +(?:(?P<month>[A-Z][a-z]{2}) +(?P<day>\d{1,2})(?:,| at) *)?"
    r"(?P<hour>\d{1,2})(?::(?P<minute>\d\d))? *(?P<half>[ap]m)"
    r"(?: *\((?P<zone>[^)]+)\))?"
)
# The clocks of two machines differ a little. A try just before the reset is wasted.
AFTER_RESET = timedelta(minutes=2)


@dataclass(frozen=True)
class Allowance:
    """What the next try may use."""

    usd: float
    seconds: int
    # What the try counts as until it says what it used.
    counts_usd: float


def longest(spec: AgentSpec) -> int:
    """How many seconds a session can last before GitHub would end its job."""
    around = SPARE_MINUTES
    if spec.looks_again:
        around += 2 * LOOK_MINUTES
    if spec.code:
        around += CODE_MINUTES
    return (JOB_MINUTES - around) * 60


def spent_on(day: date, states: Iterable[RunState], timezone: ZoneInfo) -> float:
    """Money used by all runs on one day."""
    return sum(
        attempt.counted_usd
        for state in states
        for attempt in state.paid
        if datetime.fromisoformat(attempt.started_at).astimezone(timezone).date() == day
    )


def plan_works_at(said: str, told_at: datetime) -> datetime | None:
    """When a used-up plan can be tried again, if the message says so."""
    if found := EPOCH.search(said):
        return datetime.fromtimestamp(int(found[1]), UTC) + AFTER_RESET
    found = RESETS.search(said)
    if found is None:
        return None
    try:
        # With no zone named, it is the time of the machine, which GitHub sets to UTC.
        zone = ZoneInfo(found["zone"] or "UTC")
        told = told_at.astimezone(zone)
        hour = int(found["hour"]) % 12 + (12 if found["half"] == "pm" else 0)
        reset = told.replace(
            hour=hour, minute=int(found["minute"] or 0), second=0, microsecond=0
        )
        if found["month"]:
            month = datetime.strptime(found["month"], "%b").month
            reset = reset.replace(month=month, day=int(found["day"]))
            if reset < told - timedelta(days=1):
                reset = reset.replace(year=reset.year + 1)
        # A message that arrives as the limit resets still means today.
        elif reset < told - timedelta(minutes=10):
            reset += timedelta(days=1)
    except (ValueError, ZoneInfoNotFoundError):
        return None
    return reset + AFTER_RESET


def allowance(
    spec: AgentSpec, state: RunState, spent_today: float, limits: Limits
) -> Allowance:
    """Give the next try all that is left, or say which limit is reached."""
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
    left = min(left_in_run, left_today)
    return Allowance(
        usd=round(left, 2),
        seconds=int(min(longest(spec), left_seconds)),
        counts_usd=round(min(spec.usd[state.size], left), 2),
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
