"""What a person looks at before a gate, sorted by how much it needs them.

First the few decisions that the reviewer picked, then the numbers, the faults, and
last the small rules by theme. Nothing is left out: a point that fits nowhere still
gets a place. See `web/src/features/review` for the screen.
"""

from __future__ import annotations

import json
import re
from collections.abc import Container, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from difflib import SequenceMatcher
from typing import Any

from factory.notes import Report, read_report, sort_notes

MOST_DECISIONS = 8
# How a list of choices from the review starts, and what stands before a person's own
# words in it. The screen writes both, in `picked.ts`.
CHOICES = "Please change these points."
OWN_WORDS = "In my own words:"
# Codes that say something to an agent, and nothing to a person.
CODE = re.compile(r"\b(?:REQ|ADR|T|S)-\d+|\b[LKP]\d{1,3}\b|\b\d\d-[a-z-]+\.(?:md|yaml)")
_REQUIREMENT = re.compile(r"^(REQ-\d+), ([^:]+): (.+)$", re.DOTALL)
_TARGET = re.compile(
    r"^(?P<topic>[^:]+): (?P<target>.+?) \(measured: (?P<measured>.+)\)"
    r"(?P<assumed> Assumed: nobody said this\.)?$",
    re.DOTALL,
)
_LESSONS = re.compile(r"\s*\((?:lessons? )?L\d+[^()]*\)")
_SENTENCE = re.compile(r"(?<=[.?!])\s+(?=[A-Z\"'(])")
# Two reports of one fault share at least this many of the words that mean something,
# and this part of them. 71 reports of the first 20 real runs became 50 faults with
# it, and every report that was joined to another told of the same fault.
SAME_WORDS = 6
SAME_FAULT = 0.4
# Without it, "is shown" and "isn't shown" would be the same.
NOT = re.compile(r"\b(?:[a-z]+n['’]t|cannot|never|no|nobody|not|nothing|without)\b")
SMALL_WORDS = re.compile(
    r"['’](?:d|ll|m|re|s|ve)\b"
    r"|\b(?:a|an|and|are|as|at|be|but|by|for|from|has|have|if|in|into|is|it|its|of|on"
    r"|only|or|so|still|than|that|the|their|them|then|there|this|to|was|when|which|who"
    r"|will|with|you|your)\b"
)


@dataclass(frozen=True)
class Target:
    """One number or limit that the product has to reach."""

    topic: str
    target: str
    measured: str
    assumed: bool
    # What the agents assumed here, unless the target says the same word for word.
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
    # The sentences that only the other reports have. A person sees them at once, so
    # two faults that look alike to a program don't hide each other.
    also: tuple[str, ...]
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
    more: dict[int, dict[str, None]] = {}
    there = {(one.topic, _bare(one.target)) for one in targets}
    for line in dict.fromkeys(noted.assumptions):
        topic, _, text = line.partition(":")
        place = _nearest(targets, topic, text)
        if place is None:
            rules.append(line)
        elif (topic, _bare(text)) not in there:
            more.setdefault(place, {})[_ended(_capital(text.strip()))] = None
    for place, sentences in more.items():
        targets[place] = replace(targets[place], note=" ".join(sentences))
    unread = [x for x in noted.targets if _target(x) is None]
    others = [x for x in noted.others if x not in opened]
    # A hidden test that runs again with a later task is a note too. Nobody has to act.
    waits = [x for x in opened if x in noted.others]
    asked = [x for x in opened if x not in waits]
    return Review(
        decisions=noted.decisions,
        targets=tuple(targets),
        faults=tuple(_faults(asked, [*waits, *left], seen)),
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
        if not is_open:
            # What nobody has seen yet comes first, because its words become the title.
            texts.sort(key=lambda text: text in seen)
        (title, more), *others = map(_told, texts)
        # Only the sentences that aren't there yet, so a difference is easy to see.
        shown, also = {title, *_sentences(more)}, []
        for head, rest in others:
            new = [x for x in (head, *_sentences(rest)) if x not in shown]
            shown.update(new)
            also.append(" ".join(new))
        yield Fault(
            texts=tuple(texts),
            title=title,
            more=more,
            also=tuple(filter(None, also)),
            open=is_open,
            screen=next(iter(read_report(texts[0]).screens), ""),
            new=is_open or texts[0] not in seen,
        )


def _told(text: str) -> tuple[str, str]:
    """A report for a person: what is wrong, and the rest of it."""
    title, more = _first_sentence(
        _LESSONS.sub("", read_report(text).says).replace("`", "")
    )
    return _capital(title), more


def _first_sentence(text: str) -> tuple[str, str]:
    """The first sentence and the rest. A sentence inside a quote ends nothing."""
    for end in _SENTENCE.finditer(text):
        if text[: end.start()].count('"') % 2 == 0:
            return text[: end.start()], text[end.end() :]
    return text, ""


def _sentences(text: str) -> Iterator[str]:
    while text:
        sentence, text = _first_sentence(text)
        yield sentence


def _bare(text: str) -> str:
    return text.strip().removesuffix(".").lower()


def _ended(text: str) -> str:
    """With a full stop, unless it ends a sentence already or is empty."""
    return f"{text}." if text and text[-1] not in ".?!" else text


def _capital(text: str) -> str:
    """With a capital letter, unless it starts with the name of a file or a program."""
    first = text.partition(" ")[0].rstrip(".,:;")
    is_word = re.fullmatch(r"[a-z'’-]+", first) is not None
    return text[:1].upper() + text[1:] if is_word else text


def _same(one: str, two: str) -> bool:
    """Whether two reports surely tell of the same fault.

    In doubt they are two: then a person reads one fault twice, and misses none.
    """
    first, second = read_report(one), read_report(two)
    # The same words about the same place, however few they are.
    if first == second:
        return True
    places = zip(_places(first), _places(second), strict=True)
    if any(ours and theirs and ours != theirs for ours, theirs in places):
        return False
    heads = _head(first), _head(second)
    pairs = heads, (_listed(first.says), _listed(second.says))
    if any(_other_numbers(*pair) for pair in pairs) or _opposite(*heads):
        return False
    # A short first sentence, such as "A test is missing.", says too little.
    if heads[0] == heads[1] and len(heads[0]) >= SAME_WORDS:
        return True
    if any(_one_spot(*pair) for pair in pairs):
        return False
    return any(_alike(set(a), set(b)) for a, b in pairs)


def _head(report: Report) -> list[str]:
    return _listed(_first_sentence(report.says)[0])


def _alike(one: set[str], two: set[str]) -> bool:
    both = len(one & two)
    return both >= SAME_WORDS and both / len(one | two) >= SAME_FAULT


def _one_spot(one: Sequence[str], two: Sequence[str]) -> bool:
    """Whether only one spot differs, as in "the export fails" and "the import fails".

    Two people who report one fault choose more than one word differently.
    """
    steps = SequenceMatcher(None, one, two, autojunk=False).get_opcodes()
    return sum(kind != "equal" for kind, *_ in steps) == 1


def _other_numbers(one: Sequence[str], two: Sequence[str]) -> bool:
    """Whether each names a number that the other doesn't, as in "step 8", "step 9"."""
    ours, theirs = _numbers(one), _numbers(two)
    return bool(ours - theirs and theirs - ours)


def _opposite(one: Container[str], two: Container[str]) -> bool:
    """Whether only one of them says "not"."""
    return ("not" in one) != ("not" in two)


def _numbers(words: Iterable[str]) -> set[str]:
    """The words with a digit, such as "8", "2s" and "24h"."""
    return {word for word in words if any(map(str.isdigit, word))}


def _places(report: Report) -> tuple[set[str], set[str]]:
    """The requirements, without the letter of a single check, and the screens."""
    numbers = {one.partition(".")[0] for one in report.requirements}
    return numbers, set(report.screens)


def _listed(text: str) -> list[str]:
    """The words that mean something, in their order. Every "not" is one of them."""
    plain = SMALL_WORDS.sub(" ", NOT.sub(" not ", text.lower()))
    # "0.5" and "1,000" are one number each.
    return re.findall(r"[a-z0-9]+(?:[.,]\d+[a-z]*)*", plain)


def _words(text: str) -> set[str]:
    return set(_listed(text))


def open_point(issue: Mapping[str, str]) -> str:
    """An issue that goes to the gate, with its plain sentence first if it has one."""
    title = _ended(issue.get("title", "").strip())
    return f"{issue['where']}: {' '.join(filter(None, (title, issue['what'])))}"


def beyond_choices(text: str) -> str:
    """What a person wrote themselves when they sent work back.

    What somebody chose in a review is a decision about this app. Nothing in it is a
    mistake that an agent could learn from.
    """
    if not text.startswith(CHOICES):
        return text
    said = text.partition(OWN_WORDS)[2]
    return said.partition("\n\nThis is decided, ")[0].strip()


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
