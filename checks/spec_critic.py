"""Fixed checks on the two kinds of review: of the requirements, and of a prototype."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Generator, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from factory.checks import CheckInput, Finding
from factory.documents import (
    ANSWERS,
    ATTACHED,
    POINT,
    PRD,
    SPOKEN,
    WRITTEN,
    part,
    quotes,
    readable,
    requirements,
    said,
    table_rows,
    targets,
    was_replaced,
)
from factory.pages import read_report
from factory.standard import IN_A_RUN, KIND, POINTS

REVIEW, PROTOTYPE_REVIEW = "03-spec-review.md", "04-prototype-review.md"
BUILDER = "prototype-builder"
MOST_SUGGESTIONS = 3
TITLE = re.compile(r"^### (\d+)\. (Blocker|Should fix|Suggestion): (\S.*)$")
ID = re.compile(r"REQ-\d+")
SCOPES = ("in", "out", "unclear")
# Whether a word or a point of the list is settled truly.
TRUE = ("yes", "no")
# How every product's screens are built. Like the list, it is in the run to be quoted.
SCREENS = "screens.md"


@dataclass(frozen=True)
class Issue:
    """One issue of the review."""

    number: str
    kind: str
    body: str
    title: str = ""

    @property
    def must_be_fixed(self) -> bool:
        """Whether the author has to act on it. A suggestion can be left."""
        return self.kind != "Suggestion"

    @property
    def ids(self) -> set[str]:
        """The requirements that it is about."""
        return set(ID.findall(self.field("About")))

    @property
    def screens(self) -> list[str]:
        """The screens that it is about, in a review of a prototype."""
        places = (place.strip() for place in self.field("Screen").split(","))
        return [place for place in places if place]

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
            kind = _of_prototype if given.reviews == BUILDER else _of_requirements
            return [Finding("fix", text) for text in kind(given)]
    return []


def _of_requirements(given: CheckInput) -> Iterator[str]:
    text = yield from _text(given.files / REVIEW, "Scope")
    if text is None:
        return
    prd = readable((given.files / PRD).read_text(encoding="utf-8"))
    issues = yield from _issues(text)
    for issue in issues:
        yield from _about(issue, prd)
        yield from _lines(issue, given.files)
    names = [item.name for item in requirements(prd)]
    covered = {i for issue in issues if issue.must_be_fixed for i in issue.ids}
    scope = part(text, "Scope") or ""
    yield from _table(scope, "requirement", names, covered)
    if (given.files / IN_A_RUN).is_file():
        yield from _never_out(scope, prd)
        yield from _settled(part(text, POINTS), prd, issues)
    yield from _form(given.answer, issues)
    yield from _decide(given.answer, prd, ())


def _of_prototype(given: CheckInput) -> Iterator[str]:
    text = yield from _text(given.files / PROTOTYPE_REVIEW, "Screens")
    if text is None:
        return
    prd = readable((given.files / PRD).read_text(encoding="utf-8"))
    report = read_report(given.files)
    names = [screen.name for screen in report.screens] if report else []
    issues = yield from _issues(text)
    for issue in issues:
        yield from _about(issue, prd)
        yield from _screens(issue, names)
    covered = {i for issue in issues if issue.must_be_fixed for i in issue.screens}
    yield from _table(part(text, "Screens") or "", "screen", names, covered)
    yield from _form(given.answer, issues)
    yield from _decide(given.answer, prd, names)


def _text(path: Path, table: str) -> Generator[str, None, str | None]:
    """The review as text, or None when there is nothing to check."""
    if not path.is_file():
        yield f"{path.name} is missing."
        return None
    text = readable(path.read_text(encoding="utf-8"))
    if not part(text, "Issues"):
        yield f'{path.name} needs "## Issues". Write "None" under it if there are none.'
    if not part(text, table):
        yield f'{path.name} needs a table under "## {table}".'
    return text


def _issues(text: str) -> Generator[str, None, list[Issue]]:
    issues: list[Issue] = []
    for heading, body in _under_headings(part(text, "Issues") or ""):
        title = TITLE.match(heading)
        if title is None:
            yield f'"{heading}" must look like: ### 1. Blocker: What is wrong'
        else:
            issues.append(Issue(title[1], title[2], body, title[3]))
    suggestions = sum(not issue.must_be_fixed for issue in issues)
    if suggestions > MOST_SUGGESTIONS:
        yield f"{suggestions} suggestions are too many. Keep {MOST_SUGGESTIONS}."
    return issues


def _under_headings(text: str) -> Iterator[tuple[str, str]]:
    """Every `###` heading, with the text under it."""
    pieces = re.split(r"^(### .*)$", text, flags=re.MULTILINE)
    return zip(pieces[1::2], pieces[2::2], strict=True)


def _about(issue: Issue, prd: str) -> Iterator[str]:
    for name in ("About", "Problem", "Fix"):
        if not issue.field(name):
            yield f'Issue {issue.number} needs a line "- {name}: ...".'
    known = {item.name for item in requirements(prd)}
    rows = _listed(prd)
    for raw in filter(None, issue.field("About").split(",")):
        place, ids = raw.strip(), set(ID.findall(raw))
        if ids <= known if ids else place in rows or part(prd, place) is not None:
            continue
        if by := _met_by(prd, place):
            # Which requirements an issue covers is read from this line.
            yield (
                f'Issue {issue.number}: "{place}" has no row in {PRD}. It is met by '
                f"{by}, so give the requirement."
            )
        else:
            also = f', nor a row under "{KIND}" or "{POINTS}"' if rows else ""
            yield (
                f'Issue {issue.number}: "{place}" is neither a requirement nor a '
                f"heading in {PRD}{also}."
            )


def _met_by(prd: str, point: str) -> str:
    """The requirements that name this point of the list."""
    return ", ".join(one.name for one in requirements(prd) if point in one.standard)


def _lines(issue: Issue, folder: Path) -> Iterator[str]:
    """Look up every line that the issue quotes."""
    lines = quotes("Line", issue.body)
    if not lines:
        yield f'Issue {issue.number} needs a line like: - Line: {PRD}, "exact words"'
    for name, words in lines:
        attached = ATTACHED.fullmatch(name)
        ours = name in (PRD, IN_A_RUN, SCREENS)
        known = ours or SPOKEN.fullmatch(name) or attached
        if not known or not (folder / name).is_file():
            yield f"Issue {issue.number}: {name} isn't a file that you can quote."
            continue
        if attached and (folder / name).suffix not in WRITTEN:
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


def _screens(issue: Issue, names: Sequence[str]) -> Iterator[str]:
    if not issue.screens:
        yield f'Issue {issue.number} needs a line "- Screen: ..." with its id.'
    for name in issue.screens:
        if name not in names:
            yield f'Issue {issue.number}: there is no screen with the id "{name}".'


def _table(
    table: str, kind: str, names: Sequence[str], covered: set[str]
) -> Iterator[str]:
    """Everything is in the table once, and whatever isn't in scope has an issue."""
    rows = [row for row in table_rows(table) if len(row) == 3]
    counts = Counter(row[0] for row in rows)
    for name in names:
        if counts[name] != 1:
            yield f"{name} is {counts[name]} times in the table, not once."
    for name in counts.keys() - set(names):
        yield f'"{name}" is in the table, but there is no such {kind}.'
    for name, scope, why in rows:
        if scope.lower() not in SCOPES or not why:
            yield f"{name} needs a scope (in, out or unclear) and a reason."
        elif scope.lower() != "in" and name not in covered:
            yield f'{name} is "{scope}", so it needs a blocker or a "should fix".'


def _never_out(table: str, prd: str) -> Iterator[str]:
    """What the list asks for is wanted, although no person said it."""
    asked = {item.name: item.standard for item in requirements(prd) if item.standard}
    for row in table_rows(table):
        if len(row) == 3 and row[1].lower() == "out" and row[0] in asked:
            yield (
                f'{row[0]} can\'t be "out": it names {asked[row[0]][0]} of '
                f"{IN_A_RUN}, and the list asks for that. If it holds more than the "
                'point says, call it "unclear", and say in an issue what is too much.'
            )


def _listed(prd: str) -> list[str]:
    """The words and the points of the list that the requirements settle in a row."""
    words = [row[0] for row in table_rows(part(prd, KIND) or "") if row]
    rows = table_rows(part(prd, POINTS) or "")
    points = [number for row in rows if row for number in POINT.findall(row[0])]
    return list(dict.fromkeys([*words, *points]))


def _settled(table: str | None, prd: str, issues: Sequence[Issue]) -> Iterator[str]:
    """Each word and each point that the requirements settle is judged by itself."""
    names = _listed(prd)
    if not names:
        return
    if table is None:
        yield (
            f'{REVIEW} needs a table under "## {POINTS}": one row for each word under '
            f'"{KIND}" and each point under "{POINTS}" in {PRD}, with "yes" or "no", '
            "and why."
        )
        return
    judged = [row for row in table_rows(table) if len(row) == 3]
    counts = Counter(row[0] for row in judged)
    for name in names:
        if counts[name] != 1:
            yield (
                f'{name} is {counts[name]} times in the table under "## {POINTS}", '
                "not once."
            )
    for name in sorted(counts.keys() - set(names)):
        yield (
            f'"{name}" is in the table under "## {POINTS}", but {PRD} settles no '
            "such word or point."
        )
    open_issues = [issue for issue in issues if issue.must_be_fixed]
    for name, true, why in judged:
        if true.lower() not in TRUE or not why:
            yield f'{name} under "## {POINTS}" needs "yes" or "no", and a reason.'
        elif true.lower() == "no" and not any(_names(i, name) for i in open_issues):
            yield (
                f'{name} is "no" under "## {POINTS}", so it needs a blocker or a '
                '"should fix" that names it.'
            )


def _names(issue: Issue, name: str) -> bool:
    """Whether an issue speaks of this word or point. S-1 is not S-13."""
    text = f"{issue.title}\n{issue.body}"
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text) is not None


def _decide(
    answer: Mapping[str, Any], prd: str, screens: Sequence[str]
) -> Iterator[str]:
    """What goes to a person at the gate is about something that is really there."""
    if "decide" not in answer:
        yield (
            "`decide` is missing in your form. List what needs a person's judgement, "
            "or give an empty list if nothing does."
        )
    known = {item.name for item in requirements(prd)}
    topics = {row.topic for row in targets(prd)}
    # A point of the list can need a person as much as a requirement: one that a row
    # settles, and one that a requirement meets.
    met = (point for one in requirements(prd) for point in one.standard)
    listed = {*_listed(prd), *met}
    also = f', nor a row under "{KIND}" or "{POINTS}"' if listed else ""
    for number, one in enumerate(answer.get("decide") or [], 1):
        for place in one["about"]:
            if place not in known | topics | listed and part(prd, place) is None:
                yield (
                    f'Decision {number}: "{place}" is neither a requirement, nor a '
                    f"topic under Targets, nor a heading in {PRD}{also}."
                )
        screen = one.get("screen")
        if screen and screen not in screens:
            yield (
                f'Decision {number}: there is no screen with the id "{screen}". Leave '
                "`screen` out if none fits."
            )
    themes = answer.get("themes") or []
    named = [name for theme in themes for name in theme["requirements"]]
    for name in sorted(set(named) - known):
        yield f"{name} is in a theme, but there is no such requirement."
    for name, count in sorted(Counter(named).items()):
        if count > 1:
            yield f"{name} is in {count} themes, not in one."


def _form(answer: Mapping[str, Any], issues: Sequence[Issue]) -> Iterator[str]:
    """The form decides what happens next, so it must say the same as the review."""
    issues = [issue for issue in issues if issue.must_be_fixed]
    right = "fix" if issues else "pass"
    if answer.get("verdict") not in (right, None):
        yield (
            f'The verdict must be "{right}". It\'s "fix" with a blocker or a '
            '"should fix", and "pass" without one.'
        )
    listed = [set(ID.findall(entry["where"])) for entry in answer.get("issues") or []]
    if listed != [issue.ids for issue in issues]:
        yield (
            "Your form and your review must list the same blockers and "
            '"should fix" points, in the same order and with the same requirements.'
        )
