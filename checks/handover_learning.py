"""Fixed checks on a handover: its numbers, files and proposals are real."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from factory.checks import CheckInput, CodeFacts, Finding
from factory.documents import part, proposals
from factory.facts import FACTS

HANDOVER, LESSONS = "12-handover.md", "12-lessons.md"
# The app's description after this work. Every later run reads it, so it must be true.
MAP, OLD_MAP = "12-code-map.md", "code-map.md"
MAP_PARTS = ("People", "What it does")
MOST_MAP_CHARS = 12_000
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
    found = [*_problems(texts, given.code), *_map(given.files, given.run_apps)]
    return [Finding("fix", text) for text in found]


def _map(files: Path, run_apps: tuple[str, ...]) -> Iterator[str]:
    """The description of an app whose code this run changed is brought up to date."""
    if not any((files / "merged").glob("*.patch")):
        return
    text = _read(files / MAP)
    if not text.strip():
        yield f"Write {MAP}: {OLD_MAP}, brought up to date with what was merged."
        return
    # With several apps, the old description also has the other apps' headings.
    old = "" if run_apps else _read(files / OLD_MAP)
    headings = dict.fromkeys([*MAP_PARTS, *re.findall(r"^## +(.+?) *$", old, re.M)])
    for heading in headings:
        if not part(text, heading):
            yield f'{MAP} needs text under "## {heading}".'
    if "Nothing yet" in (part(text, "What it does") or ""):
        yield f"{MAP} still says that the app does nothing yet. Describe what it does."
    if len(text) > MOST_MAP_CHARS:
        yield (
            f"{MAP} has {len(text)} characters. Keep it under {MOST_MAP_CHARS}: every "
            "later run reads it."
        )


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
    found = proposals(text)
    if len(found) > MOST_PROPOSALS:
        yield f"{len(found)} proposals are too many. Keep the {MOST_PROPOSALS} best."
    for number, fields in enumerate(found, 1):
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
