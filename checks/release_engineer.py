"""Fixed checks on a release: the plan is complete, and nothing precious gets lost."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from factory import additions
from factory.checks import CheckInput, CodeFacts, Finding
from factory.code import lines_with
from factory.documents import part, readable, table_rows
from factory.infrastructure import PRECIOUS

PLAN = "11-release-plan.md"
PARTS = (
    "In short",
    "What people notice",
    "Before",
    "Steps",
    "Database",
    "Servers",
    "Watch",
    "Undo",
    "Afterwards",
)
STEP = re.compile(r"^\d+\. ", re.MULTILINE)
RESOURCE = re.compile(r'^\s*resource\s+"(\w+)"\s+"(\w+)"')
ALL_RIGHTS = re.compile(r'"?actions?"?\s*[=:]\s*\[?\s*"\*"', re.IGNORECASE)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Release Engineer hands over."""
    if given.answer["status"] != "done":
        return []
    return [
        *(Finding("fix", text) for text in _plan(given.files, given.code)),
        *(_servers(given.code) if given.code else ()),
    ]


def _plan(folder: Path, code: CodeFacts | None) -> Iterator[str]:
    path = folder / PLAN
    text = readable(path.read_text(encoding="utf-8")) if path.is_file() else ""
    for heading in PARTS:
        if not part(text, heading):
            yield f'{PLAN} needs text under "## {heading}".'
    for heading in ("Steps", "Undo"):
        if part(text, heading) and not STEP.search(part(text, heading) or ""):
            yield f'{PLAN}: number the steps under "## {heading}".'
    if part(text, "Watch") and not list(table_rows(part(text, "Watch") or "")):
        yield f'{PLAN} needs a table with at least one row under "## Watch".'
    for name in additions.of_the_release(folder):
        if not re.search(rf"\b{name}\b", text):
            yield (
                f"{PLAN} doesn't name {name} of {additions.FILE}. Say in which step it "
                "is set up, or who does it, and how they see that it works."
            )
    says_none = (part(text, "Servers") or "").lower().startswith("no change")
    if says_none and code and code.changed:
        yield f'You changed servers, but "## Servers" in {PLAN} says "No change".'


def _servers(code: CodeFacts) -> Iterator[Finding]:
    """The real plan counts. Without one, the changed files have to do."""
    if code.servers:
        for text in code.servers.dangers:
            yield Finding(
                "ask", f"{text} Is that right? (suggested: No, find another way)"
            )
        if code.servers.changes:
            listed = ", ".join(code.servers.changes)
            yield Finding("note", f"This is what happens to the servers: {listed}.")
        return
    for name, change in code.changed.items():
        added = "\n".join(lines_with("+", change))
        if ALL_RIGHTS.search(added):
            yield Finding(
                "fix", f"{name} gives a right to do everything. Name each one."
            )
        kept = {
            found.groups()
            for line in added.splitlines()
            if (found := RESOURCE.match(line))
        }
        for line in lines_with("-", change):
            found = RESOURCE.match(line)
            if found and found[1].startswith(PRECIOUS) and found.groups() not in kept:
                yield Finding(
                    "ask",
                    f"{name} no longer has {found[1]}.{found[2]}, so it would be "
                    "deleted with all that is in it. Is that right? (suggested: No, "
                    "keep it)",
                )
    if code.changed:
        names = ", ".join(code.changed)
        yield Finding(
            "note",
            f"These files change servers: {names}. No program could look at what "
            "happens there, because this app has no command for that yet.",
        )
