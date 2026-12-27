"""Fixed checks on acceptance tests: no check is left out, and today they fail."""

from __future__ import annotations

import re
from collections.abc import Collection, Iterator, Mapping, Sequence
from pathlib import Path

from factory.checks import CheckInput, CodeFacts, Finding
from factory.code import TestResult, TestRun, lines_with
from factory.documents import (
    PRD,
    checks_named,
    part,
    readable,
    requirements,
    table_rows,
)
from factory.pending import tests_from
from factory.several import CONTRACT, calls, examples, fields
from factory.stepfolder import matches

PLAN, HELD_OUT = "07-test-plan.md", "07-held-out.md"
PLAN_PARTS = ("What must be true", "Tests", "Not tested")
# A test that runs with several values has them behind its name in the report.
ROUND = re.compile(r"[({]|\[\d")
# One of this many tests is kept from the Builder.
ONE_IN = 5
LOG_SHOWN = 1500
# Documents and settings of an app, as a test names one to read it.
OUTSIDE = re.compile(
    r"""["'`/](README\.md|compose\.ya?ml|docker-compose\.ya?ml|\.env\.example|Dockerfile)"""
    r"""["'`]"""
)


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
    # Acceptance tests of earlier changes are in the app, and run again. Only the files
    # of this change have to be in the tables.
    new = tests_from(code.runs[0], code.changed)
    yield from _steady(code.runs, new)
    rows = {name: _rows(texts[name]) for name in (PLAN, HELD_OUT)}
    yield from _compare(rows[PLAN] + rows[HELD_OUT], code.runs[0], new)
    yield from _complete(texts, rows[PLAN] + rows[HELD_OUT])
    if given.run_apps:
        contract = _read(given.files / CONTRACT)
        written = "\n".join(
            line for patch in code.changed.values() for line in lines_with("+", patch)
        )
        yield from _sides(texts[PLAN], contract, code.runs[0], written)
    yield from _held_back(rows, texts[PLAN], code)
    yield from _out_of_reach(code)


def _out_of_reach(code: CodeFacts) -> Iterator[str]:
    """A new test that reads a file that the Builder may not change.

    No code can make it pass, so the Builder would be sent back for nothing.
    """
    may = (*code.parts.get("source", ()), *code.parts.get("unit_tests", ()))
    for name, patch in code.changed.items():
        for found in dict.fromkeys(OUTSIDE.findall("\n".join(lines_with("+", patch)))):
            if not matches(found, may):
                yield (
                    f"{name} reads {found}, and the Builder may not change that file. "
                    'Take the test out, and list its check under "Not tested".'
                )


def _steady(runs: Sequence[TestRun], new: Collection[str]) -> Iterator[str]:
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
        if test.outcome == "skipped" and test.name in new:
            yield f"{test.name} was skipped. Every test has to run."


def _compare(
    rows: Sequence[Sequence[str]], run: TestRun, new: Collection[str]
) -> Iterator[str]:
    """The tables and the real results must say the same."""
    listed = set()
    for check, name, today in rows:
        tests = [test for test in run.tests if _is(name, test)]
        if not tests:
            yield f"{name} is in a table, but no such test ran."
            continue
        listed |= {test.name for test in tests}
        said = today.split(":")[0].strip().lower()
        failed = [test for test in tests if test.outcome == "failed"]
        if said not in ("fails", "passes"):
            yield f'{name}: "Today" must start with "fails:" or "passes:".'
        elif said == "fails" and not failed:
            yield f'{name} should be "fails" today, but it passed.'
        elif said == "passes" and failed:
            why = failed[0].message
            yield f'{name} should be "passes" today, but it failed. It says: {why}'
        if checks_named(check) != checks_named(name):
            yield f"{name} belongs to {check}, so its name must start with that check."
    for test in run.tests:
        if test.name in new and test.name not in listed:
            yield f"{test.name} isn't in {PLAN} or {HELD_OUT}."
    if not run.failed:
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


def _sides(plan: str, contract: str, run: TestRun, written: str) -> Iterator[str]:
    """Each call of the contract is tested for this side, or isn't its business."""
    rows = table_rows(readable(part(plan, "Contract") or ""))
    said = {row[0].strip("`"): row[1].strip("`") for row in rows if len(row) == 2}
    tested = False
    shown = examples(contract)
    for call in calls(contract):
        name = said.get(call)
        if name is None:
            yield f'{PLAN}: "## Contract" needs a row for {call}.'
        elif name.lower() != "not this app":
            if any(_is(name, test) for test in run.tests):
                tested = True
            else:
                yield f"{PLAN} names {name} for {call}, but no such test ran."
            # The same field names on both sides are what makes two apps fit together.
            for field in sorted(fields(shown.get(call, []))):
                if field not in written:
                    yield (
                        f"No test mentions the field {field} of the example of {call} "
                        f"in {CONTRACT}. Use that example as it is written."
                    )
    if calls(contract) and not tested:
        yield f"No call of {CONTRACT} has a test of this app's side."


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
    hidden = [Path(name) for name in code.changed if "heldout" in Path(name).parts]
    shown = {Path(name).name for name in code.changed if Path(name) not in hidden}
    if rows[HELD_OUT] and not hidden:
        yield f"{HELD_OUT} lists tests, but there is no file in heldout/."
    for path in hidden:
        if path.name in shown:
            yield f"Two files are called {path.name}. Rename the one in heldout/."
        elif path.stem.split(".")[0] in plan:
            yield (
                f"{PLAN} mentions {path.name}. Take it out, because the Builder reads "
                "that file."
            )


def _rows(text: str) -> list[list[str]]:
    """The rows of the table of tests in one of the two files."""
    table = part(text, "Tests") or text
    return [row for row in table_rows(readable(table)) if len(row) == 3]


def _is(name: str, test: TestResult) -> bool:
    """Whether a name in a table means this test, or one round of it."""
    group, _, full = test.name.partition(": ")
    titles = set()
    for title in (full.strip(), ROUND.split(full)[0].strip()):
        # A report of screen tests puts the blocks around a test in front of its title,
        # with ">" between. A table may leave them out.
        blocks = title.split(" > ")
        titles |= {" > ".join(blocks[start:]) for start in range(len(blocks))}
    if name in titles:
        return True
    # A table may put the file in front of the title, with a space or a colon between.
    # The colon is how this check itself names a test that no table lists.
    file, _, rest = name.partition(" ")
    file = file.rstrip(":")
    if group in (Path(file).name, Path(file).stem) and rest.strip() in titles:
        return True
    own_group, _, own_title = name.rpartition(".")
    # A table may name a test file with its folders, or a Java class with its package.
    # A report gives only the file or the class.
    own_group, group = Path(own_group).name, group.replace("$", ".")
    return own_title in titles and (
        own_group == group or own_group.endswith(f".{group}")
    )


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""
