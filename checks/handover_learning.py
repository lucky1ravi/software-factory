"""Fixed checks on a handover: its numbers, files and proposals are real."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from factory.checks import CheckInput, CodeFacts, Finding
from factory.documents import part, readable
from factory.facts import FACTS

HANDOVER, LESSONS = "12-handover.md", "12-lessons.md"
PARTS = {
    HANDOVER: (
        "For users",
        "How to show it",
        "How to run it",
        "When something goes wrong",
        "What is not done",
        "Documents",
    ),
    LESSONS: ("Estimate against actual", "What came back", "Proposed changes"),
}
HOME = Path(__file__).parents[1]
MONEY = re.compile(r"US\$[\d,.]*\d")
LINK = re.compile(r"\]\((?!https?:|mailto:|#)([^)\s#]+)")
PROPOSAL = re.compile(r"^### \d+\. .+$", re.MULTILINE)
FIELD = re.compile(r"^- (Where|Change|Because): (\S.*)$", re.MULTILINE)
MOST_PROPOSALS = 3
# A client may read the handover, and this is nobody's business there.
INTERNAL = re.compile(
    r"\bagent \d+\b|\bUS\$\d|software factory|\bClaude\b", re.IGNORECASE
)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the last agent hands over."""
    if given.answer["status"] != "done":
        return []
    texts = {name: _read(given.files / name) for name in (*PARTS, FACTS)}
    return [Finding("fix", text) for text in _problems(texts, given.code)]


def _problems(texts: dict[str, str], code: CodeFacts | None) -> Iterator[str]:
    for name, headings in PARTS.items():
        for heading in headings:
            if not part(texts[name], heading):
                yield f'{name} needs text under "## {heading}".'
    found = INTERNAL.search(texts[HANDOVER])
    if found:
        yield f'{HANDOVER} may go to a client, so take out "{found[0]}".'
    known = set(MONEY.findall(texts[FACTS]))
    for amount in sorted(set(MONEY.findall(texts[LESSONS])) - known):
        yield f"{LESSONS} says {amount}, but {FACTS} doesn't."
    yield from _proposals(part(texts[LESSONS], "Proposed changes") or "")
    if code:
        yield from _documents(texts[HANDOVER], code)


def _proposals(text: str) -> Iterator[str]:
    """Each proposal names a real file of ours, the exact change and the reason."""
    pieces = PROPOSAL.split(text)[1:]
    if len(pieces) > MOST_PROPOSALS:
        yield f"{len(pieces)} proposals are too many. Keep the {MOST_PROPOSALS} best."
    for number, piece in enumerate(pieces, 1):
        fields = dict(FIELD.findall(readable(piece)))
        for name in ("Where", "Change", "Because"):
            if name not in fields:
                yield f'Proposal {number} needs a line "- {name}: ...".'
        where = fields.get("Where", "")
        if where and not (HOME / where).is_file():
            yield f"Proposal {number}: there is no file {where} in the factory."


def _documents(handover: str, code: CodeFacts) -> Iterator[str]:
    """Every corrected document is listed, and its links lead somewhere."""
    listed = part(handover, "Documents") or ""
    for name in code.changed:
        if Path(name).name not in listed:
            yield f'{name} has changed, but it isn\'t under "## Documents".'
        path = (code.app or Path()) / name
        for link in LINK.findall(_read(path)):
            if code.app and not (path.parent / link).exists():
                yield f"{name} has a link to {link}, and that isn't there."


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""
