"""What the design documents promise beyond the design, and who makes it true.

The Design Writer lists it in 05-additions.md, each with a number such as B4. The Task
Planner gives every number a place: a task, the release, or a person. From there each
one is proved like a requirement.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import yaml

from factory.documents import table_rows

FILE, TASKS = "05-additions.md", "08-tasks.yaml"
NUMBER = re.compile(r"\bB\d+\b")
# Who gives every number its place.
PLANNER = "task-planner"
# Where a person reads what they have to do.
BY_A_PERSON = ("first", "before_release")


def promised(folder: Path) -> dict[str, str]:
    """Each number with what has to be built. Empty when the run has no documents."""
    path = folder / FILE
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    rows = (row for row in table_rows(text) if len(row) > 1)
    return {row[0]: row[1] for row in rows if NUMBER.fullmatch(row[0])}


def nobody_builds(
    folder: Path, still_to_come: Sequence[str], run_folder: Path
) -> list[str]:
    """What stays open when the documents are written after the work was split up.

    `run_folder` has the plans of this run. What one of them gives a place is built.
    """
    if PLANNER in still_to_come:
        return []
    has_a_place = _placed(run_folder)
    return [
        f"Not built, the design documents ask for it. {name}: {what}"
        for name, what in promised(folder).items()
        if name not in has_a_place
    ]


def _placed(run_folder: Path) -> set[str]:
    """Every number with a place, in the plan of each app that the run changes."""
    found: set[str] = set()
    for folder in (run_folder, *sorted(run_folder.glob("apps/*"))):
        plan = _plan(folder)
        for task in plan.get("tasks") or []:
            found.update(task.get("additions", []))
        found.update(plan.get("for_release", []))
        found.update(_named(plan, BY_A_PERSON))
    return found


def of_task(folder: Path, task: str | None) -> list[str]:
    """The numbers that one task builds."""
    tasks = _plan(folder).get("tasks") or []
    return [
        name
        for one in tasks
        if one.get("id") == task
        for name in one.get("additions", [])
    ]


def of_the_release(folder: Path) -> list[str]:
    """The numbers that are set up with the release, by the plan or by a person."""
    plan = _plan(folder)
    return [*plan.get("for_release", []), *_named(plan, ("before_release",))]


def without_a_place(
    plan: Mapping[str, Any], numbers: Mapping[str, str], several: bool
) -> Iterator[str]:
    """Every number is in one place, and no other number is anywhere."""
    others = plan.get("other_apps", [])
    if others and not several:
        yield "This run is about one app, so leave out `other_apps`."
    places = [
        *(name for task in plan["tasks"] for name in task.get("additions", [])),
        *plan.get("for_release", []),
        *_named(plan, BY_A_PERSON),
        *others,
    ]
    for name, what in numbers.items():
        if name not in places:
            yield (
                f"{name} of {FILE} has no place: {what} Put it under `additions` of a "
                "task, under `for_release`, or as a sentence that begins with its "
                "number under `first` or `before_release`."
            )
        elif places.count(name) > 1:
            yield f"{name} of {FILE} is in more than one place."
    for name in dict.fromkeys(places):
        if name not in numbers:
            yield f"{name} isn't in {FILE}."


def _named(plan: Mapping[str, Any], fields: Sequence[str]) -> list[str]:
    """The numbers in the sentences for a person."""
    lists = [" ".join(plan.get(field, [])) for field in fields]
    return [name for text in lists for name in dict.fromkeys(NUMBER.findall(text))]


def _plan(folder: Path) -> Mapping[str, Any]:
    path = folder / TASKS
    if not path.is_file():
        return {}
    plan = yaml.safe_load(path.read_text(encoding="utf-8"))
    return plan if isinstance(plan, dict) else {}
