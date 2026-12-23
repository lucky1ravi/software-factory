"""Fixed checks on the threat model of a design: nothing is left out or unclear."""

from __future__ import annotations

import re
from collections.abc import Generator, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from factory.checks import CheckInput, Finding
from factory.documents import part, readable, table_rows

DESIGN, REPORT, DESIGNER = "05-architecture.md", "06-threat-model.md", "architect"
PARTS = ("In short", "Ways in", "Threats", "Handled well")
TITLE = re.compile(r"^### (\d+)\. (High|Medium|Low): (\S.*)$", re.MULTILINE)
HEADING = re.compile(r"^### .*$", re.MULTILINE)
FIELDS = ("Where", "Kind", "How", "Fix", "Test")
KINDS = (
    "Fake identity",
    "Change data",
    "Deny an action",
    "See data",
    "Block the service",
    "Gain rights",
)
CALL = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE) (/[^\s?|]*)")
NONE = re.compile(r"none\b", re.IGNORECASE)
MOST_THREATS = 10


@dataclass(frozen=True)
class Threat:
    """One threat of the report."""

    number: str
    severity: str
    body: str

    @property
    def must_be_closed(self) -> bool:
        """Whether the design has to change. A low threat can stay."""
        return self.severity != "Low"

    def field(self, name: str) -> str:
        """The text of one line, such as "Fix"."""
        found = re.search(rf"^- {name}: (\S.*)$", self.body, re.MULTILINE)
        return found[1] if found else ""


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Security Reviewer hands over."""
    if given.reviews not in (DESIGNER, None):
        # The review of code comes together with the agent that writes the code.
        return [Finding("ask", "Agent 6 can't review code yet, so please do it.")]
    match given.answer["status"]:
        case "needs_answer":
            problem = "A review asks no questions. Write what is unclear as a threat."
            return [Finding("fix", problem)]
        case "done":
            return [Finding("fix", text) for text in _problems(given)]
    return []


def _problems(given: CheckInput) -> Iterator[str]:
    path = given.files / REPORT
    if not path.is_file():
        yield f"{REPORT} is missing."
        return
    text = readable(path.read_text(encoding="utf-8"))
    for heading in PARTS:
        if not part(text, heading):
            yield f'{REPORT} needs "## {heading}". Write "None" if there is nothing.'
    threats = yield from _threats(part(text, "Threats") or "")
    design = readable((given.files / DESIGN).read_text(encoding="utf-8"))
    yield from _ways_in(part(text, "Ways in") or "", design, threats)
    yield from _form(given.answer, threats)


def _threats(text: str) -> Generator[str, None, list[Threat]]:
    headings = HEADING.findall(text)
    pieces = TITLE.split(text)
    threats = [
        Threat(number, severity, body)
        for number, severity, body in zip(
            pieces[1::4], pieces[2::4], pieces[4::4], strict=True
        )
    ]
    if len(threats) != len(headings):
        yield 'Every heading under "## Threats" must look like: ### 1. High: The hole'
    if [threat.number for threat in threats] != [
        str(number) for number in range(1, len(threats) + 1)
    ]:
        yield "Number the threats from 1, without a gap."
    if len(threats) > MOST_THREATS:
        yield f"{len(threats)} threats are too many. Keep the {MOST_THREATS} worst."
    for threat in threats:
        for name in FIELDS:
            if not threat.field(name):
                yield f'Threat {threat.number} needs a line "- {name}: ...".'
        if threat.field("Kind") and threat.field("Kind") not in KINDS:
            yield f"Threat {threat.number}: its kind must be one of {', '.join(KINDS)}."
    return threats


def _ways_in(table: str, design: str, threats: Sequence[Threat]) -> Iterator[str]:
    """Every call of the design is looked at, and every threat has its place."""
    rows = [row for row in table_rows(table) if len(row) == 4]
    listed = "\n".join(row[0] for row in rows)
    calls = [CALL.search(row[0]) for row in table_rows(part(design, "API") or "")]
    for call in filter(None, calls):
        if not any(call[0] == found[0] for found in CALL.finditer(listed)):
            yield f'"{call[0]}" is missing in the table under "## Ways in".'
    numbers = {threat.number for threat in threats}
    named = set()
    for row in rows:
        found = set(re.findall(r"\d+", row[3])) if not NONE.match(row[3]) else set()
        named |= found
        if not found and not NONE.match(row[3]):
            yield (
                f'"{row[0]}" needs the numbers of its threats, or "None:" and a reason.'
            )
        for number in sorted(found - numbers):
            yield f'"{row[0]}" names threat {number}, but there is no such threat.'
    for number in sorted(numbers - named, key=int):
        yield f'Threat {number} isn\'t in the table under "## Ways in".'


def _form(answer: Mapping[str, Any], threats: Sequence[Threat]) -> Iterator[str]:
    """The form decides what happens next, so it must say the same as the report."""
    open_threats = [threat.number for threat in threats if threat.must_be_closed]
    right = "fix" if open_threats else "pass"
    if answer.get("verdict") not in (right, None):
        yield (
            f'The verdict must be "{right}". It\'s "fix" with a High or Medium threat, '
            'and "pass" without one.'
        )
    issues = answer.get("issues") or []
    if [re.sub(r"\D", "", issue["where"]) for issue in issues] != open_threats:
        yield (
            "Your form and your report must list the same High and Medium threats, in "
            'the same order. In the form, "where" is only the number: Threat 1.'
        )
