"""Turn the routes in workflow.yaml into the exact steps for one run."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any, Literal

from factory.errors import ConfigError

StepKind = Literal["agent", "gate", "each_task"]
AfterRounds = Literal["ask", "next_gate"]


@dataclass(frozen=True)
class RouteStep:
    """One step: an agent, a gate, or a group that repeats for every task."""

    kind: StepKind
    name: str
    reviews: str | None = None
    rounds: int = 0
    after_rounds: AfterRounds = "ask"
    when: str | None = None
    task: str | None = None
    steps: tuple[RouteStep, ...] = ()
    # In a run that changes several apps: whose turn this step is. None for shared work.
    app: str | None = None


def parse_step(raw: str | Mapping[str, Any]) -> RouteStep:
    """Read one step as written in workflow.yaml."""
    if isinstance(raw, str):
        return RouteStep("gate" if raw.startswith("gate-") else "agent", raw)
    if "each_task" in raw:
        steps = tuple(parse_step(item) for item in raw["each_task"])
        return RouteStep("each_task", "each_task", steps=steps)
    if "gate" in raw:
        return RouteStep("gate", raw["gate"], when=raw.get("when"))
    return RouteStep(
        "agent",
        raw["agent"],
        reviews=raw.get("reviews"),
        rounds=raw.get("rounds", 0),
        after_rounds=raw.get("after_rounds", "ask"),
        when=raw.get("when"),
    )


def names_in(steps: Iterable[RouteStep], kind: StepKind) -> set[str]:
    """Every agent or gate that these steps mention, inside groups too."""
    found: set[str] = set()
    for step in steps:
        if step.kind == kind:
            found.add(step.name)
        found |= names_in(step.steps, kind)
    return found


def conditions(form: Mapping[str, Any], always_review: bool = False) -> set[str]:
    """Work out which `when` conditions hold for a filled-in intake form."""
    changes, touches = set(form["changes"]), set(form["touches"])
    holds = set()
    if "screens" in changes:
        holds.add("screens")
    if changes & {"design", "data_model"}:
        holds |= {"design", "risk"}
    if touches or always_review:
        holds.add("risk")
    return holds


def for_form(steps: Iterable[RouteStep], holds: set[str]) -> list[RouteStep]:
    """Keep the steps whose condition holds for this run."""
    return [
        replace(step, steps=tuple(for_form(step.steps, holds)))
        for step in steps
        if step.when is None or step.when in holds
    ]


def for_tasks(group: RouteStep, task_ids: Sequence[str]) -> list[RouteStep]:
    """Repeat a group's steps for every task, in the given order."""
    return [
        replace(step, task=task, app=group.app)
        for task in task_ids
        for step in group.steps
    ]


def folder_of(app: str) -> str:
    """Where a run with several apps keeps one app's files, inside its folder."""
    slug = re.sub(r"[^a-z0-9]+", "-", app.lower()).strip("-")
    return f"apps/{slug}"


def task_order(tasks: Sequence[Mapping[str, Any]]) -> list[str]:
    """Sort tasks so that each one comes after the tasks it depends on."""
    if not tasks:
        raise ConfigError("There are no tasks")
    waiting = {task["id"]: set(task.get("depends_on") or []) for task in tasks}
    unknown = set().union(*waiting.values()) - waiting.keys()
    if unknown:
        raise ConfigError(f"Tasks depend on unknown tasks: {sorted(unknown)}")
    order: list[str] = []
    while waiting:
        free = [task for task, needs in waiting.items() if needs <= set(order)]
        if not free:
            raise ConfigError(f"These tasks wait for each other: {sorted(waiting)}")
        order += free
        for task in free:
            del waiting[task]
    return order
