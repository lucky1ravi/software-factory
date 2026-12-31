"""Fixed checks on a list of tasks: nothing is left out, and the order works."""

from __future__ import annotations

import json
from collections.abc import Collection, Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import yaml

from factory import additions, asking
from factory.checks import CheckInput, CodeFacts, Finding
from factory.config import form_problems
from factory.documents import (
    PRD,
    checks_named,
    part,
    readable,
    requirements,
    table_rows,
)
from factory.errors import ConfigError
from factory.routes import task_order
from factory.stepfolder import matches

FILE, PLAN = "08-tasks.yaml", "07-test-plan.md"
FORM = Path(__file__).parents[1] / "schemas" / "08-tasks.schema.json"
Task = Mapping[str, Any]
BEFORE_THE_FIRST_TASK = "Do this before the first task"


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Task Planner hands over."""
    if given.answer["status"] != "done":
        return []
    try:
        plan = yaml.safe_load((given.files / FILE).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        return [Finding("fix", f"{FILE} can't be read: {error}")]
    form = json.loads(FORM.read_text(encoding="utf-8"))
    problems = list(form_problems(form, plan)) or list(_order(plan["tasks"]))
    if not problems and _starts_wrong(plan["tasks"]):
        problems = ["Write every path as it is in the app, without `app/` in front."]
    if not problems:
        promised = additions.promised(given.files)
        problems = list(
            additions.without_a_place(plan, promised, several=bool(given.run_apps))
        )
    if not problems and given.code:
        tasks, prd = plan["tasks"], (given.files / PRD).read_text(encoding="utf-8")
        problems = [
            *_checks(tasks, prd, _own(given)),
            *_tests(tasks, given.code, prd),
            *_files(tasks, given.code),
        ]
    if problems:
        return [Finding("fix", text) for text in problems]
    later = [
        Finding("note", f"Before a release: {text}")
        for text in plan.get("before_release", [])
    ]
    if others := plan.get("other_apps"):
        named = ", ".join(others)
        later.append(Finding("note", f"Left to the other apps of this run: {named}."))
    # Only its own questions about them count. The planner's other questions don't.
    if any(BEFORE_THE_FIRST_TASK in text for text in given.asked):
        return [
            *(Finding("note", f"Before the first task: {t}") for t in plan["first"]),
            *later,
        ]
    # Stop here, so that no money goes into a task that can't work yet.
    return [*(Finding("ask", _is_it_done(text)) for text in plan["first"]), *later]


def _is_it_done(text: str) -> str:
    """A question about one thing that only a person can do.

    It has no suggested answer: only the person knows whether it is done.
    """
    return asking.line(
        {
            "question": f"{BEFORE_THE_FIRST_TASK}, then say so: {text}",
            "choices": ["It is done", "Not done yet: go on without it"],
        }
    )


def _starts_wrong(tasks: Sequence[Task]) -> bool:
    """Whether paths start in the agent's folder. One message for all of them helps."""
    names = [name for task in tasks for name in (*task["files"], *task["tests"])]
    return any(name.startswith("app/") for name in names)


def _order(tasks: Sequence[Task]) -> Iterator[str]:
    """The tasks stand in the order in which they are done."""
    names = [task["id"] for task in tasks]
    if len(set(names)) < len(names):
        yield "Two tasks have the same ID."
        return
    try:
        order = task_order(tasks)
    except ConfigError as error:
        yield f"{error}."
        return
    if order != names:
        yield f"Sort the tasks by what they depend on: {', '.join(order)}."


def _own(given: CheckInput) -> set[str] | None:
    """With several apps, the checks that the app in hand has tests for."""
    if not given.run_apps:
        return None
    plan = (given.files / PLAN).read_text(encoding="utf-8")
    rows = table_rows(readable(part(plan, "Tests") or ""))
    return {
        f"REQ-{number}.{letter}"
        for row in rows
        for number, letter in checks_named(row[0])
    }


def _known(prd: str) -> set[str]:
    """The checks of this run's requirements."""
    items = requirements(prd)
    return {f"{item.name}.{letter}" for item in items for _, letter, _ in item.checks}


def _checks(tasks: Sequence[Task], prd: str, own: set[str] | None) -> Iterator[str]:
    """Each check of the requirements belongs to one task.

    With several apps, only the app's own checks have to. Others meet the rest.
    """
    known = _known(prd)
    named = [task["checks"] for task in tasks]
    if own is not None:
        # The rest may stand in a task, such as one that the plan lists as not tested.
        known = {name for name in known if name in own} | {
            name for names in named for name in names if name in known
        }
    yield from _once(known, named, "a check in 02-prd.md")


def _tests(tasks: Sequence[Task], code: CodeFacts, prd: str) -> Iterator[str]:
    """Each new test file belongs to one task, and the checks in it to the same one."""
    named = [task["tests"] for task in tasks]
    yield from _once(code.new_tests, named, "a new test file")
    known = _known(prd)
    for task in tasks:
        for name in task["tests"]:
            tested = checks_named(code.test_additions.get(name, ""))
            for number, letter in sorted(tested):
                check = f"REQ-{number}.{letter}"
                if check in known and check not in task["checks"]:
                    holds = f"{task['id']} has {name}, which tests {check}"
                    yield f"{holds}, but not this check."


def _files(tasks: Sequence[Task], code: CodeFacts) -> Iterator[str]:
    """The Builder may change every planned file, and no task gets in another's way."""
    allowed = (*code.parts["source"], *code.parts["unit_tests"])
    before: dict[str, set[str]] = {}
    for position, task in enumerate(tasks):
        reached = set(task["depends_on"])
        reached |= {name for near in task["depends_on"] for name in before[near]}
        before[task["id"]] = reached
        for name in task["files"]:
            if matches(name, code.parts.get("acceptance", ())):
                # Telling the Builder to change one stops the run when it does so.
                yield (
                    f"{task['id']}: the Builder can't change {name}. It holds tests "
                    "that decide whether the work is right, and they were written "
                    "before the tasks. Take it out of the files and of done_when, and "
                    "don't ask a person to change it."
                )
            elif not matches(name, allowed):
                yield (
                    f"{task['id']}: the Builder can't change {name}, only "
                    f"{', '.join(allowed)}. If somebody has to, a person does it. Then "
                    'it belongs under "first".'
                )
        for other in tasks[:position]:
            shared = sorted(set(task["files"]) & set(other["files"]))
            if shared and other["id"] not in reached:
                yield (
                    f"{task['id']} and {other['id']} both change {shared[0]}, so "
                    f"{task['id']} must depend on {other['id']}."
                )


def _once(
    known: Collection[str], named: Sequence[Sequence[str]], what: str
) -> Iterator[str]:
    """Every known name is there once, and no other."""
    found = [name for names in named for name in names]
    for name in sorted(set(known) - set(found)):
        yield f"{name} belongs to no task."
    for name in sorted({name for name in found if found.count(name) > 1}):
        yield f"{name} is in more than one task."
    for name in sorted(set(found) - set(known)):
        yield f"{name} isn't {what}."
