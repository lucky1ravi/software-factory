"""Turn the records into what the screens show."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from statistics import median
from typing import Any

import yaml

from factory import asking, design_set, papers
from factory import review as reviewing
from factory.asking import Asked
from factory.config import Factory, Workflow
from factory.creating import Wanted, in_request
from factory.documents import PRD
from factory.engine import FIRST_APPROVAL, KEPT_WORK, PRODUCT_PLAN
from factory.known import EVERY_AGENT
from factory.lessons import Lesson, doubts
from factory.limits import spent_on
from factory.messages import APP_TESTS
from factory.milestones import MODULES
from factory.notes import sort_notes
from factory.pages import PARTS
from factory.plain import Why, why
from factory.routes import RouteStep, folder_of
from factory.standard import IN_A_RUN, in_words, share_in
from factory.state import RunState, Waiting
from factory.web.reading import REQUEST_FILE, Run, Snapshot

# Waiting of these kinds ends only when a person does something.
NEEDS_A_PERSON = ("gate", "answer", "decision", "code")
# Fewer finished runs of one size than this say nothing about the next one.
ENOUGH_RUNS = 3
RULE_FILES = {
    "apps.yaml": "Apps the factory knows",
    "brand.md": "Brand rules",
    "code-map.md": "What the app does today",
    "coding-rules.md": "Coding rules",
    "earlier-work.md": "What was built before",
    "industry.md": "Industry duties",
    "prices.yaml": "Price list",
    "product-standard.md": "What every product has",
    "standards.md": "Standards",
    "workflow.yaml": "Steps, limits and gates",
}
# The stage that wrote a file, by the number at the start of its name.
STAGES = {
    "00": "Scope",
    "01": "Scope",
    "02": "Scope",
    "03": "Scope",
    "15": "Scope",
    "04": "Design",
    "05": "Design",
    "06": "Design",
    "07": "Build",
    "08": "Build",
    "09": "Build",
    "10": "Build",
    "11": "Release",
}
# Patches, which are named for what is in them and not for the step that wrote them.
CODE_TITLES = {
    "07-acceptance": "Acceptance tests (code)",
    "07-held-out": "Held-back tests (code)",
    "09-change": "Code change",
    "11-change": "Code change for the release",
    "12-change": "Change of the app's own documents",
}
TITLES = {
    "00-request": "Your request",
    "00-answers": "Your answers",
    "00-sources": "What you attached",
    "01-intake": "Intake form",
    "02-brief": "Brief",
    "02-prd": "Requirements",
    "03-spec-review": "Review of the requirements",
    "04-prototype-notes": "Notes on the prototype",
    "04-prototype-review": "Review of the prototype",
    "04-design-review": "Review of the design",
    "05-architecture": "Architecture",
    "05-data-model": "Data model",
    "05-cost-estimate": "Cost estimate",
    "05-contract": "Contract between the apps",
    "05-additions": "Added by the design documents",
    "06-threat-model": "Security review",
    "06-security-review": "Security review of the code",
    "07-test-plan": "Test plan",
    "07-held-out": "Held-back tests",
    "07-put-off": "Held-back tests for a later task",
    "08-tasks": "Tasks",
    "09-build-log": "Build log",
    "09-test-results": "Test results",
    "09-security-scan": "Security checks",
    "09-sbom": "Package list",
    "10-verification": "Independent check",
    "11-release-plan": "Release plan",
    "15-product-plan": "Product plan",
    "15-modules": "Modules",
    "product-plan": "The product's plan",
    "12-facts": "Facts for the handover",
    "12-code-map": "The app's description, brought up to date",
    "12-handover": "Handover",
    "12-lessons": "Lessons",
    "14-overview": "Overview of the period",
    "14-report": "Report of the day",
    "prototype/index": "Prototype you can click",
    "starter": "The ready-made start of this product",
}
# What a person told an agent, by how they said it.
SAID_TITLES = {"again": "Advice for the agent", "change": "Change of the request"}


@dataclass(frozen=True)
class Person:
    """Who is using the app, and what they may do."""

    login: str
    approver: bool
    # The gates this person may decide, which can be more than an approver's.
    gates: tuple[str, ...] = ()


@dataclass(frozen=True)
class Mark:
    """One step on the small track of a run."""

    kind: str
    state: str
    label: str
    # In a run that changes several apps: whose step this is.
    app: str | None = None


@dataclass(frozen=True)
class Summary:
    """One line about a run."""

    id: str
    issue: int | None
    title: str
    app: str | None
    type: str | None
    status: str
    waiting: str | None
    since: str | None
    needs_you: bool
    working_on: str
    headline: str
    spent_usd: float
    # The part of spent_usd that is held for a try that hasn't ended.
    held_usd: float
    limit_usd: float
    steps_done: int
    steps: int
    started_at: str
    started_by: str
    track: tuple[Mark, ...]
    # When a finished run ended. None while it isn't finished.
    finished_at: str | None = None


@dataclass(frozen=True)
class Step:
    """One step of a run's route."""

    kind: str
    label: str
    number: int | None
    task: str | None
    state: str
    tries: int
    usd: float
    # When the work in hand began. Empty for every other step.
    since: str = ""
    app: str | None = None


@dataclass(frozen=True)
class TaskName:
    """A task of a big change, as people know it."""

    id: str
    title: str
    app: str | None = None


@dataclass(frozen=True)
class Document:
    """A file of a run that a person can open."""

    name: str
    title: str
    group: str
    new: bool
    # Against what the files were when a person last decided: "new", "changed" or
    # "same". Empty when nobody has decided on this run yet.
    since: str = ""


@dataclass(frozen=True)
class Choice:
    """An agent that work can be sent back to."""

    agent: str
    label: str


@dataclass(frozen=True)
class Actions:
    """What this person can do to this run now."""

    approve: str | None = None
    send_back: str | None = None
    send_back_to: tuple[Choice, ...] = ()
    answer: bool = False
    again: bool = False
    # One more try after work was turned down needs advice. After a crash it doesn't.
    advice_needed: bool = False
    resume: bool = False
    needs_app_name: bool = False
    create_app: bool = False
    stop: bool = False
    limit: bool = False
    change: bool = False
    # The four design documents, for a request that began without them.
    documents: bool = False


@dataclass(frozen=True)
class Detail:
    """Everything about one run."""

    summary: Summary
    steps: tuple[Step, ...]
    documents: tuple[Document, ...]
    actions: Actions
    question: str
    # The same questions one by one, so that each gets its own answer.
    questions: tuple[Asked, ...]
    # What the product has to reach, and what nobody said. For the first gate.
    targets: tuple[str, ...]
    assumptions: tuple[str, ...]
    notes: tuple[str, ...]
    open_points: tuple[str, ...]
    # Faults that stay in the app and things that nobody checked, to the run's end.
    left_over: tuple[str, ...]
    # The same, sorted for a person who has to decide at a gate.
    review: reviewing.Review
    pulls: Mapping[str, str]
    # The one of them that this decision is about, or nothing.
    pull: str
    # The folder of the app in hand, for a run that changes several.
    part: str
    # How the app's own tests on GitHub ended, for the change that waits for you.
    app_tests: Mapping[str, str] | None
    minutes_used: float
    minutes_limit: float
    log: tuple[Mapping[str, str], ...]
    # A decision counts only for what the person saw. This changes when the run does.
    seen: str
    # The agents that somebody can praise or fault, and whether this person can.
    agents: tuple[Choice, ...] = ()
    feedback: bool = False
    tasks: tuple[TaskName, ...] = ()
    # Why it waits and what each button does. None while it runs or once it's over.
    why: Why | None = None
    # The app that the request form asked for, while there is none yet.
    new_app: Wanted | None = None


def person(login: str, workflow: Workflow) -> Person:
    """Whether this login may approve."""
    approvers = workflow.approvers + workflow.backup
    folded = login.casefold()
    return Person(
        login,
        folded in {n.casefold() for n in approvers},
        tuple(
            gate
            for gate in workflow.gates
            if folded in {n.casefold() for n in workflow.may_approve(gate)}
        ),
    )


def estimate(snapshot: Snapshot, workflow: Workflow) -> list[dict[str, Any]]:
    """What finished runs of each size took, and where a run of that size stops."""
    rows = []
    for size, limit in workflow.limits.runs.items():
        done = [
            run.state
            for run in snapshot.runs
            if run.state.status == "done" and run.state.size == size
        ]
        row: dict[str, Any] = {
            "size": size,
            "runs": len(done),
            "limit_usd": limit.usd,
            "limit_hours": limit.hours,
            "past": None,
        }
        if len(done) >= ENOUGH_RUNS:
            row["past"] = {
                "usd": round(median(s.spent_usd for s in done), 2),
                "usd_low": round(min(s.spent_usd for s in done), 2),
                "usd_high": round(max(s.spent_usd for s in done), 2),
                "agent_minutes": round(median(s.seconds_worked for s in done) / 60),
                # From the request to the end, with the time it waited for people.
                "hours": round(median(_hours(s) for s in done), 1),
            }
        rows.append(row)
    return rows


def _hours(state: RunState) -> float:
    ended = state.log[-1].at if state.log else state.started_at
    took = datetime.fromisoformat(ended) - datetime.fromisoformat(state.started_at)
    return took.total_seconds() / 3600


def today_usd(snapshot: Snapshot, workflow: Workflow, now: datetime) -> float:
    """What today's agents have cost, by the factory's time zone."""
    states = [run.state for run in snapshot.runs]
    return spent_on(now.astimezone(workflow.timezone).date(), states, workflow.timezone)


def usd_by_month(snapshot: Snapshot, workflow: Workflow) -> list[dict[str, Any]]:
    """What the agents cost in each month of the factory's time zone, newest first."""
    found: dict[str, float] = {}
    for run in snapshot.runs:
        for attempt in run.state.attempts:
            at = datetime.fromisoformat(attempt.started_at)
            month = f"{at.astimezone(workflow.timezone):%Y-%m}"
            found[month] = found.get(month, 0.0) + attempt.counted_usd
    return [
        {"month": m, "usd": round(found[m], 2)} for m in sorted(found, reverse=True)
    ]


def summary(run: Run, factory: Factory) -> Summary:
    """One run in one line."""
    state = run.state
    waiting = state.waiting if state.status == "waiting" else None
    working = ""
    if state.status in ("working", "ready") and state.position < len(state.route):
        working = _label(factory, state.step)
    return Summary(
        id=state.run_id,
        issue=run.issue,
        title=run.title,
        app=" + ".join(state.apps) if state.apps else state.app,
        type=state.type,
        status=state.status,
        waiting=waiting.kind if waiting else None,
        since=waiting.since if waiting else None,
        needs_you=bool(waiting and waiting.kind in NEEDS_A_PERSON),
        working_on=working,
        headline=_headline(state, factory),
        spent_usd=round(state.spent_usd, 2),
        held_usd=round(sum(a.counted_usd for a in state.paid if not a.ended_at), 2),
        limit_usd=state.limit_usd,
        steps_done=min(state.position, len(state.route)),
        steps=len(state.route),
        started_at=state.started_at,
        started_by=state.started_by,
        finished_at=state.log[-1].at if state.status == "done" and state.log else None,
        track=tuple(
            Mark(step.kind, _where(state, index), _step_label(step, factory), step.app)
            for index, step in enumerate(state.route)
        ),
    )


def _asks(waiting: Waiting | None) -> bool:
    return waiting is not None and waiting.kind == "answer"


def task_files(state: RunState, name: str) -> list[tuple[str | None, str]]:
    """Where a run keeps its lists of tasks: one, or one for each of its apps."""
    if not state.apps:
        return [(None, name)]
    return [(app, f"{folder_of(app)}/{name}") for app in state.apps]


def task_names(text: str, app: str | None = None) -> tuple[TaskName, ...]:
    """The tasks in 08-tasks.yaml. A file that can't be read names none."""
    try:
        listed = yaml.safe_load(text)["tasks"]
        return tuple(
            TaskName(str(task["id"]), str(task["title"]), app) for task in listed
        )
    except (yaml.YAMLError, KeyError, TypeError):
        return ()


# The newest review of the requirements. It says which rows of the list it doubts.
SPEC_REVIEW = "03-spec-review.md"


def list_files(state: RunState) -> tuple[str, ...]:
    """The files that say how a run stands against the list of what every product has.

    The run's copy of the list is enough to show the words of a point in the place
    of its number. How the requirements settle it is shown at the first gate only.
    The plan and the request say whether the run builds one module of a planned
    product, which has only a share of the list. The run's own list of modules is
    the cut into milestones that a person approves with the rest.
    """
    waiting = state.waiting if state.status == "waiting" else None
    at_gate = waiting is not None and waiting.kind == "gate"
    first = at_gate and state.step.name == FIRST_APPROVAL
    if not first:
        return (IN_A_RUN,)
    return (IN_A_RUN, PRD, SPEC_REVIEW, PRODUCT_PLAN, REQUEST_FILE, MODULES)


def _cut(state: RunState, texts: Mapping[str, str]) -> tuple[reviewing.Milestone, ...]:
    """The milestones that a person approves at the first gate of a large product.

    A run that only plans shows its plan as the document it is.
    """
    if MODULES not in list_files(state) or state.type == "plan":
        return ()
    return reviewing.milestones(texts.get(MODULES, ""))


def _listed(
    state: RunState, texts: Mapping[str, str], apps: Collection[str] = ()
) -> reviewing.Listed | None:
    """What these files say about the list. Nothing for a run without the list.

    `apps` are the names of the apps that the factory knows. The title of a module's
    request begins with one of them, or with the name of the app that it asks for.
    """
    have = {name: texts.get(name, "") for name in list_files(state)}
    request = have.get(REQUEST_FILE, "")
    wanted = in_request(request)
    names = (*apps, *([wanted.name] if wanted else []))
    share = share_in(have.get(PRODUCT_PLAN, ""), request, names)
    return reviewing.read_listed(
        have[IN_A_RUN], have.get(PRD, ""), have.get(SPEC_REVIEW, ""), share
    )


def for_people(texts: Mapping[str, str], typed: bool = False) -> Callable[[str], str]:
    """Puts the words of a point of the list in the place of its number.

    People read what the agents wrote for each other, and "S-27" tells them nothing.
    `typed` is for what a person wrote themselves: the start of their lines stays.
    """
    # The words of a point need the list alone, whatever the run settles of it.
    known = reviewing.read_listed(texts.get(IN_A_RUN, ""))
    if known is None:
        return str
    return lambda text: in_words(text, known.standard, places=not typed)


def detail(
    run: Run,
    factory: Factory,
    workflow: Workflow,
    who: Person,
    tasks: tuple[TaskName, ...] = (),
    texts: Mapping[str, str] | None = None,
    apps: Collection[str] = (),
) -> Detail:
    """Everything about one run, for one person.

    `texts` holds what `list_files` names, as far as the run has it, and `apps` the
    names of the apps that the factory knows.
    """
    state = run.state
    plain = for_people(texts or {})
    typed = for_people(texts or {}, typed=True)
    waiting = state.waiting if state.status == "waiting" else None
    question = plain(waiting.note if waiting else (state.stop_reason or ""))
    if state.status not in ("waiting", "stopped"):
        question = ""
    may = actions(run, factory, workflow, who)
    noted = sort_notes(state.notes)
    return Detail(
        summary=summary(run, factory),
        steps=tuple(
            _step(state, index, step, factory, workflow)
            for index, step in enumerate(state.route)
        ),
        documents=tuple(documents(run)),
        actions=may,
        question=question,
        questions=asking.read(question) if _asks(waiting) else (),
        # A point that is already listed as open isn't listed a second time.
        targets=noted.targets,
        assumptions=noted.assumptions,
        notes=tuple(n for n in noted.others if n not in state.open_points),
        open_points=tuple(state.open_points),
        left_over=tuple(map(plain, state.left_over)),
        review=replace(
            reviewing.build(
                state.notes,
                state.open_points,
                state.left_over,
                state.seen_faults,
                _listed(state, texts or {}, apps),
            ),
            milestones=_cut(state, texts or {}),
        ),
        pulls=state.pulls,
        pull=state.pulls.get(state.change, "") if state.route else "",
        part=state.part,
        app_tests=app_tests_of(state),
        minutes_used=round(state.seconds_worked / 60, 1),
        minutes_limit=state.limit_hours * 60,
        log=tuple({"at": e.at, "by": e.by, "what": typed(e.what)} for e in state.log),
        seen=seen(state),
        agents=_agents_that_worked(state, factory),
        feedback=who.approver or who.login.casefold() == state.started_by.casefold(),
        tasks=tasks,
        why=why(state, _about(state, factory), _allowed(may)),
    )


def app_tests_of(state: RunState) -> Mapping[str, str] | None:
    """What GitHub's tests said about the change whose merge is still to come."""
    gate = state.waiting is not None and state.waiting.kind == "gate"
    if not (state.status == "done" or (state.status == "waiting" and gate)):
        return None
    address = state.pulls.get(state.change)
    result = state.app_tests.get(address or "", "")
    if result not in APP_TESTS:
        return None
    return {"result": result, "text": APP_TESTS[result]}


def _about(state: RunState, factory: Factory) -> str:
    """The agent that the run waits for or about, by its title."""
    name = state.waiting.what if state.waiting else ""
    return factory.agents[name].title if name in factory.agents else "agent"


def _allowed(may: Actions) -> frozenset[str]:
    return frozenset(name for name, value in vars(may).items() if value)


def _agents_that_worked(state: RunState, factory: Factory) -> tuple[Choice, ...]:
    worked = {a.agent for a in state.attempts if a.agent in factory.agents}
    order = sorted(worked, key=lambda name: factory.agents[name].number)
    return tuple(Choice(name, _agent(factory, name)) for name in order)


def lesson_list(lessons: Sequence[Lesson], factory: Factory) -> list[dict[str, Any]]:
    """Every lesson, the waiting ones first, then the newest."""
    order = {"waiting": 0, "approved": 1, "rejected": 2}
    now = datetime.now(UTC)
    texts = {one.id: one.text for one in lessons if one.status != "rejected"}
    newest = sorted(lessons, key=lambda one: one.at, reverse=True)
    return [
        {
            **asdict(one),
            "where": one.where(),
            "never": one.never,
            "always": one.always,
            # The earlier lesson that a waiting one seems to repeat.
            "like": one.like if one.like in texts else "",
            "examples": len(one.examples),
            "test": one.test,
            "test_note": one.test_note,
            "like_text": texts.get(one.like, ""),
            "doubts": doubts(one, lessons, now),
            "agent_title": (
                _agent(factory, one.agent) if one.agent in factory.agents else one.agent
            ),
        }
        for one in sorted(newest, key=lambda one: order[one.status])
    ]


def known_list(
    factory: Factory, off: frozenset[str] = frozenset()
) -> list[dict[str, Any]]:
    """The mistakes that agents are told about from the first day."""
    return [
        {
            "id": one.id,
            "rule": one.rule,
            "source": one.source,
            "url": one.url,
            "agents": [
                {"name": name, "title": _agent(factory, name)}
                for name in factory.agents
                if one.reaches(name)
            ],
            "every_agent": EVERY_AGENT in one.agents,
            "on": one.id not in off,
        }
        for one in factory.known
    ]


def seen(state: RunState) -> str:
    """A short mark of what a person looks at: the step, the wait and the files."""
    waiting = state.waiting
    parts = [
        state.status,
        state.position,
        waiting.since if waiting else "",
        sorted(state.versions.items()),
        state.pulls,
        state.tested,
        # Only bad news changes what a person decides on.
        sorted(
            (address, result)
            for address, result in state.app_tests.items()
            if result not in ("waiting", "passed", "none")
        ),
    ]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:16]


def document_control(
    state: RunState, factory: Factory, name: str
) -> list[tuple[str, str]]:
    """What a formal document says about itself: version, status and who did what."""
    made = [attempt for attempt in state.attempts if name in attempt.files]
    marks = [attempt.files[name] for attempt in made]
    version = 1 + sum(a != b for a, b in zip(marks, marks[1:], strict=False))
    approved = [a for a in state.approvals if marks and a.files.get(name) == marks[-1]]
    status = "Approved" if approved else "Draft, not approved"
    rows = [
        ("Document", f"{state.run_id}/{name}"),
        ("Version", f"{version}.0"),
        ("Status", status),
        ("Requested by", state.started_by),
    ]
    if made:
        rows.append(
            ("Prepared by", _label(factory, RouteStep("agent", made[-1].agent)))
        )
        rows.append(("Date", (made[-1].ended_at or made[-1].started_at)[:10]))
    rows += [("Approved by", f"{a.by} on {a.at[:10]}") for a in approved]
    return rows


def documents(run: Run) -> list[Document]:
    """The files that a person can read: their request, then the oldest step first."""
    state = run.state
    new = state.new_files if state.status == "waiting" else set()
    before, now = _decided_on(state), state.versions
    apps = {folder_of(app): app for app in state.apps}
    in_tasks = any(_of_app(path, apps)[1].startswith("tasks/") for path in run.files)
    found = []
    for path in sorted(run.files, key=_reading_order):
        hidden = path == "state.json" or path.startswith(f"{KEPT_WORK}/")
        # The parts of a prototype are for its builder. People open the page.
        # The drawings are in the documents that they belong to.
        drawn = path.startswith(f"{design_set.PICTURES}/")
        if hidden or drawn or path.endswith("/pages.json") or f"{PARTS}/" in path:
            continue
        app, name = _of_app(path, apps)
        if "screens/" in name:
            group = "How it looks"
        elif name in RULE_FILES or name.startswith("lessons/"):
            group = "Rules that this run uses"
        elif name.startswith("prototype/"):
            group = "Prototype"
        elif name.startswith("comments/"):
            group = "What you told the agents"
        else:
            group = _stage(name, in_tasks)
        since = ""
        if path in new and before is not None:
            was = before.get(path)
            since = "new" if was is None else "same" if was == now[path] else "changed"
        title = f"{app}: {title_of(name)}" if app else title_of(name)
        found.append(Document(path, title, group, path in new, since))
    return found


def _reading_order(path: str) -> tuple[bool, str]:
    """The request first. The design documents stand as a client reads them."""
    if path in papers.files():
        return True, f"{papers.FOLDER}/{papers.files().index(path)}"
    return path != REQUEST_FILE, path


def _stage(name: str, in_tasks: bool) -> str:
    """Which stage of the work a document belongs to, as on the progress bar."""
    folder = name.partition("/")[0]
    if folder in ("tasks", "merged"):
        return "Build"
    if name in papers.files():
        return "Design documents"
    if folder in ("sources", "adr"):
        return "Scope" if folder == "sources" else "Design"
    # Where the work is done task by task, what checks all of it is for the release.
    if in_tasks and name.startswith(("06-security-review", "09-", "10-")):
        return "Release"
    return STAGES.get(name[:2], "Docs")


def _of_app(path: str, apps: Mapping[str, str]) -> tuple[str, str]:
    """Which app a file is about, and its name in that app's folder."""
    for folder, app in apps.items():
        if path.startswith(f"{folder}/"):
            return app, path.removeprefix(f"{folder}/")
    return "", path


def _decided_on(state: RunState) -> dict[str, str] | None:
    """The versions of the files when a person last approved or sent back."""
    decided = [
        datetime.fromisoformat(event.at)
        for event in state.log
        if event.what.startswith("approved gate-")
        or (event.what.startswith("sent gate-") and " back to " in event.what)
    ]
    if not decided:
        return None
    return {
        name: version
        for attempt in state.attempts
        if attempt.ended_at and datetime.fromisoformat(attempt.ended_at) <= decided[-1]
        for name, version in attempt.files.items()
    }


# The pictures of the changed app, by the end of their file names.
SCREEN_TITLES = {"desktop": "On a computer", "phone": "On a phone"}


def _screen_title(stem: str) -> str:
    screen, _, size = stem.rpartition("-")
    shown = SCREEN_TITLES.get(size)
    if not shown:
        return stem
    return f"{_as_words(screen)}: {shown.lower()}" if screen else shown


def title_of(name: str) -> str:
    """What a person reads in place of a file's name."""
    if name in RULE_FILES:
        return RULE_FILES[name]
    if name in papers.files():
        return papers.standard()[papers.files().index(name)].title
    folder, _, rest = name.partition("/")
    stem = name.rsplit(".", 1)[0]
    if folder == "tasks" and "/" in rest:
        task, _, file = rest.partition("/")
        return f"{task}: {title_of(file)}"
    if folder == "merged":
        return f"{rest.rsplit('.', 1)[0]}: Merged code"
    if folder == "adr":
        number, _, words = rest.rsplit(".", 1)[0].partition("-")
        if number.isdigit() and words:
            return f"Decision {number}: {_as_words(words)}"
    if folder == "sources":
        return f"Source {rest.rsplit('.', 1)[0]}"
    if "screens/" in name:
        return _screen_title(stem.rsplit("/", 1)[1])
    if folder == "lessons":
        return f"Lessons for the {_as_words(rest.rsplit('.', 1)[0])}"
    if folder == "comments":
        said, _, number = rest.rsplit(".", 1)[0].rpartition("-")
        gate = said.removeprefix("gate-")
        words = SAID_TITLES.get(said, _as_words(said))
        # The number says in which order they said it.
        return f"{number}. {words if gate == said else f'Sent back at Gate {gate}'}"
    if folder == "runs":
        # What the auditor read of another run. Its merged code has no folder there.
        run, _, file = rest.partition("/")
        about = title_of(f"merged/{file}" if file.startswith("T-") else file)
        return f"Request {run.partition('-')[0].lstrip('0')}: {about}"
    if name.startswith("prototype/pictures/"):
        screen, _, words = stem.rsplit("/", 1)[1].partition("-")
        if not words:
            return name
        joint = " " if words.isdigit() else ": "
        return f"{screen.capitalize()}{joint}{words.replace('-', ' ')}"
    if name.endswith(".patch"):
        return CODE_TITLES.get(stem, name)
    return TITLES.get(stem, name)


def _as_words(slug: str) -> str:
    # The name of a file has no apostrophe: "today-s-rooms" means "Today's rooms".
    words = re.sub(r"-s(?=-|$)", "'s", slug).replace("-", " ")
    return words[:1].upper() + words[1:]


def actions(run: Run, factory: Factory, workflow: Workflow, who: Person) -> Actions:
    """What the factory would accept from this person now. It checks again itself."""
    state = run.state
    documents = who.approver and not design_set.not_now(state, run.files)
    if state.status == "done":
        return Actions(documents=documents)
    asked = who.approver or who.login.casefold() == state.started_by.casefold()
    waiting = state.waiting.kind if state.status == "waiting" and state.waiting else ""
    gate = state.step.name if waiting == "gate" else None
    choices: tuple[Choice, ...] = ()
    if gate not in who.gates:
        gate = None
    if gate:
        choices = _send_back_to(state, factory, workflow, gate)
    back = state.waiting.back_to if state.waiting else None
    return Actions(
        approve=gate,
        send_back=gate,
        send_back_to=choices,
        answer=waiting == "answer" and asked,
        again=who.approver
        and (
            (waiting in ("decision", "agent", "plan") and back is not None)
            or (state.status == "stopped" and _has_worked(state))
        ),
        advice_needed=state.status == "stopped" or not state.last_broke,
        resume=who.approver and (state.status == "stopped" or waiting == "code"),
        needs_app_name=waiting == "code" and state.app is None,
        create_app=waiting == "code" and state.app is None and who.approver,
        stop=asked and state.status != "stopped",
        limit=who.approver,
        change=asked
        and waiting in ("gate", "answer", "decision")
        and any(a.agent == "product-analyst" for a in state.attempts),
        documents=documents,
    )


def _has_worked(state: RunState) -> bool:
    """Whether there is a step of an agent that advice could go to."""
    return any(step.kind == "agent" for step in state.route[: state.position + 1])


def _send_back_to(
    state: RunState, factory: Factory, workflow: Workflow, gate: str
) -> tuple[Choice, ...]:
    worked = {a.agent for a in state.attempts if a.task in (None, state.step.task)}
    usual = workflow.gates[gate].sends_back_to
    order = sorted(
        worked, key=lambda name: (name != usual, factory.agents[name].number)
    )
    return tuple(Choice(name, _agent(factory, name)) for name in order)


def _step(
    state: RunState,
    index: int,
    step: RouteStep,
    factory: Factory,
    workflow: Workflow,
) -> Step:
    tries = [a for a in state.attempts if a.position == index]
    if step.kind == "gate":
        label = workflow.gates[step.name].title
        number: int | None = int(step.name.removeprefix("gate-"))
    elif step.kind == "each_task":
        label, number = "Build each task", None
    else:
        spec = factory.agents[step.name]
        label, number = spec.title, spec.number
    return Step(
        step.kind,
        label,
        number,
        step.task,
        _where(state, index),
        len(tries),
        round(sum(a.counted_usd for a in tries), 2),
        tries[-1].started_at if tries and _where(state, index) == "working" else "",
        step.app,
    )


def _where(state: RunState, index: int) -> str:
    """Whether a step is done, under way or still to come."""
    if index < state.position or state.status == "done":
        return "done"
    return state.status if index == state.position else "later"


def _step_label(step: RouteStep, factory: Factory) -> str:
    """A short name for a step, for the small track."""
    if step.kind == "gate":
        return step.name.replace("gate-", "Gate ")
    if step.kind == "each_task":
        return "Tasks"
    return factory.agents[step.name].title


def _headline(state: RunState, factory: Factory) -> str:
    """One plain sentence about where the run is."""
    match state.status:
        case "done":
            return "Finished"
        case "stopped":
            return "Stopped"
        case "working":
            return f"{_label(factory, state.step)} is working"
        case "ready":
            return f"Next: {_label(factory, state.step)}"
    waiting = state.waiting
    if waiting is None:
        return "Waiting"
    match waiting.kind:
        case "gate" if waiting.note:
            return "The merge didn't work, so it waits for you again"
        case "gate":
            return "Waits for your approval"
        case "answer":
            count = len(asking.read(waiting.note))
            return (
                f"Has {count} questions for you"
                if count > 1
                else "Has a question for you"
            )
        case "decision":
            return "Needs your decision"
        case "plan":
            return "Waits until your Claude plan is free again"
        case "code":
            return "Needs the app's code"
        case "agent":
            return "Waits for an agent that isn't built yet"
        case "earlier":
            return "Waits until the milestone before it is finished"


def _label(factory: Factory, step: RouteStep) -> str:
    if step.kind == "agent":
        return _agent(factory, step.name)
    return step.name.replace("gate-", "Gate ")


def _agent(factory: Factory, name: str) -> str:
    spec = factory.agents[name]
    return f"Agent {spec.number}, {spec.title}"


# The states that a list of runs can be filtered by.
STATES = ("needs_you", "under_way", "done", "stopped")
PAGE_MOST = 100
SORTS: dict[str, Callable[[Summary], Any]] = {
    "issue": lambda run: run.issue or 0,
    "title": lambda run: run.title.casefold(),
    "app": lambda run: (run.app or "").casefold(),
    "kind": lambda run: run.type or "",
    "state": lambda run: STATES.index(state_of(run)),
    "started": lambda run: run.started_at,
    "finished": lambda run: run.finished_at or "",
    "spent": lambda run: run.spent_usd,
}


def state_of(run: Summary) -> str:
    if run.needs_you:
        return "needs_you"
    return run.status if run.status in ("done", "stopped") else "under_way"


def apps_of(run: Summary) -> list[str]:
    """The apps that a run is about. A change to several apps counts for each."""
    return run.app.split(" + ") if run.app else []


def page_of_runs(
    runs: Sequence[Summary],
    words: str = "",
    state: str = "",
    kind: str = "",
    product: str = "",
    sort: str = "started",
    down: bool = True,
    page: int = 0,
    size: int = 25,
    among: frozenset[str] | None = None,
    every: bool = False,
) -> dict[str, Any]:
    """The runs that match, sorted, one page of them."""
    wanted = words.casefold().split()
    found = []
    for run in runs:
        text = " ".join(
            str(part or "")
            for part in (run.issue, run.title, run.app, run.headline, run.started_by)
        ).casefold()
        if (
            all(word in text for word in wanted)
            and (not state or state_of(run) == state)
            and (not kind or run.type == kind)
            and (not product or product in apps_of(run))
            and (among is None or not among.isdisjoint(apps_of(run)))
        ):
            found.append(run)
    # Runs that are equal keep a steady order.
    found.sort(key=lambda run: run.id)
    found.sort(key=SORTS.get(sort, SORTS["started"]), reverse=down)
    size = max(1, min(size, PAGE_MOST))
    page = max(0, min(page, (len(found) - 1) // size if found else 0))
    # For a file of the whole list, all that match are given.
    rows = found if every else found[page * size : (page + 1) * size]
    return {"rows": rows, "total": len(found), "page": page}


def products(runs: Sequence[Summary]) -> list[dict[str, Any]]:
    """What each app has had, has now, and needs, without its runs."""
    own: dict[str, list[Summary]] = {}
    for run in runs:
        for name in apps_of(run):
            own.setdefault(name, []).append(run)
    found = []
    for name, mine in own.items():
        waiting = sorted((r for r in mine if r.needs_you), key=lambda r: r.since or "")
        ended = [r.finished_at for r in mine if r.finished_at]
        times = [r.started_at for r in mine] + ended
        found.append(
            {
                "name": name,
                "open": sum(r.status not in ("done", "stopped") for r in mine),
                "finished": sum(r.status == "done" for r in mine),
                "needsYou": len(waiting),
                "fixes": sum(r.type == "small_fix" for r in mine),
                "next": (
                    {"id": waiting[0].id, "title": waiting[0].title}
                    if waiting
                    else None
                ),
                "lastActivity": max(times),
                # A change to several apps has its money shared out.
                "spentUsd": round(sum(r.spent_usd / len(apps_of(r)) for r in mine), 2),
            }
        )
    return found


# How many ended runs the first screen is given. The rest is asked for by page.
RECENT = 20


def current(runs: Sequence[Summary]) -> list[Summary]:
    """What is not over, and what finished last."""
    done = sorted(
        (r for r in runs if state_of(r) == "done"),
        key=lambda r: r.finished_at or "",
        reverse=True,
    )[:RECENT]
    return [r for r in runs if state_of(r) in ("needs_you", "under_way")] + done


def latest_first(runs: Sequence[Summary]) -> list[Summary]:
    """Runs that wait for a person come first, then the newest."""
    return sorted(runs, key=lambda run: (run.needs_you, run.started_at), reverse=True)
