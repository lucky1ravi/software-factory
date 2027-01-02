"""Made-up runs, to try the app without GitHub. Nothing is sent anywhere."""

from __future__ import annotations

import hashlib
import json
import re
import struct
import zlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from pathlib import Path

from factory.errors import ConfigError
from factory.lessons import LESSONS_FILE, Lesson
from factory.notes import ASSUMPTION
from factory.review import as_notes, open_point
from factory.routes import RouteStep
from factory.standard import (
    ALWAYS,
    EVERY,
    IN_A_RUN,
    STANDARD_FILE,
    assumed,
    read_standard,
    short_name,
)
from factory.state import (
    Approval,
    Attempt,
    Clock,
    Event,
    RunState,
    Waiting,
    utc_now,
)
from factory.web.connect import APPS_PATH
from factory.web.owners import OWNERS_BRANCH, OWNERS_FILE, Owners
from factory.web.reading import REQUEST_FILE, ROOT, Reader
from factory.web.remote import AppRun, Comment, Issue
from factory.web.service import FACTORY_LOGIN, Service, Settings

BRANCH = "factory-runs"
VIEWER = "lucky1ravi"


@dataclass
class FakeRemote:
    """A stand-in for GitHub that keeps everything in memory."""

    clock: Clock = utc_now
    login: str = VIEWER
    files: dict[str, bytes] = field(default_factory=dict)
    found: list[Issue] = field(default_factory=list)
    said: dict[int, list[Comment]] = field(default_factory=dict)
    busy: set[int] = field(default_factory=set)
    started: list[tuple[str, dict[str, str]]] = field(default_factory=list)
    uploaded: list[tuple[str, dict[str, bytes], str]] = field(default_factory=list)
    # Whether the factory answers that nothing happens in a demo.
    answers: bool = False
    # The files of the other branches, such as the factory's own code.
    branches: dict[str, dict[str, bytes]] = field(default_factory=dict)
    is_private: bool = True
    # The runs of the apps' own workflows, by repository and workflow file.
    released: dict[tuple[str, str], list[AppRun]] = field(default_factory=dict)

    def viewer(self) -> str:
        return self.login

    def default_branch(self) -> str:
        return "master"

    def tree(self, branch: str) -> dict[str, str]:
        files = self.files if branch == BRANCH else self.branches.get(branch, {})
        return {path: _sha(data) for path, data in files.items()}

    def blob(self, sha: str) -> bytes:
        kept = [self.files, *self.branches.values()]
        return next(d for files in kept for d in files.values() if _sha(d) == sha)

    def app_runs(self, repo: str, workflow: str, most: int = 30) -> list[AppRun] | None:
        found = self.released.get((repo, workflow))
        return None if found is None else found[:most]

    def private(self) -> bool:
        return self.is_private

    def compare_url(self, branch: str) -> str:
        return f"https://github.com/demo/factory/compare/master...{branch}"

    def issues(self, label: str, state: str = "open") -> list[Issue]:
        return [i for i in self.found if label in i.labels and i.state == state]

    def comments(self, issue: int) -> list[Comment]:
        return list(self.said.get(issue, []))

    def busy_issues(self) -> set[int]:
        return set(self.busy)

    def put_files(
        self, branch: str, files: Mapping[str, bytes], message: str, start: str = ""
    ) -> None:
        self.uploaded.append((branch, dict(files), message))
        base = self.branches.get(branch) or self.branches.get(start, {})
        self.branches[branch] = {**base, **files}

    def open_issue(self, title: str, body: str) -> int:
        number = max([i.number for i in self.found] + list(self.said) + [0]) + 1
        now = self.clock().isoformat()
        self.found.insert(0, Issue(number, title, body, "open", (), now))
        return number

    def add_label(self, issue: int, label: str) -> None:
        self.found = [
            replace(i, labels=(*i.labels, label)) if i.number == issue else i
            for i in self.found
        ]

    def add_comment(self, issue: int, body: str) -> None:
        self.say(issue, self.login, body, self.clock().isoformat())
        if self.answers:
            text = "This is the demo, so nothing happens after your command."
            self.say(issue, FACTORY_LOGIN, text, self.clock().isoformat())

    def start_workflow(self, name: str, inputs: Mapping[str, str]) -> None:
        self.started.append((name, dict(inputs)))

    def say(self, issue: int, by: str, body: str, at: str) -> None:
        """Put a message on an issue."""
        messages = self.said.setdefault(issue, [])
        number = sum(map(len, self.said.values())) + 1
        messages.append(Comment(number, by, by == FACTORY_LOGIN, at, body))

    def lessons(self, lessons: list[Lesson]) -> None:
        """Keep the list of lessons."""
        data = {"lessons": [asdict(lesson) for lesson in lessons]}
        self.files[ROOT + LESSONS_FILE] = json.dumps(data).encode()

    def put(self, state: RunState, files: Mapping[str, str | bytes]) -> None:
        """Keep one run with its files."""
        folder = f"{ROOT}{state.run_id}/"
        for name, data in files.items():
            self.files[folder + name] = data.encode() if isinstance(data, str) else data
        self.files[folder + "state.json"] = json.dumps(state.to_json()).encode()


def demo_service(known: Settings, clock: Clock = utc_now) -> Service:
    """A service over made-up runs."""
    remote = FakeRemote(clock=clock, answers=True)
    listed = known.factory.home / APPS_PATH
    remote.branches["master"] = {APPS_PATH: listed.read_bytes()}
    _fill(remote, known)
    _released(remote, known, clock())
    team = Owners({"Counter": [VIEWER]}, {})
    team.set_product("smart-queue", VIEWER, "Counter")
    remote.branches[OWNERS_BRANCH] = {OWNERS_FILE: team.to_json()}
    return Service(remote, Reader(remote, BRANCH), known, clock, fetch=None)


def _released(remote: FakeRemote, known: Settings, now: datetime) -> None:
    """Made-up releases of one app, so that its history has something to show."""
    repo = next((a.repo for a in known.apps if a.name == "Todo list"), None)
    if not repo:
        return

    def run(title: str, conclusion: str, days: int) -> AppRun:
        at = (now - timedelta(days=days)).isoformat(timespec="seconds")
        return AppRun(title, conclusion, at, f"https://github.com/{repo}/actions")

    first, second = "1a2b3c4" + "0" * 33, "5d6e7f8" + "0" * 33
    remote.released[repo, "release.yml"] = [
        run(f"Release {second} to staging", "success", 1),
        run(f"Release {first} to production", "success", 6),
        run(f"Release {first} to staging", "success", 8),
        run(f"Release {first} to staging", "failure", 9),
    ]
    remote.released[repo, "uat.yml"] = [run(f"UAT passed {first}", "success", 7)]


def _sha(data: bytes) -> str:
    return hashlib.sha1(data, usedforsecurity=False).hexdigest()


def _route(known: Settings, name: str, tasks: int = 1) -> list[RouteStep]:
    """A run's steps, with the building steps once for each task."""
    steps: list[RouteStep] = []
    for step in known.workflow.routes[name]:
        if step.kind == "each_task":
            for number in range(1, tasks + 1):
                task = f"T-{number:03}"
                steps += [replace(inner, task=task) for inner in step.steps]
        else:
            steps.append(step)
    return steps


# What a new product has to reach, and what nobody said about it.
_TARGETS = (
    "Target: Users: 12 people of one team (measured: 12 accounts sign in)",
    "Target: Busiest hour: all 12 at once between 8 and 9 (measured: load test with "
    "12 people at once)",
    "Target: Growth: 30 people in a year (measured: load test with 30 people at once)",
    "Target: Speed: a page opens within 2 seconds (measured: timed on a phone with a "
    "4G connection) Assumed: nobody said this.",
    "Target: Downtime: at most 4 hours in a month (measured: a check every 5 "
    "minutes) Assumed: nobody said this.",
    "Target: Personal data: name, work email address and tasks (measured: the list "
    "of stored fields is compared with this)",
    "Target: Kept for: 30 days after somebody leaves (measured: a test account is "
    "gone after 30 days)",
    "Target: Laws: GDPR, because all users are in Germany (measured: the security "
    "review goes through its duties)",
    "Target: Devices and browsers: Chrome on laptops, Safari on iPhones (measured: "
    "every screen is opened in both)",
)
_ASSUMPTIONS = (
    "Assumption: Speed: a page opens within 2 seconds, also on a phone on the way.",
    "Assumption: Downtime: at most 4 hours in a month.",
    "Assumption: REQ-1, Add a task: the newest task comes first",
    "Assumption: REQ-2, Sign in: a password has at least 8 characters; after 5 wrong "
    "tries the person waits 15 minutes",
    "Assumption: The app is in English.",
)
_DECIDE = [
    {
        "title": "Who can join?",
        "now": "Anyone who opens the app can create an account.",
        "why": "You said 12 people of one team, but nothing stops anyone else.",
        "choices": [
            {"choice": "Anyone can join", "means": "As it is now", "change": ""},
            {
                "choice": "Only people I add",
                "means": "You enter their email address first",
                "change": "Only people whose email address the owner added can create "
                "an account.",
            },
            {
                "choice": "Everyone at our company",
                "means": "By the ending of their email address",
                "change": "Only people with an email address of our company can create "
                "an account.",
            },
        ],
        "about": ["Users"],
        "screen": "signup",
    },
    {
        "title": "How long may it be down?",
        "now": "At most 4 hours in a month.",
        "why": "Nobody sees their tasks while it is down. Nobody asked you about it.",
        "choices": [
            {"choice": "4 hours a month", "means": "As it is now", "change": ""},
            {
                "choice": "1 hour a month",
                "means": "Costs more to run",
                "change": "The app may be down for at most 1 hour in a month.",
            },
        ],
        "about": ["Downtime"],
    },
]
_THEMES = [
    {
        "title": "Tasks",
        "about": "The order of the list.",
        "requirements": ["REQ-1"],
    },
    {
        "title": "Signing in",
        "about": "Passwords and wrong tries.",
        "requirements": ["REQ-2"],
    },
]

# A big change in the middle of its building.
TASK_TITLES = (
    "Set up the calculator page",
    "Work out the monthly payment",
    "Show the yearly table",
    "Compare two loans",
    "Show prepayment savings",
    "Keep the last figures",
    "Make it work on a phone",
)


def _passed(state: RunState, ago: Callable[[float], str]) -> list[Attempt]:
    """A finished try of every agent before the step that the run has reached."""
    return [
        Attempt(
            agent=step.name,
            position=position,
            token=f"{step.name}-{position}",
            started_at=ago(90 - position),
            limit_usd=3,
            limit_seconds=1800,
            task=step.task,
            ended_at=ago(89 - position),
            usd=0.2,
            outcome="passed",
        )
        for position, step in enumerate(state.route[: state.position])
        if step.kind == "agent"
    ]


def _place(state: RunState, name: str, task: str) -> int:
    """Where this step of a task is on the route."""
    steps = enumerate(state.route)
    return next(i for i, step in steps if (step.name, step.task) == (name, task))


# A design, and the four documents about it. A real set is far longer.
_LOAN_DESIGN = {
    "02-prd.md": "# Home loan calculator\n\n## Requirements\n\n### REQ-1: Monthly "
    "payment\nWhat a customer pays each month.\n",
    "05-architecture.md": "# Architecture\n\n## Parts\n\nOne page in the app. "
    "Nothing is stored.\n",
    "05-data-model.md": "# Data model\n\nNo new table.\n",
}
_LOAN_DOCUMENTS = {
    "documents/solution-design.md": "# Solution design\n\n## The answer in short\n\n"
    "Customers see what a home loan costs each month before they ask the bank.\n",
    "documents/architecture.md": "# Architecture\n\n## The parts\n\n"
    "The page works out everything itself. Look at what leaves the phone: nothing.\n\n"
    "```mermaid\nflowchart LR\n"
    "  accTitle: The numbers a customer types never leave the phone\n"
    "  accDescr: The page fetches the rates once. It sends nothing back.\n"
    "  A([Customer]):::people --> B[Page in the app<br/>works out the cost]:::entry\n"
    "  B -->|asks once a day| C[Rates<br/>of the bank]:::service\n```\n",
    "documents/database-design.md": "# Database design\n\n## The tables\n\nThe "
    "calculator stores nothing, so there is no new table.\n",
    "documents/data-protection-and-security.md": "# Data protection and security\n\n"
    "## What is protected\n\nThe numbers a customer types never leave the phone.\n",
    "05-additions.md": "# Added by the design documents\n\nNone\n",
}


def _building(remote: FakeRemote, state: RunState, ago: Callable[[float], str]) -> None:
    """Task 1 is merged, and the Builder writes task 2."""
    state.position = _place(state, "builder", "T-002")
    state.attempts = _passed(state, ago)
    working = replace(state.attempts[-1], agent="builder", position=state.position)
    working.task, working.started_at = "T-002", ago(4)
    working.ended_at, working.outcome = None, None
    state.attempts.append(working)
    state.status = "working"
    listed = "".join(
        f"  - id: T-{number:03}\n    title: {title}\n"
        for number, title in enumerate(TASK_TITLES, 1)
    )
    remote.put(
        state,
        {
            REQUEST_FILE: "# Home loan calculator\n\nWork out what a loan costs.\n",
            "01-intake.yaml": "type: change\nsize: L\napp: smart-queue\n",
            "08-tasks.yaml": f"tasks:\n{listed}",
            **_LOAN_DESIGN,
            **_LOAN_DOCUMENTS,
        },
    )
    remote.busy.add(17)


def _picture(width: int, height: int, *stripes: tuple[int, int, int]) -> bytes:
    """A small picture with stripes, so that no file is needed for a made-up screen."""
    high = height // len(stripes)
    rows = b"".join((b"\0" + bytes(stripe) * width) * high for stripe in stripes)
    size = struct.pack(">2I5B", width, high * len(stripes), 8, 2, 0, 0, 0)
    parts = ((b"IHDR", size), (b"IDAT", zlib.compress(rows)), (b"IEND", b""))
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data))
        for kind, data in parts
    )


def _merging(remote: FakeRemote, state: RunState, ago: Callable[[float], str]) -> None:
    """Task 1 is merged, and task 2 waits for the same decision."""
    state.position = _place(state, "gate-3", "T-002")
    state.attempts = _passed(state, ago)
    state.approvals = [
        Approval(step.name, VIEWER, ago(90 - position), step.task, {})
        for position, step in enumerate(state.route[: state.position])
        if step.kind == "gate"
    ]
    built = {(one.agent, one.task): one for one in state.attempts}
    built["architect", None].left = [
        "A token that couldn't be printed isn't printed later. The printer was off."
    ]
    built["verifier", "T-001"].left = [
        "T-001: On old printers the number is pale. People may not read it."
    ]
    built["builder", "T-002"].left = [
        "T-002: A long name of a service runs over the edge of the paper. More than 24 "
        "letters don't fit."
    ]
    built["verifier", "T-002"].left = [
        # The same fault as the Builder's, in other words.
        "T-002: If a service has a long name, it runs over the edge of the paper on "
        "the small printer.",
        "T-002: No test used a real printer. Print one token before you release.",
    ]
    dark, light, white = (15, 118, 110), (238, 244, 243), (255, 255, 255)
    fresh: dict[str, str | bytes] = {
        "09-test-results.md": "# Test results\n\n58 of 58 tests passed.\n",
        "10-verification.yaml": "verdict: pass\n",
        **{
            f"screens/{name}{size}.png": _picture(width, 800, dark, light, white, light)
            for name in ("", "print-a-token-", "settings-")
            for size, width in (("desktop", 1280), ("phone", 390))
        },
    }
    fresh = {f"tasks/T-002/{name}": data for name, data in fresh.items()}
    built["builder", "T-002"].files = {name: "1" for name in fresh}
    pulls = "https://github.com/example/smart-queue/pull"
    state.pulls = {"T-001": f"{pulls}/41", "T-002": f"{pulls}/42"}
    state.app_tests = dict.fromkeys(state.pulls.values(), "passed")
    state.status, state.waiting = "waiting", Waiting("gate", "gate-3", ago(50))
    remote.put(
        state,
        {
            REQUEST_FILE: "# Print the token on paper\n\nSome people have no phone.\n",
            "01-intake.yaml": "type: change\nsize: M\napp: smart-queue\n",
            # It was designed before the factory wrote documents for clients.
            "02-prd.md": "# Print the token on paper\n\n## Requirements\n\n### REQ-1: "
            "Print\nStaff print a token with one press.\n",
            "05-architecture.md": "# Architecture\n\nThe app sends the token to the "
            "printer at the desk.\n",
            "05-data-model.md": "# Data model\n\nNo new table.\n",
            "08-tasks.yaml": "tasks:\n  - id: T-001\n    title: Print one token\n"
            "  - id: T-002\n    title: Choose the printer\n",
            **fresh,
        },
    )


def _fill(remote: FakeRemote, known: Settings) -> None:
    now = remote.clock()

    def ago(minutes: float) -> str:
        return (now - timedelta(minutes=minutes)).isoformat(timespec="seconds")

    def tried(
        agent: str,
        position: int,
        start: float,
        usd: float,
        files: tuple[str, ...] = (),
        task: str | None = None,
    ) -> Attempt:
        return Attempt(
            agent=agent,
            position=position,
            token=f"{agent}-{position}",
            started_at=ago(start),
            limit_usd=3,
            limit_seconds=1800,
            task=task,
            ended_at=ago(start - 6),
            usd=usd,
            outcome="passed",
            files={name: f"{name}-{position}" for name in files},
        )

    def run(
        number: int, title: str, kind: str, minutes: float, tasks: int = 1
    ) -> RunState:
        run_id = f"{number:04d}-{title.lower().replace(' ', '-')[:40]}"
        state = RunState(
            run_id=run_id,
            started_by=VIEWER,
            started_at=ago(minutes),
            source="",
            limit_usd=40,
            limit_hours=6,
            route=_route(known, kind, tasks),
            type=kind,
            size="M",
            app="smart-queue",
        )
        state.log.append(Event(ago(minutes), VIEWER, "started from an issue"))
        return state

    # A change that waits for the first approval.
    scope = run(12, "Let customers move their token to later", "change", 95)
    files = {
        REQUEST_FILE: "# Let customers move their token to later\n\n"
        "A customer who is running late should be able to move back in the queue.\n",
        "02-brief.md": "# Brief\n\nCustomers lose their place when they are late. "
        "They should be able to **move their token to later** once.\n",
        "02-prd.md": "# Requirements\n\n## What it does\n\n"
        "| No | Requirement |\n| --- | --- |\n"
        "| R1 | A waiting customer can move back by 1 to 5 places |\n"
        "| R2 | It works once for each token |\n"
        "| R3 | Staff see that a token was moved |\n\n"
        "## Not included\n\n- Moving forward in the queue\n",
        "03-spec-review.md": "# Review of the requirements\n\nOne open point was "
        "closed: a token that is already called can't be moved.\n",
        "prototype/index.html": _SCREEN,
        "standards.md": "# Our standard tools\n",
    }
    scope.attempts = [
        tried("intake-router", 0, 94, 0.02, ("01-intake.yaml",)),
        tried("product-analyst", 1, 86, 0.71, ("02-brief.md", "02-prd.md")),
        tried("spec-critic", 2, 70, 0.44, ("03-spec-review.md",)),
        tried("prototype-builder", 3, 58, 1.12, ("prototype/index.html",)),
    ]
    files["01-intake.yaml"] = "type: change\nsize: M\napp: smart-queue\n"
    scope.position = next(i for i, s in enumerate(scope.route) if s.name == "gate-1")
    scope.status = "waiting"
    scope.waiting = Waiting("gate", "gate-1", ago(38))
    scope.open_points = ["A token can move by at most 5 places."]
    remote.put(scope, files)
    remote.say(
        12,
        FACTORY_LOGIN,
        "**Gate 1: Scope and prototype. Your decision is needed.**\n\n"
        "Nobody decided these points yet, so please check them:\n"
        "- A token can move by at most 5 places.",
        ago(38),
    )

    fresh = run(18, "A to-do list for the team", "new_product", 70)
    fresh.app, fresh.limit_usd, fresh.limit_hours = None, 400, 60
    fresh.attempts = [
        tried("intake-router", 0, 69, 0.02, ("01-intake.yaml",)),
        tried("product-analyst", 1, 60, 0.94, ("02-brief.md", "02-prd.md")),
        tried("spec-critic", 2, 45, 0.51, ("03-spec-review.md",)),
        tried("prototype-builder", 3, 35, 1.08, ("prototype/index.html",)),
    ]
    todo = _todo(known.factory.home / STANDARD_FILE)
    fresh.attempts[1].notes = [*_TARGETS, *_ASSUMPTIONS, *todo.notes]
    fresh.attempts[2].notes = [*as_notes({"decide": _DECIDE, "themes": _THEMES})]
    fresh.attempts[3].left = [
        "REQ-2; signup: The field for the password shows what somebody types."
    ]
    fresh.open_points = [
        "REQ-1; list: The page promises something that isn't true yet. Without "
        "internet it says that a task was saved. Say that it is saved later.",
        *todo.opened,
    ]
    fresh.position = next(
        i for i, step in enumerate(fresh.route) if step.name == "gate-1"
    )
    fresh.status = "waiting"
    fresh.waiting = Waiting("gate", "gate-1", ago(20))
    remote.put(
        fresh,
        {
            REQUEST_FILE: "# A to-do list for the team\n\nI add a task, tick it off "
            "and delete it.\n",
            "01-intake.yaml": "type: new_product\nsize: M\napp: null\n",
            "02-brief.md": "# A to-do list\n\n## Goal\nEach person sees what is left "
            "to do.\n",
            "02-prd.md": todo.requirements,
            "03-spec-review.md": todo.review,
            "prototype/index.html": _TODO_SCREENS,
            # Too much for one go, so its cut is approved with the prototype.
            "15-product-plan.md": "# A to-do list: the plan\n",
            "15-modules.yaml": _TODO_CUT,
            **todo.files,
        },
    )

    # A request with a question.
    ask = run(14, "Send a reminder before an appointment", "change", 40)
    ask.attempts = [
        tried("intake-router", 0, 39, 0.02, ("01-intake.yaml",)),
        tried("product-analyst", 1, 30, 0.35),
    ]
    ask.attempts[1].outcome = "asked"
    ask.position = 1
    ask.status = "waiting"
    ask.waiting = Waiting(
        "answer",
        "product-analyst",
        ago(24),
        "1. How long before the appointment does it go? (suggested: 2 hours)\n"
        "   - Choose one: 1 hour | 2 hours | 1 day\n"
        "2. How is the customer told? (suggested: Email)\n"
        "   - Choose any: Email | SMS | WhatsApp\n"
        "3. Which appointments get a reminder? (suggested: All booked ones)\n"
        "   - Choose one: All booked ones | Only new customers | Only long visits | "
        "Only paid visits | Only if the customer asks | Staff choose each time\n"
        "4. What happens if the message can't be sent? (suggested: Try once more, "
        "then tell the desk)",
        back_to=1,
    )
    remote.put(
        ask,
        {
            REQUEST_FILE: "# Send a reminder before an appointment\n\nPeople forget.\n",
            "01-intake.yaml": "type: change\nsize: M\napp: smart-queue\n",
        },
    )

    remote.say(
        14,
        FACTORY_LOGIN,
        "**Agent 1 (Intake & Router) is done.** A medium change to smart-queue.",
        ago(38),
    )
    remote.say(
        14,
        FACTORY_LOGIN,
        "Agent 2 (Product Analyst) has read the request.\n\nFour points need an answer "
        "before it can write the requirements.",
        ago(24),
    )

    # A small fix that an agent works on.
    fix = run(15, "Wrong waiting time after a break", "small_fix", 12)
    fix.attempts = [tried("intake-router", 0, 11, 0.02, ("01-intake.yaml",))]
    builder = tried("test-designer", 1, 9, 0.0)
    builder.ended_at, builder.outcome = None, None
    fix.attempts.append(builder)
    fix.position, fix.status, fix.limit_usd = 1, "working", 5
    remote.put(
        fix,
        {
            REQUEST_FILE: "# Wrong waiting time after a break\n\nIt counts the "
            "break as service time.\n",
            "01-intake.yaml": "type: small_fix\nsize: S\napp: smart-queue\n",
        },
    )
    remote.busy.add(15)

    # A finished one.
    done = run(9, "People on hold keep their place", "small_fix", 60 * 26)
    done.attempts = [
        tried("intake-router", 0, 60 * 26, 0.02, ("01-intake.yaml",)),
        tried("test-designer", 1, 60 * 25.8, 0.31, ("07-test-plan.md",)),
        tried("builder", 2, 60 * 25.5, 0.22, ("09-test-results.md",)),
        tried("verifier", 3, 60 * 25.2, 0.18, ("10-verification.yaml",)),
    ]
    done.approvals = [
        Approval("gate-3", VIEWER, ago(60 * 25), None, done.versions),
    ]
    done.position, done.status = len(done.route), "done"
    remote.put(
        done,
        {
            REQUEST_FILE: "# People on hold keep their place\n\nThey lose it today.\n",
            "01-intake.yaml": "type: small_fix\nsize: S\napp: smart-queue\n",
            "07-test-plan.md": "# Test plan\n\n- A held customer is called next.\n",
            "09-test-results.md": "# Test results\n\n41 of 41 tests passed.\n",
            "10-verification.yaml": "verdict: pass\n",
        },
    )

    # One that reached its money limit.
    stopped = run(11, "Rating stars on the board", "small_fix", 60 * 3)
    stopped.attempts = [tried("intake-router", 0, 60 * 3, 0.02, ("01-intake.yaml",))]
    stopped.position, stopped.status, stopped.limit_usd = 1, "stopped", 5
    stopped.stop_reason = "The run reached its money limit of US$5."
    remote.put(
        stopped,
        {
            REQUEST_FILE: "# Rating stars on the board\n\nShow the last rating.\n",
            "01-intake.yaml": "type: small_fix\nsize: S\napp: smart-queue\n",
        },
    )

    _building(remote, run(17, "Home loan calculator", "change", 95, 7), ago)
    _merging(remote, run(19, "Print the token on paper", "change", 95, 2), ago)

    remote.lessons(
        [
            Lesson(
                "L1",
                "product-analyst",
                "smart-queue",
                "avoid",
                "Say in each requirement what staff see, not only the customer.",
                "Staff must see it too, you forgot them again.",
                VIEWER,
                ago(30),
                scope.run_id,
            ),
            Lesson(
                "L2",
                "prototype-builder",
                None,
                "keep",
                "Show the screen with real-looking sample data.",
                "I liked the sample data.",
                VIEWER,
                ago(60 * 24),
                done.run_id,
                "approved",
                VIEWER,
                everywhere=True,
                repeats=1,
                examples=["examples/L2/index.html"],
            ),
            Lesson(
                "L3",
                "product-analyst",
                "smart-queue",
                "avoid",
                "Write every date as day, month name and year.",
                "The dates are unclear.",
                VIEWER,
                ago(60 * 48),
                scope.run_id,
                "approved",
                VIEWER,
                ago(60 * 47),
                case="lesson-tests/L3",
                test="failed",
                test_note="The brief still says 03/04.",
            ),
        ]
    )

    remote.found = [
        Issue(16, "Dark mode for the display board", "", "open", ("factory",), ago(1)),
        Issue(2, "Daily work of the factory", "", "open", ("factory-daily",), ago(900)),
        Issue(
            13,
            "smart-queue, S2: The board stops updating",
            "**S2**, since 09:10.\n\n## What people notice\n\nThe board shows old "
            "numbers until it is reloaded.",
            "open",
            ("operations",),
            ago(200),
        ),
    ]
    remote.say(
        2,
        FACTORY_LOGIN,
        "### What needs somebody\n\n- **Waiting**, `0012`: Gate 1 has waited since "
        "this morning. Next: approve it or send it back.",
        ago(600),
    )

    # A large product that is built in milestones, two milestones in.
    plan = run(30, "Gear lending for our club", "new_product", 9000)
    plan.app, plan.position, plan.status = None, len(plan.route), "done"
    plan.log.append(Event(ago(8000), "factory", "finished"))
    remote.put(
        plan,
        {
            REQUEST_FILE: "# Gear lending for our club\n\nMembers take out gear.\n\n"
            + _GEAR_FORM,
            "15-product-plan.md": _GEAR_PLAN,
            "15-modules.yaml": _GEAR_MODULES,
        },
    )
    remote.files[f"{ROOT}memory/club-gear.md"] = _GEAR_PLAN.encode()
    first = run(31, "Club Gear M1 Borrow and return", "new_product", 7000, tasks=6)
    first.app, first.position, first.status = None, len(first.route), "done"
    first.attempts = [tried("builder", 9, 6000, 84.0, task="T-001")]
    first.attempts[0].ended_at = ago(6000 - 26 * 60)
    first.attempts[0].limit_seconds = 200_000
    first.log.append(Event(ago(4000), "factory", "finished"))
    remote.put(
        first,
        {
            REQUEST_FILE: "# Club Gear M1: Borrow and return\n\nMembers take gear "
            "out and bring it back.\n\n" + _GEAR_FORM
        },
    )
    second = run(32, "Club Gear M2 Plan ahead", "new_product", 3000, tasks=4)
    second.app = None
    second.position = next(
        i for i, step in enumerate(second.route) if step.task == "T-002"
    )
    second.attempts = [tried("builder", second.position, 300, 21.5, task="T-001")]
    second.status = "ready"
    remote.put(
        second,
        {
            REQUEST_FILE: "# Club Gear M2: Plan ahead\n\nMembers reserve gear.\n\n"
            + _GEAR_FORM
        },
    )


_SCREEN = """<!doctype html>
<meta charset="utf-8">
<style>
 body{font:16px system-ui;margin:0;padding:24px;background:#eef4f3;color:#0f2f2c}
 .card{background:#fff;border-radius:12px;padding:20px;max-width:360px}
 button{font:inherit;padding:10px 16px;border:0;border-radius:8px;
        background:#0f766e;color:#fff;cursor:pointer}
</style>
<div class="card">
  <h1>Token A-42</h1>
  <p id="place">3 people are ahead of you.</p>
  <button onclick="document.getElementById('place').textContent=
    'Moved. 6 people are ahead of you.';this.disabled=true">Move me later</button>
</div>
"""

_ROWS = "\n".join(
    f"| {topic} | {target} | {measured} | {'Assumed' if left else 'Your request'} |"
    for topic, target, measured, left in re.findall(
        r"Target: (.+?): (.+) \(measured: (.+)\)(.*)", "\n".join(_TARGETS)
    )
)
# As long as a real document, so that one can see how it reads. The three places
# are for what the list of what every product has adds to it.
_TODO_REQUIREMENTS = f"""# A to-do list for the team

## Goal

Each of the 12 people in the team sees what is left to do, on a laptop at the office and
on a phone on the way. Nobody has to ask around in the morning who takes care of what.

## Users

- Team member: adds tasks, ticks them off and deletes them. What somebody ticks off on
  the phone is ticked off on their laptop too, within a few seconds.
- Owner: does the same, and also adds people and takes them out when they leave.
{{kind}}
## Targets

| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
{_ROWS}

## Requirements

### REQ-1: Add a task

A person writes what has to be done and presses Add or Enter. The task is in the list at
once, also without internet, and it is saved as soon as there is a connection again.

- Suggested: the newest task comes first
- REQ-1.a: Given an empty list, when a person adds "Order the new chairs", then it is
  the only task in the list, and the field is empty again for the next one.
- REQ-1.b: Given no internet, when a person adds a task, then the page says that it is
  saved later, and the task is still there when the app is opened again.

### REQ-2: Sign in

A person signs in with their email address and a password, and stays signed in for 30
days on this device, or until they sign out.

- Suggested: a password has at least 8 characters
- Suggested: after 5 wrong tries the person waits 15 minutes
- REQ-2.a: Given a person who signed in on a laptop, when they sign in on a phone too,
  then both show the same tasks.

### REQ-3: Tick off and delete

A task that is ticked off goes to the end of the list, where everybody still sees that
it is done. A deleted task is gone for everybody, after one question whether that is
right.

- REQ-3.a: Given a task, when somebody ticks it off, then the others see it as done
  within 5 seconds, without loading the page again.
{{built}}{{settled}}
## Not included

- Due dates and reminders. The team decides about them after the first month.
"""
# What the request and the answers say about the to-do list, by the words of the list
# of what every product has. Nobody said whether it takes money. Any other word: no.
_IS_IT = {
    "accounts": ("Yes", "Your request"),
    "company": ("Yes", "Your answer"),
    "sells": ("No", "Assumed"),
    "messages": ("Yes", "Your answer"),
    "services": ("Yes", "Your answer"),
}
# What a person decided about a point of that list, or what stands for them. Nobody
# said which other systems it works with.
_SETTLED = {
    "S-1": ("The 12 people of your own team", "Your request"),
    "S-23": ("Taken out", "Your answer"),
    "S-24": ("Doesn't apply: nobody approves anything in a to-do list", "Your answer"),
    "S-32": (
        "Doesn't apply: the only emails are the invitation and the link for a "
        "forgotten password, and an account needs both",
        "Your answer",
    ),
    "S-34": ("Doesn't apply: no advertising is sent", "Your answer"),
    "S-35": ("Email only", "Your answer"),
    "S-36": ("Doesn't apply: there is no news to collect", "Your answer"),
    "S-47": ("12 people now, all at the same moment, and 30 in a year", "Your request"),
    "S-48": (
        "At most the last hour of work is lost, and it runs again within 4 hours",
        "Your answer",
    ),
    "S-57": ("You help, by email, within 2 working days", "Your answer"),
    "S-59": ("English only, and you check the words", "Your answer"),
    "S-71": ("No chat bot", "Your answer"),
    "S-74": ("No other system apart from the email service", "Assumed"),
    "S-81": ("No older system: the list on paper is typed in by hand", "Your answer"),
    "S-82": ("In India, and nothing leaves the country", "Your answer"),
}
# The names of the requirements that build the other points. A point that isn't named
# here gets its own first words as the name.
_BUILDS = {
    "S-12": "Join by invitation",
    "S-13": "A forgotten password",
    "S-72": "Wrong tries in a row",
    "S-75": "Where you are signed in",
    "S-76": "No flood on the sign-in page",
    "S-83": "Set up the connection to the email service",
    "S-14": "A second step to sign in",
    "S-15": "A lost phone",
    "S-16": "Told about changes",
    "S-17": "Change the email address",
    "S-18": "Close an account",
    "S-21": "The list of permissions",
    "S-61": "Roles",
    "S-62": "Groups",
    "S-63": "Permissions come through roles only",
    "S-64": "Changes to roles count at once",
    "S-22": "Somebody is always in charge",
    "S-25": "Daily changes without a developer",
    "S-73": "Logo, languages and parts",
    "S-26": "Emails that failed",
    "S-29": "A record of who did what",
    "S-65": "Record and monitoring run on their own",
    "S-31": "The list of messages",
    "S-33": "Sender and replies",
    "S-66": "Set up the email service",
    "S-53": "The list of services",
    "S-55": "The first task without help",
    "S-56": "Say that something is wrong",
    "S-60": "Names and times of any country",
}
# A point that the list asks as a question is built in the words of its answer.
_ANSWERS = {
    "S-12": "Only people whom the owner invited by email can create an account",
}
# What the reviewer of the requirements doesn't believe, and what they say about it.
_DOUBTED = "S-27"
_PROBLEM = (
    "You wrote that everybody should read on the first morning that the old list on "
    "paper is gone. The requirements leave such a notice for later."
)
_FIX = "Add a requirement for it."
_DOUBT = {
    "where": f"{_DOUBTED}, Requirements",
    "title": "The notice for everybody that you asked for is left out",
    "what": f"{_PROBLEM} {_FIX}",
}
# The first of the requirements that the list adds.
_FIRST_BUILT = 4


@dataclass(frozen=True)
class _Todo:
    """The made-up to-do list, against the list of what every product has."""

    requirements: str
    review: str
    # What the analyst assumed about that list, and what the reviewer wants changed.
    notes: tuple[str, ...] = ()
    opened: tuple[str, ...] = ()
    files: Mapping[str, str] = field(default_factory=dict)


def _table(head: str, rows: Sequence[Sequence[str]]) -> str:
    lines = [head, "--- | --- | ---", *(" | ".join(row) for row in rows)]
    return "".join(f"| {line} |\n" for line in lines)


def _todo(path: Path) -> _Todo:
    """The to-do list's requirements and their review, with this list settled.

    A factory without the list, or with one that can't be read, shows the run as
    before there was a list.
    """
    without = _Todo(
        _TODO_REQUIREMENTS.format(kind="", built="", settled=""),
        "# Review of the requirements\n\n## Issues\nNone\n",
    )
    try:
        standard = read_standard(path)
    except (ConfigError, OSError):
        return without
    if not standard.points:
        return without
    words = [word for word in standard.words if word != EVERY]
    is_it = {word: _IS_IT.get(word, ("No", "Your answer")) for word in words}
    yes = {word for word, (said, _) in is_it.items() if said == "Yes"}
    built: list[str] = []
    rows: list[tuple[str, ...]] = []
    for point in standard.for_product(yes):
        if point.number in _SETTLED:
            rows.append((point.number, *_SETTLED[point.number]))
        elif point.kind == ALWAYS or point.number in _BUILDS:
            name = f"REQ-{_FIRST_BUILT + len(built)}"
            title = _BUILDS.get(point.number) or short_name(point.expected)
            says = _ANSWERS.get(point.number, point.expected).rstrip(".")
            built.append(
                f"\n### {name}: {title}\n\n{says}.\n\n- Standard: {point.number}\n"
            )
        else:
            rows.append((point.number, "Later", "Your answer"))
    requirements = _TODO_REQUIREMENTS.format(
        kind="\n## Kind of product\n\n"
        + _table("Word | Is it? | From", [(word, *is_it[word]) for word in words]),
        built="".join(built),
        settled="\n## Standard\n\n" + _table("Point | Settled | From", rows),
    )
    doubted = any(row[:2] == (_DOUBTED, "Later") for row in rows)
    issue = [
        f"### 1. Should fix: {_DOUBT['title']}",
        f"- About: {_DOUBT['where']}",
        f'- Line: 02-prd.md, "| {_DOUBTED} | Later |"',
        f"- Problem: {_PROBLEM}",
        f"- Fix: {_FIX}",
    ]
    checked = [
        *((word, "yes", "The request and the answers say so") for word in words),
        *(
            (
                (number, "no", "You asked for it on the first morning")
                if doubted and number == _DOUBTED
                else (number, "yes", "As you answered")
            )
            for number, *_ in rows
        ),
    ]
    scope = [
        (f"REQ-{number + 1}", "in", "The request or the list asks for it")
        for number in range(_FIRST_BUILT - 1 + len(built))
    ]
    review = "\n".join(
        [
            "# Review of the requirements\n\n## Issues\n",
            *(issue if doubted else ["None"]),
            "\n## Scope\n",
            _table("Requirement | Scope | Why", scope),
            "## Standard\n",
            _table("Row | True | Why", checked),
        ]
    )
    return _Todo(
        requirements,
        review,
        tuple(f"{ASSUMPTION}{line}" for line in assumed(standard, requirements)),
        (open_point(_DOUBT),) if doubted else (),
        {IN_A_RUN: path.read_text(encoding="utf-8")},
    )


# Like a real prototype, it opens each screen by its name after the #.
_TODO_SCREENS = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>To-do list</title>
<style>
 body{font:18px/1.45 system-ui;margin:0;background:#f7f7fb;color:#1d2440}
 header{background:#3b3f8f;color:#fff;padding:20px;font-size:22px;font-weight:600}
 main{padding:20px}
 ul{list-style:none;margin:20px 0;padding:0}
 li{background:#fff;border-radius:10px;padding:14px;margin:0 0 10px}
 label.field{display:block;margin-bottom:14px}
 .field input{box-sizing:border-box;width:100%;font:inherit;padding:12px;
              border:1px solid #747a9c;border-radius:8px}
 button{font:inherit;padding:12px 18px;border:0;border-radius:8px;
        background:#3b3f8f;color:#fff;cursor:pointer}
</style>
<body></body>
<script>
 const task = (name, done) => `<li><label><input type="checkbox" ${done || ''}>
   <span>${name}</span></label></li>`;
 const screens = {
   list: `<header>My tasks</header><main>
     <label class="field">New task <input></label>
     <button onclick="add()">Add</button>
     <ul>${task('Order the new chairs')}${task('Call the printer')}
     ${task('Send the March report', 'checked')}</ul></main>`,
   signup: `<header>Create your account</header><main>
     <label class="field">Email address <input></label>
     <label class="field">Password <input></label>
     <button onclick="location.hash = 'list'">Create account</button></main>`,
 };
 const add = () => {
   const field = document.querySelector('.field input');
   const line = document.querySelector('li').cloneNode(true);
   line.querySelector('span').textContent = field.value;
   document.querySelector('ul').prepend(line);
   field.value = '';
 };
 const draw = () => {
   document.body.innerHTML = screens[location.hash.slice(1)] || screens.list;
 };
 addEventListener('hashchange', draw);
 draw();
</script>
"""

_TODO_CUT = """modules:
  - id: M1
    name: Accounts and my tasks
    requirements: [REQ-1, REQ-2, REQ-3]
    depends_on: []
    request: People sign in and keep a list of tasks.
    in: [Creating an account and signing in, "Adding, ticking off and deleting a task"]
    out: [Sharing a task, Paid plans]
    done_when: [A person signs in on a phone and sees the tasks from the laptop.]
  - id: M2
    name: Sharing and reminders
    requirements: [REQ-4, REQ-5]
    depends_on: [M1]
    request: People share a task and are reminded of it.
    in: [Sharing a task with somebody, A reminder by email]
    out: [Paid plans]
    done_when: [A person shares a task, and the other one sees it.]
  - id: M3
    name: Plans and money
    requirements: [REQ-6, REQ-7]
    depends_on: [M1]
    needs_from_you: [An account with a payment service]
    request: People buy a paid plan.
    in: [Paid plans, Invoices]
    out: []
    done_when: [A person buys a paid plan and gets an invoice.]
"""

_GEAR_FORM = (
    "## The app\n\n"
    "### New app name\n\nClub Gear\n\n"
    "### New app kind\n\nWeb app with sign-in and a database\n"
)
_GEAR_PLAN = "# Club Gear: the plan\n\n## Milestones\n\nFour milestones.\n"
_GEAR_MODULES = """modules:
  - id: M1
    name: Borrow and return
    requirements: [REQ-1, REQ-2, REQ-3, REQ-4, REQ-5, REQ-6, REQ-7, REQ-8, REQ-9]
    depends_on: []
    request: Members sign in, see the gear, take it out and bring it back.
    in: [Sign-in, The list of gear, Taking out and bringing back]
    out: [Reservations, Deposits]
    done_when: [A member takes a tent out and brings it back.]
  - id: M2
    name: Plan ahead
    requirements: [REQ-10, REQ-11, REQ-12, REQ-13, REQ-14, REQ-15]
    depends_on: [M1]
    request: Members reserve gear and are reminded to bring it back.
    in: [Reservations, Reminders, The list of overdue gear]
    out: [Deposits]
    done_when: [A member reserves a tent for next Saturday.]
  - id: M3
    name: Deposits
    requirements: [REQ-16, REQ-17, REQ-18]
    depends_on: [M1]
    needs_from_you: [An account with a payment service, The deposit for each piece]
    request: Costly gear needs a deposit by card.
    in: [A deposit by card, Keeping a part after damage]
    out: []
    done_when: [A member pays a deposit and takes a boat out.]
  - id: M4
    name: The year in figures
    requirements: [REQ-19, REQ-20]
    depends_on: [M2, M3]
    request: The secretary sees the use of each piece in a year.
    in: [Use of gear in a year, Saving it as a file]
    out: []
    done_when: [The secretary saves the year as a file.]
"""
