"""Everything the factory knows about one run, as kept in state.json."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any, Literal

from factory.errors import RecordError
from factory.notes import says_nothing
from factory.routes import RouteStep, folder_of

Status = Literal["ready", "working", "waiting", "stopped", "done"]
Outcome = Literal["passed", "failed", "asked", "broken"]
WaitKind = Literal["gate", "answer", "decision", "agent", "plan", "code", "earlier"]
Clock = Callable[[], datetime]
# Its documents are one set for the whole run. What it says when it writes them again
# counts instead of what it said before, also at another step.
DESIGN_WRITER = "design-writer"


def utc_now() -> datetime:
    """The current time, always with its zone."""
    return datetime.now(UTC)


@dataclass
class Attempt:
    """One try by one agent, with what it cost and how it ended."""

    agent: str
    position: int
    token: str
    started_at: str
    # What it counts as until it says what it used. It isn't stopped there.
    limit_usd: float
    limit_seconds: int
    task: str | None = None
    ended_at: str | None = None
    usd: float = 0.0
    turns: int = 0
    session: str | None = None
    outcome: Outcome | None = None
    problems: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    # Faults that stay in, and things that nobody checked. See `RunState.left_over`.
    left: list[str] = field(default_factory=list)
    files: dict[str, str] = field(default_factory=dict)
    removed: list[str] = field(default_factory=list)
    # What the agent tried and wasn't allowed to do.
    denied: list[str] = field(default_factory=list)
    # Time for the machines around the agent, which nobody has to pay for.
    spare_seconds: int = 0

    @property
    def counted_usd(self) -> float:
        """An unfinished try counts at a usual amount: its cost isn't known yet."""
        return self.usd if self.ended_at else self.limit_usd

    @property
    def seconds(self) -> float:
        """How long the try took, at most its limit.

        A crash may be noticed hours later, and those hours weren't work. A try counts
        once it has ended: it may last for hours, and most end long before.
        """
        if not self.ended_at:
            return 0
        start = datetime.fromisoformat(self.started_at)
        took = (datetime.fromisoformat(self.ended_at) - start).total_seconds()
        return min(took, self.limit_seconds)


@dataclass
class Approval:
    """Who approved a gate, when, and exactly which files they approved."""

    gate: str
    by: str
    at: str
    task: str | None
    files: dict[str, str]


@dataclass
class Waiting:
    """What the run is waiting for, and since when."""

    kind: WaitKind
    what: str
    since: str
    note: str = ""
    back_to: int | None = None
    reminded: list[str] = field(default_factory=list)


@dataclass
class Event:
    """One line of the audit log."""

    at: str
    by: str
    what: str


@dataclass
class RunState:
    """One run, from the request to the hand-over."""

    run_id: str
    started_by: str
    started_at: str
    source: str
    limit_usd: float
    limit_hours: float
    route: list[RouteStep]
    position: int = 0
    status: Status = "ready"
    type: str | None = None
    size: str = "S"
    app: str | None = None
    client_work: bool = False
    fresh_from: int = 0
    waiting: Waiting | None = None
    stop_reason: str | None = None
    attempts: list[Attempt] = field(default_factory=list)
    approvals: list[Approval] = field(default_factory=list)
    # The first of two approvals, while the second person hasn't decided.
    first_approvals: list[Approval] = field(default_factory=list)
    rounds: dict[str, int] = field(default_factory=dict)
    failures: dict[str, int] = field(default_factory=dict)
    to_fix: list[str] = field(default_factory=list)
    open_points: list[str] = field(default_factory=list)
    # Lessons that this run broke again. Each counts once in a run.
    broke: list[str] = field(default_factory=list)
    # Lessons that the agent which corrects its work now may word better.
    learning: list[str] = field(default_factory=list)
    warned: list[str] = field(default_factory=list)
    log: list[Event] = field(default_factory=list)
    # The address of each pull request, by the name of its change.
    pulls: dict[str, str] = field(default_factory=dict)
    # The tested commit of each pull request, by its address. Nothing else is merged.
    tested: dict[str, str] = field(default_factory=dict)
    # How the app's own tests on GitHub ended, by the pull request's address.
    app_tests: dict[str, str] = field(default_factory=dict)
    to_merge: str | None = None
    # The apps of a run that changes several, in the order of work. Empty for one app.
    apps: list[str] = field(default_factory=list)
    # Builds of tasks that were started before their turn, to save time.
    ahead: list[Attempt] = field(default_factory=list)

    @property
    def files(self) -> list[str]:
        """Every file that agents handed over and that is still there."""
        names: set[str] = set()
        for attempt in self.attempts:
            names = (names | attempt.files.keys()) - set(attempt.removed)
        return sorted(names)

    @property
    def versions(self) -> dict[str, str]:
        """The newest version of every file, as its checksum."""
        return {
            name: v for attempt in self.attempts for name, v in attempt.files.items()
        }

    @property
    def new_files(self) -> set[str]:
        """The files that nobody has approved yet in their present form."""
        approved = self.approvals[-1].files if self.approvals else {}
        return {name for name, v in self.versions.items() if v != approved.get(name)}

    @property
    def spent_usd(self) -> float:
        """Money used so far, with unfinished tries counted at their limit."""
        return sum(attempt.counted_usd for attempt in self.paid)

    @property
    def paid(self) -> list[Attempt]:
        """Every try that costs money, the builds before their turn too."""
        return [*self.attempts, *self.ahead]

    @property
    def seconds_worked(self) -> float:
        """Time that agents worked. Waiting for a person doesn't count."""
        return sum(attempt.seconds for attempt in self.attempts)

    @property
    def step(self) -> RouteStep:
        """The step that the run has reached."""
        return self.route[self.position]

    def insert_step(self, step: RouteStep, at: int | None = None) -> None:
        """Put one more step into the run: where it is now, or at another place.

        What was tried so far keeps belonging to its own step.
        """
        at = self.position if at is None else at
        self.route.insert(at, step)
        for one in (*self.attempts, *self.ahead):
            one.position += one.position >= at

    @property
    def part(self) -> str:
        """The folder of the app in hand, inside the run's folder.

        Empty for shared work, and for every run with one app.
        """
        if not self.apps or not self.route:
            return ""
        app = self.route[min(self.position, len(self.route) - 1)].app
        return folder_of(app) if app else ""

    @property
    def change(self) -> str:
        """The name of the change that waits for a person: its task, or else the gate.

        After the last step, it can only be the documents.
        """
        if self.position >= len(self.route):
            return "documents"
        name = self.step.task or self.step.name
        # Two apps both have a T-001 and a Gate 4, so the name says which app.
        app = self.step.app
        return f"{folder_of(app).removeprefix('apps/')}-{name}" if app else name

    @property
    def open_attempt(self) -> Attempt | None:
        """The try that is still under way, if there is one."""
        if self.attempts and self.attempts[-1].ended_at is None:
            return self.attempts[-1]
        return None

    @property
    def last_broke(self) -> bool:
        """Whether the last try ended early, so its work was never judged."""
        return bool(self.attempts) and self.attempts[-1].outcome == "broken"

    @property
    def notes(self) -> list[str]:
        """What to look at first at a gate. Only an agent's latest work counts."""
        since = self.approvals[-1].at if self.approvals else ""
        latest = {
            attempt.agent: attempt.notes
            for attempt in self.attempts
            if attempt.outcome == "passed" and attempt.started_at >= since
        }
        return [note for notes in latest.values() for note in notes]

    @property
    def left_over(self) -> list[str]:
        """Faults that are still in, and things that nobody checked, in all of the run.

        Unlike a note, an approval doesn't clear them. An agent that does its work at
        the same step again says it anew.
        """
        return _left_in(self.attempts)

    @property
    def seen_faults(self) -> set[str]:
        """Faults that were in at the last approval, so a person knows them already."""
        since = self.approvals[-1].at if self.approvals else ""
        return set(_left_in(one for one in self.attempts if one.started_at < since))

    def tries_here(self, outcome: Outcome) -> list[Attempt]:
        """Tries at this step with this outcome, since a person last stepped in."""
        return [
            attempt
            for attempt in self.attempts[self.fresh_from :]
            if attempt.position == self.position and attempt.outcome == outcome
        ]

    def to_json(self) -> dict[str, Any]:
        """The whole record as plain data."""
        return asdict(self)

    @staticmethod
    def from_json(data: Mapping[str, Any]) -> RunState:
        """Rebuild a record, and refuse one that is damaged."""
        try:
            waiting = data["waiting"]
            return RunState(
                **{
                    **data,
                    "route": [_step(step) for step in data["route"]],
                    "waiting": Waiting(**waiting) if waiting else None,
                    "attempts": [Attempt(**item) for item in data["attempts"]],
                    "ahead": [Attempt(**item) for item in data.get("ahead", [])],
                    "approvals": [Approval(**item) for item in data["approvals"]],
                    "first_approvals": [
                        Approval(**item) for item in data.get("first_approvals", [])
                    ],
                    "log": [Event(**item) for item in data["log"]],
                }
            )
        except (KeyError, TypeError) as error:
            raise RecordError(f"A state.json file is damaged: {error}") from error


def _left_in(attempts: Iterable[Attempt]) -> list[str]:
    """What stays in after the latest work of each agent at each step."""
    latest = {
        (one.agent, one.agent != DESIGN_WRITER and one.position, one.task): one.left
        for one in attempts
        if one.outcome == "passed"
    }
    reports = dict.fromkeys(text for left in latest.values() for text in left)
    return [text for text in reports if not says_nothing(text)]


def _step(data: Mapping[str, Any]) -> RouteStep:
    return RouteStep(**{**data, "steps": tuple(_step(s) for s in data["steps"])})
