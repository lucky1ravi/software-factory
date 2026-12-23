"""Fixed checks on the brief and on the requirements document (PRD)."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from factory.checks import CheckInput, Finding, said

BRIEF, PRD = "02-brief.md", "02-prd.md"
ANSWERS = "00-answers.md"
BRIEF_WORDS = 600
PRD_PARTS = ("Goal", "Users", "Requirements", "Out of scope", "Later")
# The intake form and the brief are written by agents, so they prove nothing.
SOURCES = re.compile(
    r"00-request\.md|00-answers\.md|contract\.md|code-map\.md|comments/[\w-]+\.md"
)
HEADING = re.compile(r"^### (REQ-\d+): (\S.*)$", re.MULTILINE)
SOURCE = re.compile(r'^- Source: (\S+?), "(.+)"\s*$', re.MULTILINE)
SUGGESTED = re.compile(r"^- Suggested: (.+)$", re.MULTILINE)
SCREEN = re.compile(r"^- Screen: (?:yes|no)\b", re.MULTILINE)
CHECK = re.compile(r"^- (REQ-\d+)\.([a-z]): (.+)$", re.MULTILINE)
GIVEN_WHEN_THEN = re.compile(r"Given\b.+\bwhen\b.+\bthen\b.+", re.IGNORECASE)
# How the answers file looks: numbered questions, and then what a person replied.
REPLIES = re.compile(r"^## \d{4}-.*$", re.MULTILINE)
QUESTION = re.compile(r"^(\d+)\. (.+)$", re.MULTILINE)
NUMBER = re.compile(r"(?:^|(?<=[\s.;,]))(\d{1,2})[:.)]\s+")
ACCEPTS = re.compile(
    r"(?:yes|yeah|ok|okay|sure|fine|agreed|correct|good|as (?:you )?suggested"
    r"|(?:take |use )?your suggest(?:ion|ed))",
    re.IGNORECASE,
)
# These words mean something else to every reader, unless a number says how much.
VAGUE = re.compile(
    r"\b(?:fast(?:er)?|quick(?:ly)?|slow(?:ly)?(?! (?:connection|network|internet))"
    r"|(?<!as )soon|shortly|eas(?:y|ily)|simpl[ey]|user-friendly|intuitive(?:ly)?"
    r"|seamless(?:ly)?|robust|scalable|efficient(?:ly)?|appropriate(?:ly)?"
    r"|reasonable|several|(?<!how )(?<!as )many|etc|and so on|if necessary|as needed"
    r"|in real time)\b",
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
        """Its checks, as (requirement, letter, text)."""
        return CHECK.findall(self.body)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Product Analyst hands over."""
    match given.answer["status"]:
        case "needs_answer":
            questions = len(given.answer.get("questions") or [])
            return _fixes(_brief(given.files, questions))
        case "done":
            problems = _fixes([*_brief(given.files, 0), *_prd(given.files)])
            return problems or _notes(given.files)
    return []


def _fixes(problems: Iterable[str]) -> list[Finding]:
    return [Finding("fix", problem) for problem in problems]


def _notes(folder: Path) -> list[Finding]:
    """Rules that nobody gave, for a person to check."""
    return [
        Finding("note", f"{item.name}, {item.title.strip()}: {rule}")
        for item in requirements((folder / PRD).read_text(encoding="utf-8"))
        for rule in SUGGESTED.findall(item.body)
    ]


def part(text: str, name: str) -> str | None:
    """The text under one `##` heading, or None when the heading isn't there."""
    found = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return found[1].strip() if found else None


def requirements(prd: str) -> list[Requirement]:
    """Every requirement in the document."""
    text = part(_readable(prd), "Requirements") or ""
    pieces = HEADING.split(text)
    parts = zip(pieces[1::3], pieces[2::3], pieces[3::3], strict=True)
    return [Requirement(*part) for part in parts]


def _readable(text: str) -> str:
    """The text without bold and code marks, and with every bullet on one line."""
    return re.sub(r"\n[ \t]+(?![-*\d])", " ", text.replace("**", "").replace("`", ""))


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
    text = _readable(path.read_text(encoding="utf-8"))
    for name in PRD_PARTS:
        if not part(text, name):
            yield f'{PRD} needs text under "## {name}".'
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
    sources = SOURCE.findall(item.body)
    if not sources:
        yield f'{item.name} needs a line like: - Source: 00-request.md, "exact words"'
    for name, words in sources:
        if not SOURCES.fullmatch(name) or not (folder / name).is_file():
            yield f"{item.name}: {name} isn't a file that a requirement can come from."
        elif not said(words, (folder / name).read_text(encoding="utf-8")):
            yield f'{item.name}: "{words}" isn\'t in {name}. Copy the words exactly.'
        elif name == ANSWERS and _was_replaced(words, folder / name):
            yield (
                f'{item.name}: "{words}" is from your own suggestion, but the person '
                "answered that question in their own words. Take it out. Only if the "
                "team can't build without this rule, write it as: - Suggested: ..."
            )


def _was_replaced(words: str, answers: Path) -> bool:
    """Whether these words stand only in suggestions that got another answer."""
    valid: list[str] = []
    replaced: list[str] = []
    for reply in REPLIES.split(answers.read_text(encoding="utf-8"))[1:]:
        asked, _, own = reply.partition("\nAnswer: ")
        questions = QUESTION.findall(asked)
        pieces = NUMBER.split(own)
        by_number = dict(zip(pieces[1::2], pieces[2::2], strict=True))
        if len(questions) == 1 and not by_number:
            by_number = {questions[0][0]: own}
        valid.append(own)
        for number, question in questions:
            # A question that isn't mentioned was skipped, and that accepts it.
            accepted = ACCEPTS.match(by_number.get(number, "yes"))
            (valid if accepted else replaced).append(question)
    in_replaced = any(said(words, text) for text in replaced)
    return in_replaced and not any(said(words, text) for text in valid)
