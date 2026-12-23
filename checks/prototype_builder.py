"""Fixed checks on a prototype, with what the browser found in it."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from factory.checks import CheckInput, Finding
from factory.documents import PRD, part, readable, requirements
from factory.pages import FOLDER, PAGE, PICTURES, REPORT, PageReport, read_report

NOTES = "04-prototype-notes.md"
NOTE_PARTS = ("What I chose", "Not in the prototype", "Changes")
LARGEST_KB = 600
# More than this doesn't help anyone. The first ones often cause the others.
MOST_PROBLEMS = 20
NEEDS_SCREEN = re.compile(r"^- Screen: yes\b", re.MULTILINE)
ID = re.compile(r"(REQ-\d+)(?:\.[a-z])?")


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Prototype Builder hands over."""
    match given.answer["status"]:
        case "needs_answer":
            problem = (
                "A prototype asks no questions. Choose the simplest way, and write it "
                'under "What I chose".'
            )
            return [Finding("fix", problem)]
        case "done":
            return [Finding("fix", text) for text in _problems(given.files)]
    return []


def _problems(folder: Path) -> Iterator[str]:
    yield from _notes(folder)
    page = folder / PAGE
    if not page.is_file():
        yield f"{PAGE} is missing."
        return
    size = page.stat().st_size // 1000
    if size > LARGEST_KB:
        yield f"{PAGE} has {size} KB. Keep it under {LARGEST_KB} KB."
    for path in sorted((folder / FOLDER).rglob("*")):
        name = path.relative_to(folder).as_posix()
        ours = name in (PAGE, REPORT) or name.startswith(PICTURES)
        if path.is_file() and not ours:
            yield f"{name} must go into {PAGE}. Everything has to be in one file."
    report = read_report(folder)
    if report is None:
        yield f"No browser has opened {PAGE}."
        return
    yield from report.problems[:MOST_PROBLEMS]
    left = len(report.problems) - MOST_PROBLEMS
    if left > 0:
        yield f"There are {left} more problems of this kind."
    if report.screens:
        prd = readable((folder / PRD).read_text(encoding="utf-8"))
        yield from _against(prd, report)


def _notes(folder: Path) -> Iterator[str]:
    path = folder / NOTES
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    for name in NOTE_PARTS:
        if not part(text, name):
            yield f'{NOTES} needs text under "## {name}".'


def _against(prd: str, report: PageReport) -> Iterator[str]:
    """Compare the screens with the requirements: nothing missing, nothing invented."""
    known = requirements(prd)
    names = {item.name for item in known}
    shown = {found[1] for tag in report.tags if (found := ID.fullmatch(tag))}
    for item in known:
        if NEEDS_SCREEN.search(item.body) and item.name not in shown:
            yield (
                f"{item.name}, {item.title}, needs a screen, but nothing has "
                f'data-req="{item.name}".'
            )
    for tag in report.tags:
        found = ID.fullmatch(tag)
        if found is None or found[1] not in names:
            yield f'data-req="{tag}" names no requirement.'
    users = (part(prd, "Users") or "").lower()
    for screen in report.screens:
        if not screen.tags:
            yield (
                f'"{screen.title}" shows no requirement. Take it out, or tag what it '
                "shows with data-req."
            )
        if screen.role.lower() not in users:
            yield f'"{screen.role}" isn\'t one of the users in {PRD}.'
    if not report.paths:
        yield 'The list "paths" needs at least one main path.'
