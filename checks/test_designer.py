"""Fixed checks on acceptance tests: no check is left out, and today they fail."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path

from factory.checks import CheckInput, CodeFacts, Finding
from factory.code import TestResult, TestRun
from factory.documents import (
    PRD,
    checks_named,
    part,
    readable,
    requirements,
    table_rows,
)

PLAN, HELD_OUT = "07-test-plan.md", "07-held-out.md"
PLAN_PARTS = ("What must be true", "Tests", "Not tested")
TODAY = {"fails": "failed", "passes": "passed"}
# One of this many tests is kept from the Builder.
ONE_IN = 5
LOG_SHOWN = 1500


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Test Designer hands over."""
    if given.answer["status"] != "done":
        return []
    return [Finding("fix", text) for text in _problems(given)]


def _problems(given: CheckInput) -> Iterator[str]:
    texts = {name: _read(given.files / name) for name in (PLAN, HELD_OUT, PRD)}
    for heading in PLAN_PARTS:
        if not part(texts[PLAN], heading):
            yield f'{PLAN} needs text under "## {heading}".'
    if not texts[HELD_OUT].strip():
        yield f'{HELD_OUT} is missing. Write "None" if you hold no test back.'
    code = given.code
    if code is None or not code.changed:
        yield "There are no tests yet."
        return
    if not code.runs or not code.runs[0].tests:
        log = code.runs[0].log if code.runs else ""
        yield f"No test ran on the second machine. It says: {log[-LOG_SHOWN:]}"
        return
    yield from _steady(code.runs)
    rows = {name: _rows(texts[name]) for name in (PLAN, HELD_OUT)}
    yield from _compare(rows[PLAN] + rows[HELD_OUT], code.runs[0])
    yield from _complete(texts, rows[PLAN] + rows[HELD_OUT])
    yield from _held_back(rows, texts[PLAN], code)


def _steady(runs: Sequence[TestRun]) -> Iterator[str]:
    """The same test must always say the same."""
    first = {test.name: test.outcome for test in runs[0].tests}
    for other in runs[1:]:
        for test in other.tests:
            if first.get(test.name) != test.outcome:
                yield (
                    f"{test.name} gives different results on the same code. Find out "
                    "what it depends on."
                )
    for test in runs[0].tests:
        if test.outcome == "skipped":
            yield f"{test.name} was skipped. Every test has to run."


def _compare(rows: Sequence[Sequence[str]], run: TestRun) -> Iterator[str]:
    """The tables and the real results must say the same."""
    listed = {row[1]: row for row in rows}
    found = set()
    for name, row in listed.items():
        test = next((test for test in run.tests if _is(name, test)), None)
        if test is None:
            yield f"{name} is in a table, but no such test ran."
            continue
        found.add(test.name)
        said = row[2].split(":")[0].strip().lower()
        if said not in TODAY:
            yield f'{name}: "Today" must start with "fails:" or "passes:".'
        elif TODAY[said] != test.outcome and test.outcome != "skipped":
            why = f" It says: {test.message}" if test.message else ""
            yield f'{name} should be "{said}" today, but it {test.outcome}.{why}'
        if checks_named(row[0]) != checks_named(test.name):
            yield f"{name} belongs to {row[0]}, so its name must start with that check."
    for test in run.tests:
        if test.name not in found:
            yield f"{test.name} isn't in {PLAN} or {HELD_OUT}."
    if run.tests and not run.failed:
        yield "All tests pass on today's code, so they don't show what is wrong."


def _complete(texts: Mapping[str, str], rows: Sequence[Sequence[str]]) -> Iterator[str]:
    """Every check of the requirements has a test, or a reason why it has none."""
    own = part(readable(texts[PLAN]), "What must be true") or ""
    known = requirements(texts[PRD]) or requirements(f"## Requirements\n{own}")
    if not known:
        yield f'{PLAN} needs requirements such as "### REQ-1: ..." with checks.'
    tested = {found for row in rows for found in checks_named(row[0])}
    left_out = checks_named(part(texts[PLAN], "Not tested") or "")
    checks = {
        (item.name.removeprefix("REQ-"), letter)
        for item in known
        for _, letter, _ in item.checks
    }
    for number, letter in sorted(checks - tested - left_out):
        yield (
            f'REQ-{number}.{letter} has no test. Add one, or a reason under "Not '
            'tested".'
        )
    for number, letter in sorted(tested - checks):
        yield f"REQ-{number}.{letter} has a test, but there is no such check."


def _held_back(
    rows: Mapping[str, Sequence[Sequence[str]]], plan: str, code: CodeFacts
) -> Iterator[str]:
    total = sum(len(table) for table in rows.values())
    fewest = total // ONE_IN
    if len(rows[HELD_OUT]) < fewest:
        yield (
            f"Hold back {fewest} of the {total} tests: put them into heldout/, and "
            f"list them only in {HELD_OUT}."
        )
    hidden = [name for name in code.changed if "heldout" in Path(name).parts]
    if rows[HELD_OUT] and not hidden:
        yield f"{HELD_OUT} lists tests, but there is no file in heldout/."
    for name in (*(row[1] for row in rows[HELD_OUT]), *hidden):
        if Path(name).stem.split(".")[0] in plan:
            yield f"{PLAN} mentions {name}. Take it out, because the Builder reads it."


def _rows(text: str) -> list[list[str]]:
    """The rows of the table of tests in one of the two files."""
    table = part(text, "Tests") or text
    return [row for row in table_rows(readable(table)) if len(row) == 3]


def _is(name: str, test: TestResult) -> bool:
    """Whether a name in a table means this test. Reports add things in brackets."""
    group, _, title = test.name.partition(": ")
    title = re.split(r"\(|\[\d", title)[0].strip()
    own_group, _, own_title = name.rpartition(".")
    if name.endswith(title) and title == name:
        return True
    return own_title == title and own_group in ("", group)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""
