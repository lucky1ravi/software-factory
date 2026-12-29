"""What a person looks at before a gate, sorted by how much it needs them.

First the few decisions that the reviewer picked, then the numbers, the faults, and
last the small rules by theme. Nothing is left out: a point that fits nowhere still
gets a place. See `web/src/features/review` for the screen.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from factory.notes import sort_notes

MOST_DECISIONS = 8
# How a list of choices from the review starts. The screen writes it, in `picked.ts`.
CHOICES = "Please change these points."
# Codes that say something to an agent, and nothing to a person.
CODE = re.compile(r"\b(?:REQ|ADR|T)-\d+|\b[LKP]\d{1,3}\b|\b\d\d-[a-z-]+\.(?:md|yaml)")
_REQUIREMENT = re.compile(r"^(REQ-\d+), ([^:]+): (.+)$", re.DOTALL)
_TARGET = re.compile(
    r"^(?P<topic>[^:]+): (?P<target>.+?) \(measured: (?P<measured>.+)\)"
    r"(?P<assumed> Assumed: nobody said this\.)?$",
    re.DOTALL,
)
# "T-001: REQ-12, REQ-27; task, account: What is wrong"
_WHERE = re.compile(
    r"^(?P<where>(?:T-\d+: )?REQ-\d+(?:\.[a-z])?(?:, REQ-\d+(?:\.[a-z])?)*"
    r"(?:; (?P<screens>[\w ,-]+))?): (?P<what>.+)$",
    re.DOTALL,
)
_LESSONS = re.compile(r"\s*\((?:lessons? )?L\d+[^()]*\)")
_SENTENCE = re.compile(r"(?<=[.?!])\s+(?=[A-Z\"'(])")
# Two reports of one fault share at least this part of the shorter one's words.
SAME_FAULT = 0.7


@dataclass(frozen=True)
class Target:
    """One number or limit that the product has to reach."""

    topic: str
    target: str
    measured: str
    assumed: bool


@dataclass(frozen=True)
class Rule:
    """One small rule that an agent filled in."""

    text: str
    title: str
    parts: tuple[str, ...]


@dataclass(frozen=True)
class Theme:
    """Rules that belong together."""

    title: str
    about: str
    rules: tuple[Rule, ...]
    # Whether these are points that nobody decided, so a person should read them.
    undecided: bool = False


@dataclass(frozen=True)
class Fault:
    """Something that is wrong, and is still in."""

    # What the agents wrote, one entry for each report of it.
    texts: tuple[str, ...]
    title: str
    more: str
    # Whether the reviewer asked for it to be put right, so it's ticked at the start.
    open: bool
    # The screen of the prototype that shows it, or nothing if it isn't about one.
    screen: str


@dataclass(frozen=True)
class Review:
    """Everything to look at before one gate."""

    decisions: tuple[Mapping[str, Any], ...]
    targets: tuple[Target, ...]
    faults: tuple[Fault, ...]
    themes: tuple[Theme, ...]


def build(notes: Sequence[str], opened: Sequence[str], left: Sequence[str]) -> Review:
    """Sort the notes, the open points and the known faults of a run."""
    noted = sort_notes(notes)
    targets = tuple(filter(None, map(_target, noted.targets)))
    topics = {one.topic for one in targets}
    # A target that nobody said is an assumption as well. It's shown once, as a target.
    rules = [x for x in noted.assumptions if x.partition(":")[0] not in topics]
    unread = [x for x in noted.targets if _target(x) is None]
    others = [x for x in noted.others if x not in opened]
    return Review(
        decisions=noted.decisions,
        targets=targets,
        faults=tuple(_faults(opened, left)),
        themes=tuple(_themes(rules, [*others, *unread], noted.themes)),
    )


def _target(line: str) -> Target | None:
    found = _TARGET.match(line)
    if found is None:
        return None
    return Target(
        found["topic"], found["target"], found["measured"], bool(found["assumed"])
    )


def _rule(line: str) -> Rule:
    found = _REQUIREMENT.match(line)
    title, text = (found[2], found[3]) if found else ("", line)
    pieces = [piece.strip() for piece in text.split("; ") if piece.strip()]
    return Rule(line, title, tuple(map(_capital, pieces)))


def _themes(
    rules: Sequence[str], others: Sequence[str], named: Sequence[Mapping[str, Any]]
) -> Iterator[Theme]:
    """The rules under the themes that the reviewer named, and the rest after them."""
    if others:
        about = "The agents chose these because nobody had decided them."
        yield Theme("Points to check", about, tuple(map(_rule, others)), undecided=True)
    rest = list(rules)
    for theme in named:
        wanted = set(theme["requirements"])
        inside = [x for x in rest if (m := _REQUIREMENT.match(x)) and m[1] in wanted]
        rest = [x for x in rest if x not in inside]
        if inside:
            yield Theme(theme["title"], theme["about"], tuple(map(_rule, inside)))
    if rest:
        title = "Everything else" if named else "Small rules"
        yield Theme(title, "Filled in by the agents.", tuple(map(_rule, rest)))


def _faults(opened: Sequence[str], left: Sequence[str]) -> Iterator[Fault]:
    """Every fault once, however many agents reported it."""
    groups: list[tuple[bool, list[str]]] = []
    for is_open, text in [*((True, x) for x in opened), *((False, x) for x in left)]:
        same = next((g for g in groups if _same(g[1][0], text)), None)
        if same is None:
            groups.append((is_open, [text]))
        elif text not in same[1]:
            same[1].append(text)
    for is_open, texts in groups:
        first = _LESSONS.sub("", _what(texts[0]))
        title, more = _first_sentence(first)
        found = _WHERE.match(texts[0])
        screen = (found and found["screens"] or "").partition(",")[0].strip()
        yield Fault(tuple(texts), _capital(title), more, is_open, screen)


def _first_sentence(text: str) -> tuple[str, str]:
    """The first sentence and the rest. A sentence inside a quote ends nothing."""
    for end in _SENTENCE.finditer(text):
        if text[: end.start()].count('"') % 2 == 0:
            return text[: end.start()], text[end.end() :]
    return text, ""


def _capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def _what(text: str) -> str:
    found = _WHERE.match(text)
    return found["what"] if found else text


def _same(one: str, two: str) -> bool:
    """Whether two reports of the same requirements say nearly the same."""
    ids = [set(re.findall(r"REQ-\d+", text)) for text in (one, two)]
    if ids[0] != ids[1]:
        return False
    words = [
        set(re.findall(r"[a-z0-9]+", _first_sentence(_what(text))[0].lower()))
        for text in (one, two)
    ]
    shorter = min(len(words[0]), len(words[1]))
    return shorter > 0 and len(words[0] & words[1]) >= SAME_FAULT * shorter


def open_point(issue: Mapping[str, str]) -> str:
    """An issue that goes to the gate, with its plain sentence first if it has one."""
    title = issue.get("title", "").strip()
    if title and title[-1] not in ".?!":
        title += "."
    return f"{issue['where']}: {' '.join(filter(None, (title, issue['what'])))}"


def is_choices(text: str) -> bool:
    """Whether a person's words are the choices that they made in a review."""
    return text.startswith(CHOICES)


def problems(answer: Mapping[str, Any]) -> Iterator[str]:
    """What is wrong with the decisions of a form, whoever wrote it."""
    decisions = answer.get("decide") or []
    if len(decisions) > MOST_DECISIONS:
        yield (
            f"{len(decisions)} decisions are too many for a person. Keep the "
            f"{MOST_DECISIONS} that matter most. The rest is shown to them anyway."
        )
    for number, one in enumerate(decisions, 1):
        first, *others = one["choices"]
        if first["change"]:
            yield (
                f"Decision {number}: the first choice keeps everything as it is, so "
                'its "change" is empty.'
            )
        if not all(choice["change"].strip() for choice in others):
            yield (
                f'Decision {number}: every choice after the first needs a "change" '
                "that says what the agents have to do."
            )
        words = [one["title"], one["now"], one["why"]]
        words += [c[key] for c in one["choices"] for key in ("choice", "means")]
        if code := CODE.search("\n".join(words)):
            yield (
                f'Decision {number}: a person doesn\'t know what "{code[0]}" is. Say '
                "it in plain words. Codes belong in `about`."
            )


def as_notes(answer: Mapping[str, Any]) -> Iterator[str]:
    """The decisions and themes of a form, as lines that a run keeps."""
    for kind, name in (("Decision", "decide"), ("Theme", "themes")):
        for one in answer.get(name) or []:
            yield f"{kind}: {json.dumps(one, ensure_ascii=False)}"
