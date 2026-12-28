"""Fixed checks on the brief and on the requirements document (PRD)."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path

from factory.checks import CheckInput, Finding
from factory.documents import (
    ANSWERS,
    ATTACHED,
    PRD,
    SPOKEN,
    WRITTEN,
    Requirement,
    is_linked_page,
    part,
    readable,
    requirements,
    said,
    was_replaced,
)

BRIEF = "02-brief.md"
SOURCES = "00-sources.md"
BRIEF_WORDS = 600
PRD_PARTS = ("Goal", "Users", "Requirements", "Out of scope", "Later")
SCREEN = re.compile(r"^- Screen: (?:yes|no)\b", re.MULTILINE)
# The request of a planned module lists what a person tries at the end.
DONE_WHEN = re.compile(r"^Done when:\s*$", re.MULTILINE)
GIVEN_WHEN_THEN = re.compile(r"Given\b.+\bwhen\b.+\bthen\b.+", re.IGNORECASE)
# These words mean something else to every reader, unless a number says how much.
VAGUE = re.compile(
    r"\b(?:fast(?:er)?|quick(?:ly)?|slow(?:ly)?(?! (?:connection|network|internet))"
    r"|(?<!as )soon|shortly|eas(?:y|ily)|simpl[ey]|user-friendly|intuitive(?:ly)?"
    r"|seamless(?:ly)?|robust|scalable|efficient(?:ly)?|appropriate(?:ly)?"
    r"|reasonable|several|(?<!how )(?<!as )many|etc|and so on|if necessary|as needed"
    r"|in real time)\b",
    re.IGNORECASE,
)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Product Analyst hands over."""
    match given.answer["status"]:
        case "needs_answer":
            questions = len(given.answer.get("questions") or [])
            return _fixes(_brief(given.files, questions))
        case "done":
            problems = _fixes(
                [
                    *_brief(given.files, 0),
                    *_prd(given.files),
                    *_every_source(given.files),
                ]
            )
            return problems or _notes(given.files)
    return []


def _fixes(problems: Iterable[str]) -> list[Finding]:
    return [Finding("fix", problem) for problem in problems]


def _every_source(folder: Path) -> Iterator[str]:
    """Nothing that came with the request may get lost without a word."""
    listed = folder / SOURCES
    if not listed.is_file() or not (folder / PRD).is_file():
        return
    numbers = re.findall(
        r"^- (S\d+):", listed.read_text(encoding="utf-8"), re.MULTILINE
    )
    text = (folder / PRD).read_text(encoding="utf-8")
    for number in numbers:
        if not re.search(rf"\b{number}\b", text):
            yield (
                f"{PRD} doesn't mention [{number}] from {SOURCES}. Build on it, or "
                'list it under "Out of scope" and say why.'
            )


def _notes(folder: Path) -> list[Finding]:
    """Rules that nobody gave, for a person to check."""
    return [
        Finding("note", f"{item.name}, {item.title}: {rule}")
        for item in requirements((folder / PRD).read_text(encoding="utf-8"))
        for rule in item.suggested
    ]


def _brief(folder: Path, questions: int) -> Iterator[str]:
    path = folder / BRIEF
    if not path.is_file():
        yield f"{BRIEF} is missing."
        return
    text = path.read_text(encoding="utf-8")
    words = len(text.split())
    if words > BRIEF_WORDS:
        yield f"{BRIEF} has {words} words. It must fit on one page: {BRIEF_WORDS}."
    if part(text, "Goal") is None:
        yield f'{BRIEF} has no "## Goal".'
    written = len(re.findall(r"^\d+\. ", part(text, "Questions") or "", re.MULTILINE))
    if not questions:
        if written:
            yield f"Your step is done, so {BRIEF} can't have open questions."
        if (folder / ANSWERS).is_file() and not part(text, "Decisions"):
            yield f'{BRIEF} needs the answers under "## Decisions".'
    elif written != questions:
        yield (
            f"{BRIEF} lists {written} questions, and your form lists {questions}. "
            "Both must have the same ones."
        )


def _prd(folder: Path) -> Iterator[str]:
    path = folder / PRD
    if not path.is_file():
        yield f"{PRD} is missing."
        return
    text = readable(path.read_text(encoding="utf-8"))
    for name in PRD_PARTS:
        if not part(text, name):
            yield f'{PRD} needs text under "## {name}".'
    request = folder / "00-request.md"
    asked = request.read_text(encoding="utf-8") if request.is_file() else ""
    if DONE_WHEN.search(asked) and not part(text, "Done when"):
        yield f'{PRD} needs the request\'s "Done when" lines under "## Done when".'
    found = requirements(text)
    for name, count in Counter(item.name for item in found).items():
        if count > 1:
            yield f"{name} is used {count} times. Every requirement needs its own ID."
    for item in found:
        yield from _requirement(item, folder)


def _requirement(item: Requirement, folder: Path) -> Iterator[str]:
    yield from _sources(item, folder)
    if not SCREEN.search(item.body):
        yield f'{item.name} needs a line "- Screen: yes" or "- Screen: no".'
    if len(item.checks) < 2:
        yield f"{item.name} needs at least two checks, such as {item.name}.a."
    for owner, letter, text in item.checks:
        if owner != item.name:
            yield f"{owner}.{letter} stands under {item.name}."
        if not GIVEN_WHEN_THEN.search(text):
            yield f"{owner}.{letter} must say: Given ..., when ..., then ..."
    for line in _wording(item):
        vague = VAGUE.search(line)
        # The digits in an ID, such as REQ-2.b, don't say how much.
        if vague and not re.search(r"\d", re.sub(r"REQ-\d+", "", line)):
            yield f'{item.name} says "{vague[0]}". Say how much, with a number.'


def _wording(item: Requirement) -> Iterator[str]:
    """The requirement and its checks. What a person said may stay vague."""
    for line in item.body.splitlines():
        if line.strip() and not line.startswith(("- Source:", "- Screen:")):
            yield line


def _sources(item: Requirement, folder: Path) -> Iterator[str]:
    if not item.sources:
        yield f'{item.name} needs a line like: - Source: 00-request.md, "exact words"'
    for name, words in item.sources:
        attached = ATTACHED.fullmatch(name)
        if not (attached or SPOKEN.fullmatch(name)) or not (folder / name).is_file():
            yield f"{item.name}: {name} isn't a file that a requirement can come from."
            continue
        if attached and (folder / name).suffix not in WRITTEN:
            # A picture or a PDF. The Spec Critic reads it and judges what it says.
            continue
        if is_linked_page(folder / name):
            yield (
                f"{item.name}: {name} is a linked page, not the person's wish. Ask "
                "about it, or put the idea under Later."
            )
            continue
        text = (folder / name).read_text(encoding="utf-8")
        if not said(words, text):
            yield f'{item.name}: "{words}" isn\'t in {name}. Copy the words exactly.'
        elif name == ANSWERS and was_replaced(words, text):
            yield (
                f'{item.name}: "{words}" is from your own suggestion, but the person '
                "answered that question in their own words. Take it out. Only if the "
                "team can't build without this rule, write it as: - Suggested: ..."
            )
