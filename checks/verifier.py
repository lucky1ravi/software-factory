"""Fixed checks on a verdict: nothing is left out, and every proof is really there."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import yaml

from factory import additions
from factory.checks import CheckInput, Finding
from factory.documents import PRD, part, readable, requirements, table_rows

PLAN, TASKS, RESULTS = "07-test-plan.md", "08-tasks.yaml", "09-test-results.md"
TOTAL = re.compile(r"^- All tests: (\d+) of (\d+) passed$", re.MULTILINE)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in the form that the Verifier fills in."""
    answer = given.answer
    if given.reviews == "release-engineer":
        return [Finding("fix", text) for text in _of_a_release(answer)]
    return [
        *(Finding("fix", text) for text in _verdict(answer, given.files)),
        *(Finding("fix", text) for text in _complete(given)),
        *(Finding("fix", text) for text in _proofs(given)),
        *(
            Finding(
                "note", f"Please look at {entry['check']} yourself: {entry['words']}"
            )
            for entry in answer["checks"]
            if entry["holds"] == "a person must look"
        ),
    ]


def _of_a_release(answer: Mapping[str, Any]) -> Iterator[str]:
    """A release has no checks of its own, so the issues alone decide."""
    if answer["checks"]:
        yield "A review of a release has no checks. Leave that list empty."
    right = "fix" if answer["issues"] else "pass"
    if answer["verdict"] != right:
        yield f'With {len(answer["issues"])} issues, the verdict is "{right}".'


def _verdict(answer: Mapping[str, Any], folder: Path) -> Iterator[str]:
    """The verdict must follow from the rest."""
    broken = [entry["check"] for entry in answer["checks"] if entry["holds"] == "no"]
    if answer["verdict"] == "pass":
        if broken or answer["issues"]:
            yield 'With an issue, or a check that doesn\'t hold, the verdict is "fix".'
        tests = TOTAL.search(_read(folder / RESULTS))
        if tests is None or tests[1] != tests[2]:
            yield 'Not all tests passed, so the verdict can\'t be "pass".'
    elif not answer["issues"]:
        yield 'A "fix" verdict needs an issue that says what to change.'


def _complete(given: CheckInput) -> Iterator[str]:
    """Each check of this task has one entry, and there are no others."""
    wanted = _wanted(given.files, given.task)
    named = [entry["check"] for entry in given.answer["checks"]]
    for name in sorted(wanted - set(named)):
        yield f"{name} has no entry."
    for name in sorted({name for name in named if named.count(name) > 1}):
        yield f"{name} has more than one entry."
    for name in sorted(set(named) - wanted):
        yield f"{name} isn't a check of this task."


def _wanted(folder: Path, task: str | None) -> set[str]:
    if task is not None:
        tasks = yaml.safe_load(_read(folder / TASKS))["tasks"]
        checks = {name for one in tasks if one["id"] == task for name in one["checks"]}
        return checks | set(additions.of_task(folder, task))
    own = part(readable(_read(folder / PLAN)), "What must be true") or ""
    known = requirements(_read(folder / PRD)) or requirements(f"## Requirements\n{own}")
    return {f"{item.name}.{letter}" for item in known for _, letter, _ in item.checks}


def _proofs(given: CheckInput) -> Iterator[str]:
    """A named test must have passed, and a quoted line must stand in the code."""
    rows = table_rows(part(_read(given.files / RESULTS), "Acceptance tests") or "")
    results = {name: outcome for name, outcome in rows}
    for entry in given.answer["checks"]:
        name, where, holds = entry["check"], entry["where"], entry["holds"]
        if entry["proof"] == "none":
            if holds == "yes":
                yield f"{name} holds, but there is no proof for it."
            elif holds == "a person must look" and not entry["words"].strip():
                yield f"{name}: say what a person should look at."
        elif entry["proof"] == "test":
            if where not in results:
                yield f"{name}: {where} isn't in the acceptance tests of {RESULTS}."
            elif holds == "yes" and results[where] != "passed":
                yield f"{name}: {where} {results[where]}, so it proves nothing."
        elif given.code is None or not given.code.has(where, entry["words"]):
            yield f"{name}: these words aren't in {where or 'any file'}."


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""
