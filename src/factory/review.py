"""What a person looks at before a gate, sorted by how much it needs them.

First the few decisions that the reviewer picked, then the numbers, the faults, and
last the small rules by theme. Nothing is left out: a point that fits nowhere still
gets a place. See `web/src/features/review` for the screen.
"""

from __future__ import annotations

import json
import re
from collections.abc import Container, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from difflib import SequenceMatcher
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
_TASK = re.compile(r"^T-\d+: ")
# What a program writes before the Builder's own words, in `checks/builder.py`.
_REMARK = re.compile(r"^The Builder noticed this and left it as it is: (?:- )?")
_SENTENCE = re.compile(r"(?<=[.?!])\s+(?=[A-Z\"'(])")
# Some agents report that there is nothing to report.
_NOTHING = re.compile(r"\W*(?:nothing|none)(?: else| more)?\W*", re.IGNORECASE)
# Two reports of one fault share at least this many of the words that mean something,
# and this part of them. In 718 pairs from the first 20 real runs, every pair that
# does was one fault.
SAME_WORDS = 6
SAME_FAULT = 0.4
# An assumption is shown beside its target if more than this part of it is new there.
NEW_WORDS = 0.5
SMALL_WORDS = re.compile(
    r"\b[a-z]+n['’]t\b|['’](?:d|ll|m|re|s|ve)\b"
    r"|\b(?:a|an|and|are|as|at|be|but|by|for|from|has|have|if|in|into|is|it|its|no|not|of"
    r"|on|only|or|so|still|than|that|the|their|them|then|there|this|to|was|when|which|who"
    r"|will|with|you|your)\b"
)


@dataclass(frozen=True)
class Target:
    """One number or limit that the product has to reach."""

    topic: str
    target: str
    measured: str
    assumed: bool
    # What the agents assumed here, if the target doesn't say it already.
    note: str = ""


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
    # Whether these are points that no agent could settle, so a person should read them.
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
    # Whether nobody had seen it when a gate was approved the last time.
    new: bool = True


@dataclass(frozen=True)
class Review:
    """Everything to look at before one gate."""

    decisions: tuple[Mapping[str, Any], ...]
    targets: tuple[Target, ...]
    faults: tuple[Fault, ...]
    themes: tuple[Theme, ...]


def build(
    notes: Sequence[str],
    opened: Sequence[str],
    left: Sequence[str],
    seen: Container[str] = (),
) -> Review:
    """Sort the notes, the open points and the known faults of a run.

    `seen` holds the faults that a person knew when they approved the last gate.
    """
    noted = sort_notes(notes)
    targets = list(filter(None, map(_target, noted.targets)))
    # A target that nobody said is an assumption as well. It's shown once, as a target.
    rules = []
    for line in noted.assumptions:
        topic, _, text = line.partition(":")
        place = _nearest(targets, topic, text)
        if place is None:
            rules.append(line)
        else:
            targets[place] = _with_note(targets[place], text.strip())
    unread = [x for x in noted.targets if _target(x) is None]
    others = [x for x in noted.others if x not in opened]
    # A hidden test that runs again with a later task is a note too. Nobody has to act.
    waits = [x for x in opened if x in noted.others]
    asked = [x for x in opened if x not in waits]
    known = [x for x in left if not _NOTHING.fullmatch(_what(x))]
    return Review(
        decisions=noted.decisions,
        targets=tuple(targets),
        faults=tuple(_faults(asked, [*waits, *known], seen)),
        themes=tuple(_themes(rules, [*others, *unread], noted.themes)),
    )


def _target(line: str) -> Target | None:
    found = _TARGET.match(line)
    if found is None:
        return None
    return Target(
        found["topic"], found["target"], found["measured"], bool(found["assumed"])
    )


def _nearest(targets: Sequence[Target], topic: str, text: str) -> int | None:
    """The place of the assumed target with this topic that says the most of a text."""
    words = _words(text)
    alike = {
        place: len(words & _words(one.target))
        for place, one in enumerate(targets)
        if one.assumed and one.topic == topic
    }
    return max(alike, key=lambda place: alike[place], default=None)


def _with_note(target: Target, assumed: str) -> Target:
    """The target, with what the agents assumed if that says more."""
    known = f"{target.topic} {target.target} {target.measured} {target.note}"
    words = _words(assumed)
    new = words - _words(known)
    # A number that isn't there yet is never the same in other words.
    if len(new) <= NEW_WORDS * len(words) and not any(map(str.isdigit, new)):
        return target
    note = f"{_ended(target.note)} {_capital(assumed)}".strip()
    return replace(target, note=note)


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
        about = "Nobody decided these yet, or no program could check them."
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


def _faults(
    opened: Sequence[str], left: Sequence[str], seen: Container[str]
) -> Iterator[Fault]:
    """Every fault once, however many agents reported it."""
    groups: list[tuple[bool, list[str]]] = []
    for is_open, text in [*((True, x) for x in opened), *((False, x) for x in left)]:
        same = next((g for g in groups if _same(g[1][0], text)), None)
        if same is None:
            groups.append((is_open, [text]))
        elif text not in same[1]:
            same[1].append(text)
    for is_open, texts in groups:
        # What nobody has seen yet comes first, because its words become the title.
        texts.sort(key=lambda text: text in seen)
        first = _LESSONS.sub("", _what(texts[0])).replace("`", "")
        title, more = _first_sentence(first)
        found = _WHERE.match(texts[0])
        screen = (found and found["screens"] or "").partition(",")[0].strip()
        new = is_open or texts[0] not in seen
        yield Fault(tuple(texts), _capital(title), more, is_open, screen, new)


def _first_sentence(text: str) -> tuple[str, str]:
    """The first sentence and the rest. A sentence inside a quote ends nothing."""
    for end in _SENTENCE.finditer(text):
        if text[: end.start()].count('"') % 2 == 0:
            return text[: end.start()], text[end.end() :]
    return text, ""


def _ended(text: str) -> str:
    """With a full stop, unless it ends a sentence already or is empty."""
    return f"{text}." if text and text[-1] not in ".?!" else text


def _capital(text: str) -> str:
    """With a capital letter, unless it starts with the name of a file or a program."""
    first = text.partition(" ")[0].rstrip(".,:;")
    is_word = re.fullmatch(r"[a-z'’-]+", first) is not None
    return text[:1].upper() + text[1:] if is_word else text


def _what(text: str) -> str:
    """What a report says, without the codes and the fixed words at its start."""
    found = _WHERE.match(text)
    return _REMARK.sub("", found["what"] if found else _TASK.sub("", text))


def _same(one: str, two: str) -> bool:
    """Whether two reports surely tell of the same fault.

    In doubt they are two: then a person reads one fault twice, and misses none.
    """
    for ours, theirs in zip(_places(one), _places(two), strict=True):
        if ours and theirs and ours != theirs:
            return False
    first, second = _what(one), _what(two)
    heads = _listed(_first_sentence(first)[0]), _listed(_first_sentence(second)[0])
    # A short first sentence, such as "A test is missing.", says too little.
    same_head = heads[0] == heads[1] and len(heads[0]) >= SAME_WORDS
    if first == second or same_head:
        return True
    pairs = heads, (_listed(first), _listed(second))
    if _other_numbers(*heads) or any(_one_spot(*pair) for pair in pairs):
        return False
    return any(_alike(set(a), set(b)) for a, b in pairs)


def _alike(one: set[str], two: set[str]) -> bool:
    both = len(one & two)
    return both >= SAME_WORDS and both / len(one | two) >= SAME_FAULT


def _one_spot(one: Sequence[str], two: Sequence[str]) -> bool:
    """Whether only one spot differs, as in "the export fails" and "the import fails".

    Two people who report one fault choose more than one word differently.
    """
    steps = SequenceMatcher(None, one, two, autojunk=False).get_opcodes()
    return [kind for kind, *_ in steps if kind != "equal"] == ["replace"]


def _other_numbers(one: Sequence[str], two: Sequence[str]) -> bool:
    """Whether each names a number that the other doesn't, as in "step 8", "step 9"."""
    ours, theirs = ({x for x in words if x.isdigit()} for words in (one, two))
    return bool(ours - theirs and theirs - ours)


def _places(text: str) -> tuple[set[str], set[str]]:
    """The requirements and the screens that a report starts with."""
    found = _WHERE.match(text)
    if found is None:
        return set(), set()
    screens = (found["screens"] or "").split(",")
    names = {screen.strip() for screen in screens} - {""}
    return set(re.findall(r"REQ-\d+", found["where"])), names


def _listed(text: str) -> list[str]:
    """The words that mean something, in their order."""
    return re.findall(r"[a-z0-9]+", SMALL_WORDS.sub(" ", text.lower()))


def _words(text: str) -> set[str]:
    return set(_listed(text))


def open_point(issue: Mapping[str, str]) -> str:
    """An issue that goes to the gate, with its plain sentence first if it has one."""
    title = _ended(issue.get("title", "").strip())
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
