"""The modules of a planned product: which are built, and which can be started.

The approved plan of a product is kept under the app's name. The run that wrote it also
holds the list of modules. A module's own run is known by its title, which begins with
the app's name and the module's number, such as "Bench Tracker M2: positions".
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace

import yaml

from factory import creating, milestones
from factory.config import Factory
from factory.state import RunState
from factory.web import views
from factory.web.reading import REQUEST_FILE, Reader, Run, Snapshot

PLAN_FILE = "15-product-plan.md"
MODULES_FILE = "15-modules.yaml"


@dataclass(frozen=True)
class Module:
    id: str
    name: str
    release: int | None
    request: str
    # done, needs_you, under_way, starting, stopped or not_started.
    state: str
    # The run to open, if there is one.
    run_id: str | None
    # Modules that this one builds on and that aren't done.
    waits_for: tuple[str, ...]
    # What is in, what is out and how one sees that it is done. Older plans say none.
    scope_in: tuple[str, ...] = ()
    scope_out: tuple[str, ...] = ()
    done_when: tuple[str, ...] = ()
    # What the open run is doing or waits for, as one sentence.
    doing: str = ""
    # What all runs of this module cost, and the faults the finished one left.
    spent_usd: float = 0.0
    open_faults: int = 0
    finished_at: str | None = None
    # Its design is approved, so the next module may be designed already.
    designed: bool = False
    # The tracker. Modules of one wave don't need each other. 0 if unknown.
    wave: int = 0
    requirements: int = 0
    # Tasks merged, and tasks planned. Both 0 before the tasks are cut.
    tasks_done: int = 0
    tasks_all: int = 0
    # How often a person approved or sent back, over all its runs.
    approvals: int = 0
    # What the person must give before it can be built.
    needs_from_you: tuple[str, ...] = ()
    # What it will likely cost, from finished milestones. None if too few are finished.
    estimate_usd: float | None = None
    # Hours that agents worked on it, over all its runs, and the likely hours.
    hours: float = 0.0
    estimate_hours: float | None = None
    # It changed or added requirements of the product, so the plan may need a look.
    changed_product: bool = False


@dataclass(frozen=True)
class Product:
    app: str
    plan_run: str
    modules: tuple[Module, ...]
    # When the plan was approved. Older than a module's end means: not looked at since.
    planned_at: str | None = None
    # False while the design of what all milestones share is still made or waits.
    ready: bool = True


def products(
    snapshot: Snapshot, reader: Reader, factory: Factory, starting: Sequence[str] = ()
) -> list[Product]:
    """Each product with an approved plan. `starting` holds the titles of requests
    that have no run yet."""
    found: dict[str, Product] = {}
    for run in snapshot.runs:
        sha = run.files.get(PLAN_FILE)
        listed = run.files.get(MODULES_FILE)
        if not sha or not listed:
            continue
        app = _app_of(run, reader)
        if not app or app in found or snapshot.plans.get(_slug(app)) != sha:
            continue
        entries = _entries(reader.blob(listed).decode("utf-8", "replace"))
        if entries:
            modules = _modules(app, run, entries, snapshot, reader, factory, starting)
            log = run.state.log
            at = log[-1].at if log else None
            ready = run.state.status == "done"
            found[app] = Product(app, run.state.run_id, modules, at, ready)
    return [_estimated(found[app], found.values()) for app in sorted(found)]


# What the log says when a finished milestone changed the product's requirements.
CHANGED_IT = "now have what"
# An estimate from one finished milestone is a guess, so it is given from two on.
ENOUGH = 2


def _estimated(product: Product, every: Iterable[Product]) -> Product:
    """Say what each open milestone will likely cost: what finished ones cost for
    each requirement, times its requirements."""
    done = [m for p in every for m in p.modules if m.state == "done" and m.requirements]
    if len(done) < ENOUGH:
        return product
    count = sum(m.requirements for m in done)
    rate = sum(m.spent_usd for m in done) / count
    time = sum(m.hours for m in done) / count
    return replace(
        product,
        modules=tuple(
            (
                replace(
                    m,
                    estimate_usd=round(rate * m.requirements, 2),
                    estimate_hours=round(time * m.requirements, 1),
                )
                if m.state != "done" and m.requirements
                else m
            )
            for m in product.modules
        ),
    )


def _tasks(state: RunState) -> tuple[int, int]:
    """How many tasks of a run are merged, and how many it has."""
    last: dict[str, int] = {}
    for at, step in enumerate(state.route):
        if step.task:
            last[step.task] = at
    return sum(at < state.position for at in last.values()), len(last)


def _slug(app: str) -> str:
    """The name of the file that keeps a plan, as `Records.memory` makes it."""
    return app.lower().replace(" ", "-")


def _app_of(run: Run, reader: Reader) -> str | None:
    """The app a run is about. A new app doesn't exist yet, so its request names it."""
    if run.state.app:
        return run.state.app
    sha = run.files.get(REQUEST_FILE)
    if not sha:
        return None
    wanted = creating.in_request(reader.blob(sha).decode("utf-8", "replace"))
    return wanted.name if wanted else None


def _entries(text: str) -> list[dict[str, object]]:
    """The modules as written. A list that can't be read shows nothing."""
    try:
        listed = yaml.safe_load(text)["modules"]
        return [dict(entry) for entry in listed if entry["id"] and entry["request"]]
    except (yaml.YAMLError, KeyError, TypeError, ValueError):
        return []


def _modules(
    app: str,
    plan: Run,
    entries: Sequence[dict[str, object]],
    snapshot: Snapshot,
    reader: Reader,
    factory: Factory,
    starting: Sequence[str],
) -> tuple[Module, ...]:
    states: dict[str, tuple[str, str | None]] = {}
    runs: dict[str, list[Run]] = {}
    for entry in entries:
        number = str(entry["id"])
        title = re.compile(rf"(?:{re.escape(app)}\s+)?{re.escape(number)}\b", re.I)
        own = [
            run
            for run in snapshot.runs
            if run is not plan
            and title.match(run.title)
            and _app_of(run, reader) == app
        ]
        # A title that only says "M2" could be about any product.
        sent = any(
            title.match(t) and t.lower().startswith(app.lower()) for t in starting
        )
        states[number] = _state(own, sent)
        runs[number] = own
    order = milestones.waves(
        {str(entry["id"]): _lines(entry.get("depends_on")) for entry in entries}
    )
    built: list[Module] = []
    for entry in entries:
        number = str(entry["id"])
        state, run_id = states[number]
        needs = entry.get("depends_on")
        release = entry.get("release")
        shown = next((r for r in runs[number] if r.state.run_id == run_id), None)
        done = shown if shown and state == "done" else None
        built.append(
            Module(
                id=number,
                name=str(entry.get("name", number)),
                release=release if isinstance(release, int) else None,
                request=str(entry["request"]).strip(),
                state=state,
                run_id=run_id,
                waits_for=tuple(
                    str(one)
                    for one in (needs if isinstance(needs, list) else [])
                    if states.get(str(one), ("",))[0] != "done"
                ),
                scope_in=_lines(entry.get("in")),
                scope_out=_lines(entry.get("out")),
                done_when=_lines(entry.get("done_when")),
                doing=(
                    views.summary(shown, factory).headline
                    if shown and state in ("needs_you", "under_way")
                    else ""
                ),
                spent_usd=round(sum(r.state.spent_usd for r in runs[number]), 2),
                open_faults=len(done.state.left_over) if done else 0,
                finished_at=done.state.log[-1].at if done and done.state.log else None,
                designed=shown is not None and _designed(shown.state),
                wave=order.get(number, 0),
                requirements=len(_lines(entry.get("requirements"))),
                tasks_done=_tasks(shown.state)[0] if shown else 0,
                tasks_all=_tasks(shown.state)[1] if shown else 0,
                approvals=sum(len(r.state.approvals) for r in runs[number]),
                needs_from_you=_lines(entry.get("needs_from_you")),
                hours=round(
                    sum(r.state.seconds_worked for r in runs[number]) / 3600, 1
                ),
                changed_product=done is not None
                and any(CHANGED_IT in event.what for event in done.state.log),
            )
        )
    return tuple(built)


def _designed(state: RunState) -> bool:
    """Whether the run is past its last approval of scope or design."""
    for at, step in enumerate(state.route):
        if step.name == milestones.FIRST_HELD:
            return state.position >= at
    # Tasks have taken the place of the steps before them only after that point.
    return any(step.task for step in state.route[: state.position + 1])


def _lines(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    return tuple(line for one in value if (line := str(one).strip()))


def _state(runs: Sequence[Run], sent: bool) -> tuple[str, str | None]:
    """Where a module is, from its runs, newest first."""
    for run in runs:
        if run.state.status == "done":
            return "done", run.state.run_id
    for run in runs:
        if run.state.status != "stopped":
            waiting = run.state.waiting if run.state.status == "waiting" else None
            yours = waiting is not None and waiting.kind in views.NEEDS_A_PERSON
            return "needs_you" if yours else "under_way", run.state.run_id
    if sent:
        return "starting", None
    if runs:
        return "stopped", runs[0].state.run_id
    return "not_started", None
