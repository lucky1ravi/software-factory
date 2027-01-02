"""Fixed checks on a prototype, with what the browser found in it."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from factory import product
from factory.checks import CheckInput, Finding
from factory.documents import PRD, part, readable, requirements
from factory.pages import (
    FOLDER,
    PAGE,
    PARTS,
    PICTURES,
    REPORT,
    PageReport,
    read_report,
)

NOTES = "04-prototype-notes.md"
NOTE_PARTS = ("What I chose", "Not in the prototype", "Changes")
LARGEST_KB = 1500
# A page that no requirement asks for by itself, but that every product has.
STANDARD = "standard"
# Whoever runs the business gets a first page that says how it is going.
IN_CHARGE = re.compile(r"admin|owner|manager|operator|platform|director|head of", re.I)
FEWEST_FIGURES = 3
SIGNS_IN = re.compile(r"\b(?:sign|log)(?:s|ged|ned|ging|ning)?[ -]?in\b", re.I)
# Only an app that exists already has one of these.
EXISTING = ("brand.md", "code-map.md")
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
            found = [Finding("fix", text) for text in _problems(given.files)]
            report = read_report(given.files)
            left = report.untried if report else ()
            return found + [Finding("note", _untried(left))] if left else found
    return []


def _untried(left: tuple[str, ...]) -> str:
    more = f" and {len(left) - 5} more" if len(left) > 5 else ""
    named = "; ".join(left[:5])
    return f"There was no time to try everything in the prototype: {named}{more}."


def _problems(folder: Path) -> Iterator[str]:
    yield from _notes(folder)
    parts = [path for path in (folder / PARTS).glob("*") if path.is_file()]
    if not any(path.suffix == ".js" for path in parts):
        yield f"{PARTS}/ is missing. Write the prototype there, as kit/guide.md says."
        return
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
        ours = ours or (path in parts and path.suffix in (".js", ".css"))
        if path.is_file() and not ours:
            yield f"{name} isn't used. Only .js and .css files in {PARTS}/ are."
    report = read_report(folder)
    if report is None:
        yield f"No browser has opened {PAGE}."
        return
    yield from report.problems[:MOST_PROBLEMS]
    left = len(report.problems) - MOST_PROBLEMS
    if left > 0:
        yield f"There are {left} more problems of this kind."
    if report.screens:
        # There is one prototype for the whole product, also in the run of a milestone.
        prd = readable(product.whole(folder))
        yield from _against(prd, report)
        if not any((folder / name).is_file() for name in EXISTING):
            yield from _standard(prd, report)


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
                f'req: "{item.name}".'
            )
    for tag in report.tags:
        found = ID.fullmatch(tag)
        if tag == STANDARD:
            continue
        if found is None or found[1] not in names:
            yield f'data-req="{tag}" names no requirement.'
    users = (part(prd, "Users") or "").lower()
    for screen in report.screens:
        if not screen.tags:
            yield (
                f'"{screen.title}" shows no requirement. Name what it shows in `req`, '
                "or set `standard: true` if every product has such a page."
            )
        if screen.role.lower() not in users:
            yield f'"{screen.role}" isn\'t one of the users in {PRD}.'
    if not report.paths:
        yield 'The list "paths" needs at least one main path.'


def _standard(prd: str, report: PageReport) -> Iterator[str]:
    """What every new product has, whether the requirements say so or not."""
    if SIGNS_IN.search(prd) and not any(screen.door for screen in report.screens):
        yield (
            "People sign in to this product, but no page has `door: true`. Each kind "
            "of user with an account starts at a sign-in page."
        )
    for role in dict.fromkeys(screen.role for screen in report.screens if screen.door):
        if not any(s.role == role and s.parts.get("photo") for s in report.screens):
            yield (
                f'"{role}" signs in, but has no profile. It needs a page with '
                "`kit.photo` and the person's name, opened from the account menu. If "
                "the requirements keep no photo of people, `none: true` shows the "
                "first letters of the name."
            )
    for screen in report.screens:
        if not (screen.home and IN_CHARGE.search(screen.role)):
            continue
        figures, charts = (screen.parts.get(part, 0) for part in ("stat", "chart"))
        if figures < FEWEST_FIGURES or not charts:
            yield (
                f'"{screen.title}", the first page of "{screen.role}", has {figures} '
                f"key figures and {charts} charts. It needs at least {FEWEST_FIGURES} "
                "figures and one chart, so that they see how things are going."
            )
