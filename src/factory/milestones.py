"""Milestones: a large product is cut into modules, and each is a run of its own.

A run whose requirements are too many for one go ends at its first approval. Its
modules are then started one by one, from the list that the approved plan gives.

Work one milestone ahead: the next module is designed while this one is built.

A module's run is known by its title, which begins with the app's name and the module's
number, such as "Bench Tracker M3: candidates". A later module of the same app stops
before its tests and tasks are written, until the earlier one is merged or given up.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import yaml

from factory import creating
from factory.records import Records
from factory.state import RunState

# The first step that depends on what is really built. Everything before it is design.
FIRST_HELD = "test-designer"
# What the architect is told when the earlier module has been merged.
CHECK_AGAIN = (
    "The milestone before this one is now finished. Check your design against the code "
    "and earlier-work.md as they are now. Change only what no longer fits, and list "
    'it under "Changes", or say there that nothing did.'
)

# The list of modules that the Product Planner hands over, and where a cut is approved.
MODULES, APPROVED_AT = "15-modules.yaml", "gate-1"
# How many milestones the product's size allows. The program writes it for the planner.
CUT_SIZE = "cut-size.yaml"
# Where the design of what all milestones share is approved. The run ends there.
DESIGNED_AT = "gate-2"
# How the file about a run's own milestone begins.
BUILDS = re.compile(r"# This run builds milestone (M\d+) of ")


def cut(folder: Path) -> list[str]:
    """The modules that this run's own plan cuts the product into. Empty if none."""
    try:
        listed = yaml.safe_load((folder / MODULES).read_text("utf-8"))["modules"]
        return [str(one["id"]) for one in listed]
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return []


def only_planned(state: RunState, folder: Path) -> bool:
    """Whether a run wrote requirements and ended with its cut, so it built nothing."""
    # A person may have asked for the design documents after the last approval.
    gates = [step.name for step in state.route if step.kind == "gate"]
    ended = bool(gates) and gates[-1] in (APPROVED_AT, DESIGNED_AT)
    return ended and state.type != "plan" and len(cut(folder)) > 1


def kept(records: Records, app: str) -> Path:
    """Where the modules of a product's approved plan are kept, beside the plan."""
    return records.memory(app).with_suffix(".modules.yaml")


def needs(records: Records, app: str) -> dict[str, list[str]] | None:
    """What each module of the product's plan depends on. None for a plan from
    before, which named no such thing for the program."""
    try:
        listed = yaml.safe_load(kept(records, app).read_text("utf-8"))["modules"]
        return {
            str(one["id"]).upper(): [
                str(n).upper() for n in one.get("depends_on") or []
            ]
            for one in listed
        }
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        return None


def waves(depends_on: Mapping[str, Sequence[str]]) -> dict[str, int]:
    """In which wave each module can be built: one after the last that it needs.

    The modules of one wave don't need each other, so they can be built side by
    side. A module in a circle, or one that needs an unknown module, gets no wave.
    """
    found: dict[str, int] = {}
    left = dict(depends_on)
    while left:
        free = {
            name: 1 + max((found[n] for n in needed), default=0)
            for name, needed in left.items()
            if all(n in found for n in needed)
        }
        if not free:
            break
        found |= free
        for name in free:
            del left[name]
    return found


def held_by(records: Records, state: RunState, folder: Path, at_once: int = 1) -> str:
    """What this module's run has to wait for before it is built. Empty if nothing.

    With a plan that says what depends on what, a module waits until every module
    that it needs is finished, and while `at_once` others of the product are being
    built. With a plan from before, it waits for every module that started earlier.
    """
    mine = module_of(state, folder)
    if not mine:
        return ""
    app, number = mine
    others: list[tuple[RunState, str]] = []
    done: set[str] = set()
    for other in records.all():
        if other.run_id == state.run_id or other.status == "stopped":
            continue
        theirs = module_of(other, records.folder(other.run_id))
        if not theirs or theirs[0] != app or theirs[1] == number:
            continue
        if other.status == "done":
            done.add(theirs[1])
        else:
            others.append((other, theirs[1]))
    planned = needs(records, app)
    if planned is None or number not in planned:
        earlier = [o for o, _ in others if o.started_at < state.started_at]
        return f"run `{earlier[0].run_id}`" if earlier else ""
    for needed in planned[number]:
        if needed in done:
            continue
        run = next((o.run_id for o, theirs in others if theirs == needed), None)
        return f"{needed}, run `{run}`" if run else f"{needed}, which isn't started"
    building = [
        o
        for o, theirs in others
        if _is_built_now(o, state, all(n in done for n in planned.get(theirs, [])))
    ]
    if len(building) >= at_once:
        return f"run `{building[0].run_id}`"
    return ""


def _is_built_now(other: RunState, mine: RunState, free: bool) -> bool:
    """Whether another module of the product has its turn at being built.

    Nothing that it needs is missing (`free`), and it is past its design. One that
    still waits for its turn counts only if it started first: of two that can go,
    the older one does.
    """
    if not free:
        return False
    waiting = other.waiting if other.status == "waiting" else None
    if waiting is not None and waiting.kind == "earlier":
        return other.started_at < mine.started_at
    at = next((i for i, s in enumerate(other.route) if s.name == FIRST_HELD), None)
    if at is None:
        # Its tasks have taken the place of the steps before them.
        return any(step.task for step in other.route[: other.position + 1])
    return other.position >= at


def number_in(about: str) -> str:
    """The milestone that a run builds, from the file that tells its agents so."""
    found = BUILDS.match(about)
    return found[1] if found else ""


def module_of(state: RunState, folder: Path) -> tuple[str, str] | None:
    """The app and the module number of a module's run."""
    request = folder / "00-request.md"
    if not request.is_file() or state.type == "plan":
        return None
    text = request.read_text("utf-8", errors="replace")
    app = state.app
    if not app:
        wanted = creating.in_request(text)
        app = wanted.name if wanted else None
    if not app:
        return None
    title = text.split("\n", 1)[0].lstrip("# ").strip()
    found = re.match(rf"(?:{re.escape(app)}\s+)?(M\d+)\b", title, re.IGNORECASE)
    return (app, found[1].upper()) if found else None
