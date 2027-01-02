"""What a person still has to decide about a design, and what they said to it.

The design documents list each open decision with the writer's suggestion. A program
puts every one of them to the person who approves the design, as a question of its own,
and reads the answer back. So no decision counts as made, or as still open, only because
an agent understood it that way.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from factory import asking, papers
from factory.state import DESIGN_WRITER, Attempt

WRITER = DESIGN_WRITER
CHAPTER = "Decisions needed"
ANSWERS = "00-answers.md"
COMMENTS = "comments"
# A comment says at the end of its first line when it was written.
COMMENTED = re.compile(r"From [^\n]*, (\S+)\n")
# How the Task Planner asks whether something is done that only a person can do.
ERRAND = "Do this before the first task"
# The table of decisions. Older documents have it without the last column.
TABLE = ("No", "Decision", "Why it matters", "Suggestion")
MORE = ("Who decides", "Needed by", "State")
# How the cell under "State" begins once a person has decided.
DECIDED = "Decided"
# How the question about a decision begins. Its number is read back from there.
ASKED = re.compile(r"Decision ([^:\n]{1,20}): ")
NOT_YET = "Not decided yet: go on with the suggestion"
ALL_AS_SUGGESTED = "Use your suggested answers."
# One entry of the answers file: when, what was asked, and what the person said.
ENTRY = re.compile(
    r"^## (\S+), [^\n]*\n\n(.*?)\n\nAnswer: (.*?)(?=\n\n## |\s*\Z)",
    re.DOTALL | re.MULTILINE,
)
# "3: " begins the answer to the third question. "10:30" and "3:1" are no such thing.
PLACE = re.compile(r"(?<![\w.])(\d{1,2}):(?!\d)\s*")
CHOSEN = "My choice: "
TAKES_IT = {
    "",
    "ok",
    "okay",
    "as suggested",
    "as you suggest",
    "your suggestion",
    "take your suggestion",
    "use your suggestion",
}


@dataclass(frozen=True)
class Decision:
    """One row of the table of decisions."""

    number: str
    decision: str
    why: str
    suggestion: str
    who: str = ""
    needed_by: str = ""
    state: str = ""

    @property
    def is_decided(self) -> bool:
        return self.state.casefold().startswith(DECIDED.casefold())


@dataclass(frozen=True)
class Said:
    """What a person said to one decision that was put to them.

    `kind` is `suggested` when they took the writer's suggestion, `open` when they left
    it for later, `own` for an answer in their own words, and `unread` when a program
    can't tell which part of the answer means this decision.
    """

    kind: str
    words: str = ""


def open_in(folder: Path) -> list[Decision]:
    """Every decision that a document still lists as open, once, in their order."""
    found: dict[str, Decision] = {}
    for one in _listed(folder):
        if not one.is_decided:
            found.setdefault(one.number, one)
    return list(found.values())


def decided_in(folder: Path) -> dict[str, str]:
    """What the documents say was decided, by the number of the decision."""
    return {one.number: one.state for one in _listed(folder) if one.is_decided}


def numbers_in(folder: Path) -> set[str]:
    """The number of every decision in the documents, open or made."""
    return {one.number for one in _listed(folder)}


def _listed(folder: Path) -> Iterator[Decision]:
    for document in papers.standard():
        yield from listed(papers.read(folder / document.file))


def listed(document: str) -> Iterator[Decision]:
    """The decisions in the text of one document, open or made."""
    for row in papers.rows(papers.section(document, CHAPTER) or "", TABLE, MORE):
        yield Decision(
            row["No"] or row["Decision"],
            row["Decision"],
            row["Why it matters"],
            row["Suggestion"],
            row["Who decides"],
            row["Needed by"],
            row["State"],
        )


def question(one: Decision) -> str:
    """One decision as a question for the person at the gate, with the suggestion.

    The decision itself comes first, so that a screen can show it in large letters.
    """
    parts = [f"Decision {one.number}: {_sentence(one.decision)}"]
    more = (
        ("Why it matters", one.why),
        ("Who decides", one.who),
        ("Needed by", one.needed_by),
    )
    parts += [f"{name}: {_sentence(text)}" for name, text in more if text.strip()]
    return asking.line(
        {
            "question": " ".join(parts),
            "suggested": one.suggestion,
            "choices": [NOT_YET],
        }
    )


def _sentence(text: str) -> str:
    text = " ".join(text.split())
    return text if text.endswith((".", "?", "!")) else f"{text}."


def asked(questions: Iterable[str]) -> set[str]:
    """The numbers of the decisions that were put to a person already."""
    found = (ASKED.match(text) for text in questions)
    return {one[1] for one in found if one}


def only_decisions(note: str) -> bool:
    """Whether every question of this list is a decision of the design."""
    questions = asking.read(note)
    return bool(questions) and all(ASKED.match(one.question) for one in questions)


def is_plain_yes(note: str, words: str) -> bool:
    """Whether a bare "yes" answers a single decision.

    To "Shall all emails start together?" with the suggestion "No", it can mean the
    opposite of the suggestion. So it goes to the writer as it is.
    """
    one = words.strip().casefold().rstrip(".") == "yes" and only_decisions(note)
    return one and len(asking.read(note)) == 1


def said(answers: str) -> dict[str, Said]:
    """What a person said to each decision that they were asked, by its number.

    `answers` is the text of the answers file. A later answer counts.
    """
    found: dict[str, Said] = {}
    for _, note, words in _entries(answers):
        numbers = {
            one.number: (begins[1], one.suggested)
            for one in asking.read(note)
            if (begins := ASKED.match(one.question))
        }
        replies = _replies(words.strip(), set(numbers))
        for place, (number, suggested) in numbers.items():
            if replies is None:
                found[number] = Said("unread")
            else:
                found[number] = _said(replies.get(place, ""), suggested)
    return found


def _entries(answers: str) -> list[tuple[str, str, str]]:
    return ENTRY.findall(answers.replace("\r\n", "\n"))


def _replies(words: str, places: set[int]) -> dict[int, str] | None:
    """The answer to each question by its place in the list, or None for free text.

    A question without an answer of its own takes the suggestion.
    """
    if words == ALL_AS_SUGGESTED:
        return {}
    first, *rest = PLACE.split(words)
    pairs = zip(rest[::2], rest[1::2], strict=True)
    replies = {int(place): text.strip() for place, text in pairs}
    if first.strip() or not set(replies) <= places:
        return None
    return replies


def _said(reply: str, suggested: str) -> Said:
    words = reply.removeprefix(CHOSEN).strip()
    plain = words.casefold().rstrip(" .")
    if plain in TAKES_IT or plain == suggested.casefold().rstrip(" ."):
        # Without a suggestion there is nothing to take, so nothing is decided.
        return Said("suggested" if suggested.strip() else "open")
    if plain.startswith("not decided yet"):
        return Said("open")
    return Said("own", words)


def told(answers: str) -> list[str]:
    """What the writer is told about the answers, so that it doesn't have to count."""
    lines = [_told(number, one) for number, one in said(answers).items()]
    if not lines:
        return []
    return [
        "A person was asked about your open decisions. This is what they said, "
        'as a program read it. Follow "When a person has decided" in your '
        "instructions:",
        *lines,
    ]


def _told(number: str, one: Said) -> str:
    if one.kind == "suggested":
        return f"- Decision {number}: decided, as you suggested."
    if one.kind == "open":
        return f"- Decision {number}: not decided yet. It stays open."
    if one.kind == "own":
        return f"- Decision {number}: they answered in their own words: {one.words}"
    return (
        f"- Decision {number}: the answer is in their own words, in the last entry "
        f"of {ANSWERS} that lists it. Read there what they say about it."
    )


def said_since(folder: Path, since: str) -> list[str]:
    """Where a person has said something in this run after a moment.

    Their answers and their comments count. The documents that describe the design
    were true at that moment, and may not be any more.
    """
    found = [
        f"{ANSWERS}, the entry of {at}"
        for at, note, words in _entries(papers.read(folder / ANSWERS))
        if _is_later(at, since) and not _only_says_what_is_done(note, words)
    ]
    for path in sorted((folder / COMMENTS).glob("*.md")):
        first = COMMENTED.match(papers.read(path))
        if first and _is_later(first[1], since):
            found.append(f"{COMMENTS}/{path.name}")
    return found


def _only_says_what_is_done(note: str, words: str) -> bool:
    """Whether a person only picked "It is done" or "Not done yet" for their errands."""
    questions = {one.number: one for one in asking.read(note)}
    if not questions or not all(
        one.question.startswith(ERRAND) for one in questions.values()
    ):
        return False
    replies = _replies(words.strip(), set(questions))
    return replies is not None and all(
        text.removeprefix(CHOSEN).strip(" .") in questions[place].choices
        for place, text in replies.items()
    )


def _is_later(at: str, since: str) -> bool:
    try:
        return datetime.fromisoformat(at) > datetime.fromisoformat(since)
    except (TypeError, ValueError):
        # Without a time nobody can say. Then the documents are left as they are.
        return False


def told_later(new: Iterable[str]) -> list[str]:
    """What the writer is told when a person has said more since it last wrote."""
    places = [f"- {one}" for one in new]
    if not places:
        return []
    return [
        "Since you last wrote the documents, a person has said more. Follow "
        '"When a person says more later" in your instructions. These are new:',
        *places,
    ]


def last_written(attempts: Iterable[Attempt]) -> str | None:
    """When the writer last began a hand-over of the documents that passed."""
    began = [
        one.started_at
        for one in attempts
        if one.agent == WRITER and one.outcome == "passed"
    ]
    return began[-1] if began else None
