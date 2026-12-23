"""Fixed checks on a change to an app: its tests decide, and a person sees the rest."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import yaml

from factory.checks import CheckInput, CodeFacts, Finding
from factory.documents import checks_named, part
from factory.stepfolder import matches

LOG, TASKS = "09-build-log.md", "08-tasks.yaml"
LOG_PARTS = (
    "Why",
    "Plan",
    "What changed",
    "How it was tested",
    "Risk",
    "What I noticed",
)
# More than this doesn't help anyone. The first ones often cause the others.
MOST_FAILURES = 10
LOG_SHOWN = 1500
MOST_NOTES = 5
# How much of the code may lose its tests: 2 of 100 parts.
COVERAGE_LOSS = 0.02
MOST_LINES = 400


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Builder hands over."""
    if given.answer["status"] != "done":
        return []
    code = given.code
    if code is None or not code.changed:
        return [Finding("fix", "Nothing in app/ has changed.")]
    return [
        *(Finding("fix", text) for text in _problems(given.files, code)),
        *(Finding("note", text) for text in _notes(given, code)),
    ]


def _problems(folder: Path, code: CodeFacts) -> Iterator[str]:
    path = folder / LOG
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    for name in LOG_PARTS:
        if not part(text, name):
            yield f'{LOG} needs text under "## {name}".'
    run = code.runs[-1]
    if not run.green and not run.failed:
        yield f"The tests didn't run to the end. It says: {run.log[-LOG_SHOWN:]}"
    for test in run.failed[:MOST_FAILURES]:
        if test.name in code.hidden:
            # The Builder may learn what is wrong, but not how it's tested.
            about = ", ".join(f"REQ-{n}.{c}" for n, c in checks_named(test.name))
            yield f"A hidden test for {about or 'this task'} fails."
        else:
            yield f"{test.name} fails: {test.message}"
    left = len(run.failed) - MOST_FAILURES
    if left > 0:
        yield f"{left} more tests fail."
    before = (code.before.coverage if code.before else None) or 0
    if run.coverage is not None and before - run.coverage > COVERAGE_LOSS:
        yield (
            f"The tests reach only {run.coverage:.1%} of the code now, and "
            f"{before:.1%} before. Add tests for your change."
        )
    yield from _unsafe(code)


def _unsafe(code: CodeFacts) -> Iterator[str]:
    """What the change made less safe. It has to be put right before anyone approves."""
    if code.scans is None:
        return
    serious = [found for found in code.scans.new if found.serious]
    for found in serious[:MOST_FAILURES]:
        yield (
            f"A security check fails. {found.said}. Change the code or the package. "
            "A comment that hides it has no effect."
        )
    left = len(serious) - MOST_FAILURES
    if left > 0:
        yield f"{left} more security checks fail."


def _security_notes(code: CodeFacts) -> Iterator[str]:
    if code.scans is None:
        return
    minor = [found for found in code.scans.new if not found.serious]
    for found in minor[:MOST_NOTES]:
        yield f"Security, please look: {found.said}"
    for package in code.scans.added_packages[:MOST_NOTES]:
        licence = package.licence or "licence unknown"
        named = f"{package.name} {package.version} ({licence})"
        yield f"This change adds a package: {named}."
    old = sum(found.serious for found in code.scans.old)
    if old:
        yield (
            f"The app had {old} serious security findings before this change. "
            "They are listed in 09-security-scan.md."
        )


def _notes(given: CheckInput, code: CodeFacts) -> Iterator[str]:
    """What a person should look at first before the merge."""
    planned = _planned(given.files, given.task)
    old_tests = code.parts.get("unit_tests", ())
    if planned:
        for name in code.changed:
            if not matches(name, (*planned, *old_tests)):
                yield f"{name} has changed, but it isn't in the plan for this task."
    for name in code.changed:
        removed = code.removed_lines(name)
        if matches(name, old_tests) and removed:
            yield (
                f"{name} is an old test, and {removed} of its lines are gone or "
                "different. Is it still as strict as before?"
            )
    lines = sum(
        code.added_lines(name) + code.removed_lines(name) for name in code.changed
    )
    if lines > MOST_LINES:
        yield f"This is a big change, with {lines} lines."
    yield from _security_notes(code)


def _planned(folder: Path, task: str | None) -> list[str]:
    """The files that the Task Planner expected to change for this task."""
    path = folder / TASKS
    if task is None or not path.is_file():
        return []
    tasks = yaml.safe_load(path.read_text(encoding="utf-8"))["tasks"]
    return [name for one in tasks if one["id"] == task for name in one["files"]]
