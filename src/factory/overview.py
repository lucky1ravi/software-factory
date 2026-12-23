"""What happened in all runs, collected by a program for the auditor and for people."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Sequence
from datetime import datetime, timedelta

from factory.config import Workflow
from factory.limits import failure_signature, spent_on
from factory.records import Records
from factory.state import Event, RunState

OVERVIEW = "14-overview.md"
DAY = timedelta(hours=24)
WEEK = timedelta(days=7)
TEXT_SHOWN = 200
RUNS_COMPARED = 3


def happened(states: Sequence[RunState], since: datetime) -> bool:
    """Whether there is anything to report: something new, or a run that waits."""
    return any(state.status != "done" or _events(state, since) for state in states)


def overview(
    states: Sequence[RunState], now: datetime, period: timedelta, workflow: Workflow
) -> str:
    """Runs, money, decisions and failures of this period, as a document."""
    since = now - period
    shown = [s for s in states if s.status != "done" or _events(s, since)]
    zone = workflow.timezone
    today = spent_on(now.astimezone(zone).date(), states, zone)
    recent = sum(
        attempt.counted_usd
        for state in states
        for attempt in state.attempts
        if datetime.fromisoformat(attempt.started_at) >= since
    )
    sections = {
        "Money": [
            f"- In this period: US${recent:.2f}",
            f"- Today: US${today:.2f} of at most US${workflow.limits.day_usd:g}",
        ],
        "Runs": [
            "| Run | Type | Status | Waits for | Hours | Money | Limit | Sessions "
            "| Most of the money |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
            *(_row(state, now) for state in shown),
        ],
        "Decisions of people": [
            "| Run | Who | What | Minutes after it was their turn |",
            "| --- | --- | --- | --- |",
            *(line for state in shown for line in _decisions(state, since)),
        ],
        "What came back or broke off": [
            "| Agent | Run | How often | What |",
            "| --- | --- | --- | --- |",
            *_failures(shown, since),
        ],
        "Reviews that sent work back": [
            f"- {state.run_id}, between {pair}: {rounds}"
            for state in shown
            for pair, rounds in state.rounds.items()
        ],
    }
    hours = period.total_seconds() / 3600
    title = f"# Overview of {hours:.0f} hours, until {_time(now)}"
    body = "\n\n".join(
        f"## {name}\n\n" + "\n".join(lines or ["None"])
        for name, lines in sections.items()
    )
    return f"{title}\n\n{body}\n"


def finished_work(
    records: Records, states: Sequence[RunState], since: datetime
) -> dict[str, str]:
    """The requests and the changes of the latest finished runs, by file name."""
    done = [s for s in states if s.status == "done" and _events(s, since)]
    files = {}
    for state in done[-RUNS_COMPARED:]:
        folder = records.folder(state.run_id)
        asked = [folder / name for name in ("00-request.md", "02-prd.md")]
        for path in (*asked, *sorted((folder / "merged").glob("*.patch"))):
            if path.is_file():
                name = f"runs/{state.run_id}/{path.name}"
                files[name] = path.read_text(encoding="utf-8")
    return files


def _events(state: RunState, since: datetime) -> list[Event]:
    return [one for one in state.log if datetime.fromisoformat(one.at) >= since]


def _row(state: RunState, now: datetime) -> str:
    waits, hours = "", ""
    if state.status == "waiting" and state.waiting:
        waits = f"{state.waiting.kind} {state.waiting.what}"
        passed = now - datetime.fromisoformat(state.waiting.since)
        hours = f"{passed.total_seconds() / 3600:.1f}"
    if state.status == "stopped":
        waits = _short(state.stop_reason or "")
    cells = [
        state.run_id,
        state.type or "",
        state.status,
        waits,
        hours,
        f"US${state.spent_usd:.2f}",
        f"US${state.limit_usd:.2f}",
        str(len(state.attempts)),
        _biggest(state),
    ]
    return f"| {' | '.join(cells)} |"


def _biggest(state: RunState) -> str:
    """The agent that used the most money of a run, and its share."""
    spent: Counter[str] = Counter()
    for attempt in state.attempts:
        spent[attempt.agent] += round(attempt.counted_usd * 100)
    if not spent.total():
        return ""
    agent, cents = spent.most_common(1)[0]
    return f"{agent}, {cents / spent.total():.0%}"


def _decisions(state: RunState, since: datetime) -> Iterator[str]:
    """What people did, and how long they had for it."""
    asked: datetime | None = None
    for event in state.log:
        at = datetime.fromisoformat(event.at)
        if event.by == "control program":
            asked = at if event.what.startswith("waits: ") else asked
            continue
        if at >= since:
            after = f"{(at - asked).total_seconds() / 60:.1f}" if asked else ""
            yield f"| {state.run_id} | {event.by} | {_short(event.what)} | {after} |"


def _failures(states: Sequence[RunState], since: datetime) -> Iterator[str]:
    """The same failure of an agent in one run counts together."""
    counts: Counter[tuple[str, str, str]] = Counter()
    texts: dict[tuple[str, str, str], str] = {}
    for state in states:
        for attempt in state.attempts:
            if datetime.fromisoformat(attempt.started_at) < since:
                continue
            for problem in attempt.problems if attempt.outcome != "asked" else ():
                key = (attempt.agent, state.run_id, failure_signature(problem))
                counts[key] += 1
                texts.setdefault(key, _short(problem))
    for (agent, run, sign), count in sorted(counts.items()):
        yield f"| {agent} | {run} | {count} | {texts[agent, run, sign]} |"


def _short(text: str) -> str:
    return " ".join(text.replace("|", "/").split())[:TEXT_SHOWN]


def _time(moment: datetime) -> str:
    return f"{moment:%Y-%m-%d %H:%M} UTC"
