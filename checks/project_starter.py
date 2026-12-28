"""Fixed checks on an app's first project: it installs, its tests run, and it's safe."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from factory.checks import CheckInput, CodeFacts, Finding
from factory.code import TestRun
from factory.documents import part
from factory.findings import security_notes, unsafe

DOCUMENT = "07-first-project.md"
DOCUMENT_PARTS = (
    "What it is",
    "How it is laid out",
    "Packages",
    "What to look at before you merge",
)
# The three commands of every such app. The factory's settings name them.
SCRIPTS = ("scripts/set-up.sh", "scripts/test.sh", "scripts/acceptance.sh")
MOST_FAILED = 10
LOG_SHOWN = 1500


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Project Starter hands over."""
    if given.answer["status"] != "done":
        return []
    code = given.code
    if code is None or not code.changed:
        return [Finding("fix", "There is no project in app/ yet.")]
    return [
        *(Finding("fix", text) for text in _problems(given.files, code)),
        *(Finding("note", text) for text in security_notes(code)),
    ]


def _problems(folder: Path, code: CodeFacts) -> Iterator[str]:
    path = folder / DOCUMENT
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    for name in DOCUMENT_PARTS:
        if not part(text, name):
            yield f'{DOCUMENT} needs text under "## {name}".'
    for name in code.changed:
        if name.startswith("infra/"):
            yield f"app/{name} is the factory's. Put it back as it was."
    for script in SCRIPTS:
        if script not in code.changed:
            yield f"app/{script} is still the empty one. Write it for this project."
    if not code.runs:
        yield "Nothing ran on the second machine."
        return
    # The first run is of all tests, and the second of the acceptance command alone.
    for script, run in zip(SCRIPTS[1:], code.runs, strict=False):
        yield from _ran(script, run)
    yield from unsafe(code)


def _ran(script: str, run: TestRun) -> Iterator[str]:
    """Each command has to run at least one test, and all of them pass."""
    said = run.log[-LOG_SHOWN:]
    if run.failed:
        for test in run.failed[:MOST_FAILED]:
            yield f"{test.name} fails: {test.message}"
    elif not run.green:
        yield (
            f"`bash {script}` has to run at least one test, pass, and write its "
            f"report as JUnit XML under reports/. It says: {said}"
        )
