"""Read the documents that agents write, and look up what they quote."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

HEADING = re.compile(r"^### (REQ-\d+): (\S.*)$", re.MULTILINE)
CHECK = re.compile(r"^- (REQ-\d+)\.([a-z]): (.+)$", re.MULTILINE)
# REQ-1.a in a title, or req_1_a in the name of a method.
CHECK_NAME = re.compile(r"req[-_ ]?(\d+)[._]?([a-z])(?![a-z])", re.IGNORECASE)
# In a milestone: a part of a requirement that a later milestone builds, and which one.
NOT_YET = re.compile(r"^- Not yet: (.+?) \((M\d+)\)\.?[ \t]*$", re.MULTILINE)
SUGGESTED = re.compile(r"^- Suggested: (.+)$", re.MULTILINE)
# A point of the list of what every product has, and the line that names it.
POINT = re.compile(r"\bS-\d+\b")
STANDARD = re.compile(r"^- Standard:(.*)$", re.MULTILINE)
REQUEST, ANSWERS, PRD = "00-request.md", "00-answers.md", "02-prd.md"
# The intake form and the brief are written by agents, so they prove nothing.
SPOKEN = re.compile(
    r"00-request\.md|00-answers\.md|contract\.md|code-map\.md|comments/[\w-]+\.md"
)
# A file that the person attached. Words can be looked up in the written kinds only.
ATTACHED = re.compile(r"sources/S\d+\.[a-z]+")
WRITTEN = (".md", ".txt", ".csv")
# How the text of a linked page starts. It was not written by the person.
LINKED_PAGE = "# The page at "
# How the answers file looks: numbered questions, and then what a person replied.
REPLIES = re.compile(r"^## \d{4}-.*$", re.MULTILINE)
QUESTION = re.compile(r"^(\d+)\. (.+)$", re.MULTILINE)
_SUGGESTION = re.compile(r".* \(suggested: (.*)\)")
# "Question 3", "Questions 3 and 4", "Questions 7 to 9".
_NAMED = re.compile(
    r"\bquestions? (\d+(?:(?:, | and |, and | to | ?[-\u2013] ?)\d+)*)", re.IGNORECASE
)
NUMBER = re.compile(r"(?:^|(?<=[\s.;,]))(\d{1,2})[:.)]\s+")
ACCEPTS = re.compile(
    r"(?:yes|yeah|ok|okay|sure|fine|agreed|correct|good|as (?:you )?suggested"
    r"|(?:take |use )?your suggest(?:ion|ed))",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Requirement:
    """One requirement, with everything written under its heading."""

    name: str
    title: str
    body: str

    @property
    def checks(self) -> list[tuple[str, str, str]]:
        """Its checks, as (requirement, letter, text).

        One that waits for a later milestone isn't among them: nobody can prove it yet.
        """
        later = " ".join(what for what, _ in self.not_yet)
        found = CHECK.findall(self.body)
        return [
            one for one in found if not re.search(rf"\b{one[0]}\.{one[1]}\b", later)
        ]

    @property
    def not_yet(self) -> list[tuple[str, str]]:
        """The parts of it that wait, as (what, the milestone that builds it)."""
        return NOT_YET.findall(self.body)

    @property
    def sources(self) -> list[tuple[str, str]]:
        """What it quotes, as (file, words)."""
        return quotes("Source", self.body)

    @property
    def suggested(self) -> list[str]:
        """The rules in it that no person gave."""
        return SUGGESTED.findall(self.body)

    @property
    def standard(self) -> list[str]:
        """The points of the list of what every product has that it meets."""
        return [
            number
            for line in STANDARD.findall(self.body)
            for number in POINT.findall(line)
        ]


_PROPOSAL = re.compile(r"^### \d+\. .+$", re.MULTILINE)
_FIELD = re.compile(r"^- (Where|Change|Because): (\S.*)$", re.MULTILINE)


def requirements(prd: str) -> list[Requirement]:
    """Every requirement in a requirements document (PRD)."""
    text = part(readable(prd), "Requirements") or ""
    pieces = HEADING.split(text)
    parts = zip(pieces[1::3], pieces[2::3], pieces[3::3], strict=True)
    return [Requirement(name, title.strip(), body) for name, title, body in parts]


@dataclass(frozen=True)
class Target:
    """One row under "Targets": what the product has to reach."""

    topic: str
    target: str
    measured: str
    source: str

    @property
    def assumed(self) -> bool:
        """Whether nobody said it."""
        return self.source.rstrip(".").casefold() == "assumed"


def targets(prd: str) -> list[Target]:
    """The rows under "Targets" that have all four cells."""
    rows = table_rows(part(readable(prd), "Targets") or "")
    return [Target(*row) for row in rows if len(row) == 4]


def assumptions(prd: str) -> list[str]:
    """The lines under "Assumptions": what nobody said about the whole product."""
    lines = re.findall(
        r"^- (.+)$", part(readable(prd), "Assumptions") or "", re.MULTILINE
    )
    return [line.strip() for line in lines if line.strip(" .").casefold() != "none"]


def own_words(answers: str) -> str:
    """Only what the person replied, without the questions and the suggestions."""
    replies = REPLIES.split(answers)[1:]
    return "\n".join(reply.partition("\nAnswer: ")[2] for reply in replies)


def checks_named(text: str) -> set[tuple[str, str]]:
    """The checks that a text or the name of a test mentions, as (number, letter)."""
    return {(number, letter.lower()) for number, letter in CHECK_NAME.findall(text)}


def quotes(label: str, text: str) -> list[tuple[str, str]]:
    """Lines such as `- Source: 00-request.md, "exact words"`, as (file, words)."""
    return re.findall(rf'^- {label}: (\S+?), "(.+)"\s*$', text, re.MULTILINE)


def questions_named(cell: str) -> list[int]:
    """The questions that a cell names, as in "Questions 3 and 4" or "Questions 7 to 9".

    What stands in quotation marks is somebody's own words, and names no question.
    """
    outside = re.sub(r'"[^"]*"', "", cell)
    return [
        int(number)
        for found in _NAMED.findall(outside)
        for number in re.findall(r"\d+", found)
    ]


def part(text: str, name: str) -> str | None:
    """The text under one `##` heading, or None when the heading isn't there."""
    found = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return found[1].strip() if found else None


def proposals(text: str) -> list[dict[str, str]]:
    """The proposed changes under one heading, each with its "- Name: ..." lines."""
    return [
        dict(_FIELD.findall(readable(piece))) for piece in _PROPOSAL.split(text)[1:]
    ]


def under(name: str, text: str) -> str:
    """The first heading that starts with this name, and the text up to the next one."""
    start = re.escape(name.strip())
    found = re.search(rf"^#+ {start}(?!\w).*?(?=^#|\Z)", text, re.M | re.S | re.I)
    return found[0] if name.strip() and found else ""


def readable(text: str) -> str:
    """The text without bold and code marks, and with every bullet on one line."""
    return re.sub(r"\n[ \t]+(?![-*\d])", " ", text.replace("**", "").replace("`", ""))


def said(words: str, text: str) -> bool:
    """Whether these words are in the text. Dots stand for words left out."""
    source, start = _plain(text), 0
    pieces = [piece for piece in re.split(r"\.\.\.|…", words) if piece.strip()]
    for piece in pieces:
        start = source.find(_plain(piece), start)
        if start < 0:
            return False
        start += 1
    return bool(pieces)


def is_linked_page(path: Path) -> bool:
    return (
        path.suffix == ".md"
        and path.is_file()
        and path.read_text(encoding="utf-8").startswith(LINKED_PAGE)
    )


def was_replaced(words: str, answers: str) -> bool:
    """Whether these words stand only in suggestions that got another answer."""
    valid, replaced = _sorted_out(answers)
    in_replaced = any(said(words, text) for text in replaced)
    return in_replaced and not any(said(words, text) for text in valid)


def accepted(words: str, answers: str) -> bool:
    """Whether a person said these words, or accepted the suggestion that has them.

    Words that stand only among the choices of a question were offered, not chosen.
    """
    return any(said(words, text) for text in _sorted_out(answers)[0])


def chosen(words: str, answers: str) -> bool:
    """Whether a person picked these words, or accepted the suggestion that has them.

    Here the words of the question itself don't count: it may name all that is offered.
    """
    said_or_taken = _sorted_out(answers)[0]
    return any(said(words, _suggested(text)) for text in said_or_taken)


def _suggested(text: str) -> str:
    """The suggestion of a question. A person's own reply is returned as it is."""
    found = _SUGGESTION.fullmatch(text.strip())
    return found[1] if found else text


def _sorted_out(answers: str) -> tuple[list[str], list[str]]:
    """What counts as said, and the questions whose suggestion got another answer."""
    valid: list[str] = []
    replaced: list[str] = []
    for reply in REPLIES.split(answers)[1:]:
        asked, _, own = reply.partition("\nAnswer: ")
        questions = QUESTION.findall(asked)
        pieces = NUMBER.split(own)
        by_number = dict(zip(pieces[1::2], pieces[2::2], strict=True))
        if len(questions) == 1 and not by_number:
            by_number = {questions[0][0]: own}
        valid.append(own)
        for number, question in questions:
            # A question that isn't mentioned was skipped, and that accepts it.
            took_it = ACCEPTS.match(by_number.get(number, "yes"))
            (valid if took_it else replaced).append(question)
    return valid, replaced


def table_rows(text: str) -> Iterator[list[str]]:
    """The rows of a Markdown table, without its header."""
    rows = [line.strip() for line in text.splitlines() if line.strip().startswith("|")]
    for row in rows[2:]:
        yield [cell.strip() for cell in re.split(r"(?<!\\)\|", row)[1:-1]]


def _plain(text: str) -> str:
    """Text without case, line breaks, Markdown marks and curly quotes."""
    marks = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u200b": ""}
    # YAML doubles a quote that stands inside quoted text.
    text = text.translate(str.maketrans(marks)).replace("''", "'")
    return " ".join(re.sub(r"[*_`]", "", text).lower().split())
