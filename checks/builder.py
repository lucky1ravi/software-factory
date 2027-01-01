"""Fixed checks on a change to an app: its tests decide, and a person sees the rest."""

from __future__ import annotations

import re
from collections.abc import Iterator, Set
from pathlib import Path, PurePosixPath

import yaml

from factory import additions
from factory.checks import CheckInput, CodeFacts, Finding
from factory.documents import checks_named, part, table_rows
from factory.findings import HIDDEN_FAILS, security_notes, unsafe
from factory.notes import LEFT_ALONE, says_nothing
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
MOST_NAMED = 5
# How much of what the Builder noticed the approval shows. The log has the rest.
NOTICED_SHOWN = 400
# How much of the code may lose its tests: 2 of 100 parts.
COVERAGE_LOSS = 0.02
MOST_LINES = 400
# Files that draw a screen.
SCREENS = {".tsx", ".jsx", ".vue", ".svelte", ".html"}
# Where the Builder writes how a person goes through the screens. The factory runs it.
WALKS = "e2e/walks.mjs"
# What the Builder says about a screen that the prototype doesn't show like this.
DIFFERS = "Not as in the prototype"
# Where the Builder says how each promise of the design documents was kept.
PROMISED = "Added by the design documents"
# The look that all products share. An app's own look goes into a file of its own.
SHARED_LOOK = "kit/kit.css"
# The browser's own boxes. They look like no product, and they stop the whole page.
BROWSER_BOX = re.compile(
    r"(?<![\w.])((?:window|globalThis|self)\.)?(alert|confirm|prompt)\((\s*[\"'`])?"
)
UNCLICKED = (
    "No test clicked through the changed screens in a real browser. Try them "
    "yourself before you release."
)
# Folders whose files are database changes, such as db/migration or app/migrations.
CHANGE_FOLDERS = {"migration", "migrations"}
# What in a database change can alter or remove data that is already there.
RISKY = re.compile(
    r"\b(DROP\s+(?:TABLE|COLUMN|SCHEMA)|TRUNCATE|DELETE\s+FROM|UPDATE\s+[\w.\"]+\s+SET|"
    r"RENAME\s+(?:TO|COLUMN)|ALTER\s+COLUMN\s+[\w\"]+\s+(?:SET\s+DATA\s+)?TYPE)\b",
    re.IGNORECASE,
)
SQL_COMMENT = re.compile(r"--.*|/\*.*?\*/", re.DOTALL)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Builder hands over."""
    if given.answer["status"] != "done":
        return []
    code = given.code
    if code is None or not code.changed:
        return [Finding("fix", "Nothing in app/ has changed.")]
    return [
        *(Finding("fix", text) for text in _problems(given.files, code)),
        *(Finding("fix", text) for text in _promises(given.files, given.task)),
        *(Finding("note", text) for text in _notes(given, code)),
        *(Finding("left", text) for text in _left(given, code)),
    ]


def _left(given: CheckInput, code: CodeFacts) -> Iterator[str]:
    """What is still to do about this change after it is approved."""
    # A walk that ran but that this change didn't touch may not reach the new screen.
    walked = bool(given.walked) and WALKS in code.changed
    if not walked and _drawn(code):
        yield UNCLICKED
    yield from _noticed(given.files)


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
            yield f"{HIDDEN_FAILS}{about or 'this task'} fails."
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
    yield from unsafe(code)
    yield from _screens(folder, text, code)
    for name, patch in code.changed.items():
        if _database_change(name) and "\nnew file mode" not in patch:
            yield (
                f"{name} is a database change that exists already. It may have run on "
                "a server with real data, so put it back and add a new one."
            )


def _promises(folder: Path, task: str | None) -> Iterator[str]:
    """The log says where each promise of the design documents was built."""
    path = folder / LOG
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    told = {row[0] for row in table_rows(part(text, PROMISED) or "") if any(row[1:])}
    for name in additions.of_task(folder, task):
        if name not in told:
            yield (
                f'{LOG} needs a line for {name} under "## {PROMISED}": where it is '
                "built, and which test shows it."
            )


def _screens(folder: Path, log: str, code: CodeFacts) -> Iterator[str]:
    """The screens are made with the app's parts, and what differs is said."""
    drawn = _drawn(code)
    if drawn and any((folder / "prototype").glob("**/*.*")) and not part(log, DIFFERS):
        yield f'{LOG} needs text under "## {DIFFERS}". Write "Nothing" if all is.'
    for name in code.changed:
        if name.endswith(SHARED_LOOK):
            yield f"Put {name} back: products share it. Use the app's own styles."
    for name in _drawn(code, SCREENS | {".ts", ".js"}):
        if _opens_a_box(name, code.changed[name]):
            yield (
                f"{name} opens a box of the browser (alert, confirm or prompt). Use "
                "the app's own question or message."
            )


def _opens_a_box(name: str, patch: str) -> bool:
    """Whether the new lines call one of the browser's own boxes."""
    here = "\n".join(line[1:] for line in patch.split("\n") if line[:1] != "-")
    for of, box, words in BROWSER_BOX.findall("\n".join(_added(patch))):
        # An app can have a function of its own that is called so.
        own = rf"\b(?:const|let|var|function)\s+{box}\b|[{{,]\s*{box}\s*[,}}]"
        # And a file without screens may only say what such a function does.
        shows = words or PurePosixPath(name).suffix in SCREENS
        if of or (shows and not re.search(own, here)):
            return True
    return False


def _drawn(code: CodeFacts, kinds: Set[str] = SCREENS) -> list[str]:
    """The changed files that draw a screen, without the tests."""
    tests = (*code.parts.get("acceptance", ()), *code.parts.get("unit_tests", ()))
    return [
        name
        for name in code.changed
        if PurePosixPath(name).suffix in kinds and not matches(name, tests)
    ]


def _added(patch: str) -> list[str]:
    return [
        line[1:]
        for line in patch.split("\n")
        if line.startswith("+") and not line.startswith("+++")
    ]


def _database_change(name: str) -> bool:
    path = PurePosixPath(name)
    return (
        path.suffix in (".sql", ".py")
        and path.name != "__init__.py"
        and not CHANGE_FOLDERS.isdisjoint(path.parts[:-1])
    )


def _data_at_risk(code: CodeFacts) -> Iterator[str]:
    """What a person should check before data that is already there is altered."""
    for name, patch in code.changed.items():
        if not (_database_change(name) and name.endswith(".sql")):
            continue
        added = "\n".join(_added(patch))
        found = RISKY.findall(SQL_COMMENT.sub(" ", added))
        if found:
            words = ", ".join(dict.fromkeys(" ".join(one.split()) for one in found))
            yield (
                f"{name} can alter or remove data that is already there ({words}). "
                "Check this before you approve."
            )


def _notes(given: CheckInput, code: CodeFacts) -> Iterator[str]:
    """What a person should look at first before the merge."""
    yield from _data_at_risk(code)
    yield from _different(given.files, code)
    planned = _planned(given.files, given.task)
    old_tests = code.parts.get("unit_tests", ())
    if planned:
        expected = (*planned, *old_tests)
        yield from _unplanned(
            [name for name in code.changed if not matches(name, expected)]
        )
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
    yield from security_notes(code)


def _different(folder: Path, code: CodeFacts) -> Iterator[str]:
    """What the approver hasn't seen in the prototype."""
    path = folder / LOG
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    said = " ".join((part(text, DIFFERS) or "").split())
    if said and _drawn(code) and not says_nothing(said):
        yield f"{DIFFERS}: {_short(said)}"


def _unplanned(names: list[str]) -> Iterator[str]:
    """One line for all the files that the plan didn't name, so it can be read."""
    if len(names) == 1:
        yield f"{names[0]} has changed, but it isn't in the plan for this task."
    elif names:
        shown = ", ".join(names[:MOST_NAMED])
        more = len(names) - MOST_NAMED
        shown += f" and {more} more" if more > 0 else ""
        yield f"{len(names)} files have changed that the plan didn't name: {shown}."


def _noticed(folder: Path) -> Iterator[str]:
    """A fault that the Builder saw and left alone is for the person to weigh."""
    path = folder / LOG
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    seen = " ".join((part(text, "What I noticed") or "").split())
    if seen and not says_nothing(seen):
        yield f"{LEFT_ALONE}{_short(seen)}"


def _short(text: str) -> str:
    if len(text) <= NOTICED_SHOWN:
        return text
    return text[:NOTICED_SHOWN].rsplit(" ", 1)[0] + " …"


def _planned(folder: Path, task: str | None) -> list[str]:
    """The files that the Task Planner expected to change for this task."""
    path = folder / TASKS
    if task is None or not path.is_file():
        return []
    tasks = yaml.safe_load(path.read_text(encoding="utf-8"))["tasks"]
    return [name for one in tasks if one["id"] == task for name in one["files"]]
