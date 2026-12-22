"""Fixed checks on the review of the requirements."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from factory.checks import CheckInput, Finding
from factory.documents import (
    ANSWERS,
    PRD,
    SPOKEN,
    part,
    quotes,
    readable,
    requirements,
    said,
    table_rows,
    was_replaced,
)

REVIEW = "03-spec-review.md"
MOST_SUGGESTIONS = 3
TITLE = re.compile(r"^### (\d+)\. (Blocker|Should fix|Suggestion): (\S.*)$")
ID = re.compile(r"REQ-\d+")
SCOPES = ("in", "out", "unclear")


@dataclass(frozen=True)
class Issue:
    """One issue of the review."""

    number: str
    kind: str
    body: str

    @property
    def must_be_fixed(self) -> bool:
        """Whether the author has to act on it. A suggestion can be left."""
        return self.kind != "Suggestion"

    @property
    def about(self) -> str:
        """The requirements or parts that it is about."""
        return self.field("About")

    def field(self, name: str) -> str:
        """The text of one line, such as "Problem"."""
        found = re.search(rf"^- {name}: (\S.*)$", self.body, re.MULTILINE)
        return found[1] if found else ""


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Spec Critic hands over."""
    match given.answer["status"]:
        case "needs_answer":
            problem = "A review asks no questions. Write what is unclear as an issue."
            return [Finding("fix", problem)]
        case "done":
            return [Finding("fix", text) for text in _review(given)]
    return []


def _review(given: CheckInput) -> Iterator[str]:
    path = given.files / REVIEW
    if not path.is_file():
        yield f"{REVIEW} is missing."
        return
    text = readable(path.read_text(encoding="utf-8"))
    prd = readable((given.files / PRD).read_text(encoding="utf-8"))
    listed, scope = part(text, "Issues"), part(text, "Scope")
    if not listed:
        yield f'{REVIEW} needs "## Issues". Write "None" under it if there are none.'
    if not scope:
        yield f'{REVIEW} needs a table under "## Scope".'
    issues: list[Issue] = []
    for heading, body in _under_headings(listed or ""):
        title = TITLE.match(heading)
        if title is None:
            yield f'"{heading}" must look like: ### 1. Blocker: What is wrong'
        else:
            issues.append(Issue(title[1], title[2], body))
    for issue in issues:
        yield from _issue(issue, prd, given.files)
    suggestions = sum(not issue.must_be_fixed for issue in issues)
    if suggestions > MOST_SUGGESTIONS:
        yield f"{suggestions} suggestions are too many. Keep {MOST_SUGGESTIONS}."
    yield from _scope(scope or "", prd, issues)
    yield from _form(given.answer, [issue for issue in issues if issue.must_be_fixed])


def _under_headings(text: str) -> Iterator[tuple[str, str]]:
    """Every `###` heading, with the text under it."""
    pieces = re.split(r"^(### .*)$", text, flags=re.MULTILINE)
    return zip(pieces[1::2], pieces[2::2], strict=True)


def _issue(issue: Issue, prd: str, folder: Path) -> Iterator[str]:
    for name in ("About", "Problem", "Fix"):
        if not issue.field(name):
            yield f'Issue {issue.number} needs a line "- {name}: ...".'
    known = {item.name for item in requirements(prd)}
    for place in filter(None, issue.about.split(",")):
        ids = set(ID.findall(place))
        if not (ids <= known if ids else part(prd, place.strip()) is not None):
            yield (
                f'Issue {issue.number}: "{place.strip()}" is neither a requirement '
                f"nor a heading in {PRD}."
            )
    lines = quotes("Line", issue.body)
    if not lines:
        yield f'Issue {issue.number} needs a line like: - Line: {PRD}, "exact words"'
    for name, words in lines:
        if not (name == PRD or SPOKEN.fullmatch(name)) or not (folder / name).is_file():
            yield f"Issue {issue.number}: {name} isn't a file that you can quote."
            continue
        text = (folder / name).read_text(encoding="utf-8")
        if not said(words, text):
            yield (
                f'Issue {issue.number}: "{words}" isn\'t in {name}. '
                "Copy the words exactly."
            )
        elif name == ANSWERS and was_replaced(words, text):
            yield (
                f'Issue {issue.number}: "{words}" is only a suggestion, and the '
                "person answered that question in their own words. It proves nothing. "
                "If the issue still stands, quote their answer. If not, take it out."
            )


def _scope(table: str, prd: str, issues: list[Issue]) -> Iterator[str]:
    rows = [row for row in table_rows(table) if len(row) == 3]
    counts = Counter(row[0] for row in rows)
    known = [item.name for item in requirements(prd)]
    for name in known:
        if counts[name] != 1:
            yield f"{name} is {counts[name]} times in the scope table, not once."
    for name in counts.keys() - set(known):
        yield f'"{name}" is in the scope table, but it isn\'t a requirement.'
    covered = {
        i for issue in issues if issue.must_be_fixed for i in ID.findall(issue.about)
    }
    for name, scope, why in rows:
        if scope.lower() not in SCOPES or not why:
            yield f"{name} needs a scope (in, out or unclear) and a reason."
        elif scope.lower() != "in" and name not in covered:
            yield f'{name} is "{scope}", so it needs a blocker or a "should fix".'


def _form(answer: Mapping[str, Any], issues: list[Issue]) -> Iterator[str]:
    """The form decides what happens next, so it must say the same as the review."""
    right = "fix" if issues else "pass"
    if answer.get("verdict") not in (right, None):
        yield (
            f'The verdict must be "{right}". It\'s "fix" with a blocker or a '
            '"should fix", and "pass" without one.'
        )
    listed = [set(ID.findall(entry["where"])) for entry in answer.get("issues") or []]
    if listed != [set(ID.findall(issue.about)) for issue in issues]:
        yield (
            "Your form and your review must list the same blockers and "
            '"should fix" points, in the same order and with the same requirements.'
        )
