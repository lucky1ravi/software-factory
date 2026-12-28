"""Tasks that don't wait for each other are built at the same time.

While the Builder works on one task, others whose earlier tasks are all merged are
built on their own machines. Such a change is only kept. When its turn comes, it goes
into the step ready-made: the tests run on the code as it is by then, and the reviews
and the gate are the same as always. If it no longer fits, or fails there, the Builder
works on it as it does on any task.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from hashlib import sha256
from pathlib import Path
from typing import Any

from factory.flow import TASKS_FILE
from factory.pending import Pending
from factory.state import Attempt, RunState

# Where finished builds wait for their turn, inside the run's folder.
FOLDER = "ahead"


def place(work: Path, task: str) -> Path:
    """Where one task's finished build waits."""
    return work / FOLDER / task


def free_positions(state: RunState, tasks: Sequence[Mapping[str, Any]]) -> list[int]:
    """The later Builder steps of tasks that wait for no unfinished task.

    A task is finished when the run is past all of its steps, so its change is merged.
    """
    app = state.step.app
    left = [
        (position, step)
        for position, step in enumerate(state.route)
        if position >= state.position and step.app == app and step.task
    ]
    unfinished = {step.task for _, step in left}
    needs = {task["id"]: set(task.get("depends_on") or []) for task in tasks}
    return [
        position
        for position, step in left
        if position > state.position
        and step.name == state.step.name
        and step.task in needs
        and not needs[step.task] & unfinished
    ]


def latest(state: RunState, position: int) -> Attempt | None:
    """The build ahead for this step, if there was one."""
    found = [attempt for attempt in state.ahead if attempt.position == position]
    return found[-1] if found else None


def still_ahead(state: RunState, attempt: Attempt) -> bool:
    """Whether the run goes on, and hasn't reached or changed the step of this build."""
    return (
        state.status not in ("stopped", "done")
        and state.position <= attempt.position < len(state.route)
        and state.route[attempt.position].task == attempt.task
    )


def basis(work: Path, pending: Pending) -> dict[str, str]:
    """What a build started from: the task list, and the tests of its task.

    A build is thrown away when either has changed since.
    """
    tests = json.dumps(pending.test_additions, sort_keys=True)
    return {
        TASKS_FILE: sha256((work / TASKS_FILE).read_bytes()).hexdigest(),
        "tests": sha256(tests.encode()).hexdigest(),
    }
