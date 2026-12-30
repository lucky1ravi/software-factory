"""Fixed checks on the review of how a prototype looks and feels."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from factory.checks import CheckInput, Finding
from factory.documents import part, readable, table_rows
from factory.pages import read_report

REVIEW = "04-design-review.md"
TITLE = re.compile(r"^### (\d+)\. (Blocker|Should fix|Suggestion): (\S.*)$")
MOST_SUGGESTIONS = 3
MARKS = ("1", "2", "3", "4", "5")
# A page with a lower mark goes back to the builder.
GOOD = 4


@dataclass(frozen=True)
class Issue:
    """One issue of the review."""

    number: str
    must_be_fixed: bool
    body: str

    @property
    def screens(self) -> list[str]:
        """The screens that it is about."""
        return _names(self.field("Screen"))

    def field(self, name: str) -> str:
        """The text of one line, such as "Problem"."""
        found = re.search(rf"^- {name}: (\S.*)$", self.body, re.MULTILINE)
        return found[1] if found else ""


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Design Reviewer hands over."""
    match given.answer["status"]:
        case "needs_answer":
            problem = "A review asks no questions. Write what is unclear as an issue."
            return [Finding("fix", problem)]
        case "done":
            return [Finding("fix", text) for text in _problems(given)]
    return []


def _problems(given: CheckInput) -> Iterator[str]:
    path: Path = given.files / REVIEW
    if not path.is_file():
        yield f"{REVIEW} is missing."
        return
    text = readable(path.read_text(encoding="utf-8"))
    issues = _issues(text)
    if not part(text, "Issues"):
        yield f'{REVIEW} needs "## Issues". Write "None" under it if there are none.'
    for heading in re.findall(r"^### .*$", part(text, "Issues") or "", re.MULTILINE):
        if TITLE.match(heading) is None:
            yield f'"{heading}" must look like: ### 1. Blocker: What is wrong'
    report = read_report(given.files)
    names = [screen.name for screen in report.screens] if report else []
    for issue in issues:
        for name in ("Screen", "Problem", "Fix"):
            if not issue.field(name):
                yield f'Issue {issue.number} needs a line "- {name}: ...".'
        for name in issue.screens:
            if name not in names:
                yield f'Issue {issue.number}: there is no screen with the id "{name}".'
    suggestions = sum(not issue.must_be_fixed for issue in issues)
    if suggestions > MOST_SUGGESTIONS:
        yield f"{suggestions} suggestions are too many. Keep {MOST_SUGGESTIONS}."
    serious = [issue for issue in issues if issue.must_be_fixed]
    yield from _marks(part(text, "Marks") or "", names, serious)
    right = "fix" if serious else "pass"
    if given.answer.get("verdict") != right:
        yield (
            f'The verdict must be "{right}". It\'s "fix" with a blocker or a '
            '"should fix", and "pass" without one.'
        )
    listed = [set(_names(one["where"])) for one in given.answer.get("issues") or []]
    if listed != [set(issue.screens) for issue in serious]:
        yield (
            "Your form and your review must list the same blockers and "
            '"should fix" points, in the same order and with the same screens.'
        )


def _issues(text: str) -> list[Issue]:
    pieces = re.split(r"^(### .*)$", part(text, "Issues") or "", flags=re.MULTILINE)
    return [
        Issue(title[1], title[2] != "Suggestion", body)
        for heading, body in zip(pieces[1::2], pieces[2::2], strict=True)
        if (title := TITLE.match(heading))
    ]


def _marks(table: str, names: list[str], serious: list[Issue]) -> Iterator[str]:
    """Each screen has one mark, and a weak one has an issue."""
    rows = [row for row in table_rows(table) if len(row) == 3]
    counts = Counter(row[0] for row in rows)
    covered = {name for issue in serious for name in issue.screens}
    for name in names:
        if counts[name] != 1:
            yield f'{name} is {counts[name]} times under "Marks", not once.'
    for name in sorted(counts.keys() - set(names)):
        yield f'"{name}" has a mark, but there is no such screen.'
    for name, mark, why in rows:
        if mark not in MARKS or not why:
            yield f"{name} needs a whole mark from 1 to 5, and a reason."
        elif int(mark) < GOOD and name not in covered:
            yield (
                f"{name} has the mark {mark}, so it needs a blocker or a "
                '"should fix".'
            )


def _names(text: str) -> list[str]:
    return [name.strip() for name in text.split(",") if name.strip()]
