"""What every product has, whether anyone asks for it or not.

`screens.md` says how screens are built, and `situations.md` what happens when something
goes otherwise. `.factory/product-standard.md` lists the abilities themselves, such as a
way back for a forgotten password. Each point has a number, a kind, and the words that
say for which products it counts.

The Product Analyst settles the list for each new product. The brief says what kind of
product it is and which question asks what. In the requirements, every point that counts
is built, waits for later, or doesn't apply, with the reason. A gap is refused here.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from factory.documents import (
    ACCEPTS,
    ANSWERS,
    ATTACHED,
    POINT,
    PRD,
    SPOKEN,
    STANDARD,
    WRITTEN,
    Requirement,
    accepted,
    chosen,
    is_linked_page,
    own_words,
    part,
    questions_named,
    quotes,
    readable,
    requirements,
    said,
    table_rows,
    was_replaced,
)
from factory.errors import ConfigError

STANDARD_FILE = ".factory/product-standard.md"
# It goes in by itself, the person ticks it, or it is asked on its own.
KINDS = ("always", "offered", "asked")
# The word of a point that counts for every product.
EVERY = "every"
# Long enough for two sentences. A longer one is two points, or belongs in another file.
LONGEST = 300
# The copy of the list that a run keeps from its start.
IN_A_RUN = "product-standard.md"
# The parts of the brief and of the requirements that settle the list for one product.
KIND, POINTS = "Kind of product", "Standard"
ALWAYS, OFFERED, ASKED = KINDS

_AREA = re.compile(r"## \d+\. (.+)")
_NUMBER = re.compile(r"S-[1-9]\d*")
# The first cell of a table's head says what its rows are.
_WORDS, _POINTS = "Word", "No."
# The approved plan of the whole product says what kind of product it is, too.
_PLAN = "product-plan.md"
# The person was asked, and their answer didn't say it. So a suggestion counts.
_ASSUMED = re.compile(r"assumed\.?", re.IGNORECASE)
_YES_OR_NO = re.compile(r"(yes|no)\b", re.IGNORECASE)
_LATER = re.compile(r"later\b", re.IGNORECASE)
_TAKEN_OUT = re.compile(r"taken out\b", re.IGNORECASE)
_NOT_NEEDED = re.compile(r"(?:doesn['\u2019]t|does not) apply\b\W*(.*)", re.I | re.S)
# A reason is more than the word "none".
_FEWEST_WORDS = 3
# More numbers than these help nobody in one sentence.
_MOST_NAMED = 40
# As much of a cell as a message repeats.
_MOST_SHOWN = 80


@dataclass(frozen=True)
class Point:
    """One thing that a product is expected to have."""

    number: str
    kind: str
    counts_for: tuple[str, ...]
    expected: str
    proof: str
    area: str

    def counts(self, product: Collection[str]) -> bool:
        """Whether it counts for a product that these words describe."""
        return any(word == EVERY or word in product for word in self.counts_for)


@dataclass(frozen=True)
class Standard:
    """The whole list, with its areas and the words that describe a product."""

    points: tuple[Point, ...] = ()
    areas: tuple[str, ...] = ()
    # Each word that describes a product, with the words that it brings along.
    words: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    # What each word says about a product, such as "people sign in".
    means: Mapping[str, str] = field(default_factory=dict)

    def described(self, product: Collection[str]) -> frozenset[str]:
        """A product's words and what they bring along: customer companies sign in."""
        if unknown := sorted(set(product) - self.words.keys()):
            raise ValueError(f"The list has no word {unknown[0]!r} for a product.")
        found: set[str] = set()
        new = set(product)
        while new:
            found |= new
            new = {also for word in new for also in self.words[word]} - found
        return frozenset(found)

    def for_product(self, product: Collection[str]) -> tuple[Point, ...]:
        """The points that count for a product, in the order of the list."""
        words = self.described(product)
        return tuple(point for point in self.points if point.counts(words))


def read_standard(path: Path) -> Standard:
    """The list in the file. A factory without the file has none."""
    if not path.is_file():
        return Standard()
    points: list[Point] = []
    areas: list[str] = []
    words: dict[str, tuple[str, ...]] = {}
    means: dict[str, str] = {}
    table = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = _cells(line)
        if area := _AREA.fullmatch(line.strip()):
            areas.append(area[1])
        if not cells:
            table = ""
        elif not table and not cells[0].startswith("S-"):
            # The head. A table that lost its head still loses no point.
            table = cells[0]
        elif not "".join(cells).strip("-: "):
            continue
        elif table == _WORDS:
            if cells[0] in words:
                raise ConfigError(f"{path.name} has the word {cells[0]!r} twice.")
            words[cells[0]] = _listed(cells[2]) if len(cells) > 2 else ()
            means[cells[0]] = cells[1] if len(cells) > 1 else ""
        elif table == _POINTS or cells[0].startswith("S-"):
            points.append(_point(path, cells, areas, words))
    _refuse_doubles(path, points, words)
    return Standard(tuple(points), tuple(areas), words, means)


def _cells(line: str) -> list[str]:
    """The cells of a line of a table, and nothing for any other line."""
    line = line.strip()
    if not line.startswith("|"):
        return []
    inner = line[1:-1] if line.endswith("|") and len(line) > 1 else line[1:]
    return [cell.strip() for cell in inner.split("|")]


def _listed(cell: str) -> tuple[str, ...]:
    return tuple(word.strip() for word in cell.split(",") if word.strip())


def _point(
    path: Path, cells: list[str], areas: list[str], words: Mapping[str, object]
) -> Point:
    """One row of the list, refused with what is wrong with it."""
    number = cells[0]

    def wrong(what: str) -> ConfigError:
        return ConfigError(f"{path.name}: {number or 'a row'} {what}")

    if not _NUMBER.fullmatch(number):
        raise wrong("isn't a number such as S-12.")
    if len(cells) != 5:
        raise wrong(
            "needs a number, a kind, who it counts for, a sentence and a proof."
        )
    _, kind, counts, expected, proof = cells
    if not areas:
        raise wrong("stands before the first area.")
    if kind not in KINDS:
        raise wrong(f"is of the kind {kind!r}. There are: {', '.join(KINDS)}.")
    counts_for = _listed(counts)
    if not counts_for:
        raise wrong("doesn't say for which products it counts.")
    if unknown := [word for word in counts_for if word not in words]:
        raise wrong(
            f"counts for {unknown[0]!r}, which the table of words doesn't have."
        )
    if not expected or not proof:
        raise wrong(
            "needs a sentence that says what is expected, and how it is proved."
        )
    if len(expected) > LONGEST:
        raise wrong(f"is longer than {LONGEST} characters. Make two points of it.")
    return Point(number, kind, counts_for, expected, proof, areas[-1])


def _refuse_doubles(
    path: Path, points: list[Point], words: Mapping[str, tuple[str, ...]]
) -> None:
    """Nothing stands twice, and no word brings along one that isn't there."""
    numbers = [point.number for point in points]
    if twice := sorted({number for number in numbers if numbers.count(number) > 1}):
        raise ConfigError(f"{path.name} uses a number twice: {', '.join(twice)}")
    said: dict[str, str] = {}
    for point in points:
        sentence = " ".join(point.expected.casefold().split())
        if sentence in said:
            raise ConfigError(
                f"{path.name}: {said[sentence]} and {point.number} say the same."
            )
        said[sentence] = point.number
    for word, brings in words.items():
        if unknown := [also for also in brings if also not in words]:
            raise ConfigError(
                f"{path.name}: {word!r} brings along {unknown[0]!r}, "
                "which the table of words doesn't have."
            )


def built_in(standard: Standard, prd: str) -> set[str]:
    """The requirements that the list itself asks for, so that no person said them."""
    always = {point.number for point in standard.points if point.kind == ALWAYS}
    return {item.name for item in requirements(prd) if always & set(item.standard)}


def brief_problems(
    standard: Standard, brief: str, questions: int, folder: Path, name: str
) -> list[str]:
    """What the first questions for a new product leave open.

    The kind of product is asked or was said. So is every point that counts for it and
    that the person decides. What is "always" goes in without a question.
    """
    words, problems = _kind(standard, brief, name, folder, questions)
    if words is None:
        return problems
    known = {point.number: point for point in standard.points}
    counting = {point.number for point in standard.for_product(words)}
    seen: set[str] = set()
    for row in table_rows(part(readable(brief), POINTS) or ""):
        numbers = POINT.findall(row[0]) if len(row) == 2 else []
        if not numbers:
            problems.append(
                f'{name}: every row under "## {POINTS}" needs two cells: the points, '
                'such as S-12, and where they are settled, such as "Question 4".'
            )
            continue
        where = f'{name}: {", ".join(numbers)} under "## {POINTS}"'
        if not _NOT_NEEDED.match(row[1]):
            problems += _asked_or_said(where, row[1], questions, folder)
        elif why := _no_reason(where, row[1]):
            problems.append(why)
        for number in numbers:
            if why := _misplaced(number, known, counting):
                problems.append(f'{name}: "## {POINTS}" names {why}')
            seen.add(number)
    waiting = [
        point.number
        for point in standard.points
        if point.number in counting - seen and point.kind != ALWAYS
    ]
    if waiting:
        problems.append(
            f"{name}: the person decides these points of {IN_A_RUN}, and they count "
            f"for this product: {_named(waiting)}. Ask each one, or name the file that "
            f'settles it, in a row under "## {POINTS}", such as: | S-12 | Question 4 |'
        )
    return problems


def prd_problems(standard: Standard, prd: str, folder: Path) -> list[str]:
    """What the requirements of a new product leave unsettled.

    Every point that counts is met by a requirement, or has a row that says why not:
    it waits for later, doesn't apply, or the person took it out.
    """
    words, problems = _kind(standard, prd, PRD, folder, None)
    known = {point.number: point for point in standard.points}
    counting = (
        None
        if words is None
        else {point.number for point in standard.for_product(words)}
    )
    built: dict[str, str] = {}
    for item in requirements(prd):
        if any(not POINT.search(line) for line in STANDARD.findall(item.body)):
            problems.append(
                f'{item.name}: "- Standard:" needs the number of a point, such as S-13.'
            )
        points, checks = len(set(item.standard)), len(item.checks)
        if points > checks:
            problems.append(
                f"{item.name} meets {points} points of {IN_A_RUN} with {checks} "
                "checks. Each point needs a check of its own: the list's column "
                '"How it is proved" says what it covers. Or give a point its own '
                "requirement."
            )
        for number in item.standard:
            if why := _misplaced(number, known, counting):
                problems.append(f"{item.name} names {why}")
                continue
            built.setdefault(number, item.name)
            if known[number].kind == OFFERED and not _chosen(item, folder):
                problems.append(
                    f"{item.name} builds {number}, which is only offered: the person "
                    "chooses it. None of its sources is their choice. If they didn't "
                    'choose it, take the requirement out and write "Later" for '
                    f'{number} under "## {POINTS}".'
                )
    settled: set[str] = set()
    for row in table_rows(part(readable(prd), POINTS) or ""):
        numbers = POINT.findall(row[0]) if len(row) == 3 else []
        if not numbers:
            problems.append(
                f'{PRD}: every row under "## {POINTS}" needs three cells: the point, '
                "such as S-20, how it is settled, and where that comes from."
            )
            continue
        for number in numbers:
            if number in settled:
                problems.append(f'{PRD}: {number} has two rows under "## {POINTS}".')
            elif why := _misplaced(number, known, counting):
                problems.append(f'{PRD}: "## {POINTS}" names {why}')
            else:
                where = f'{PRD}: {number} under "## {POINTS}"'
                how = _row(known[number], where, row[1], row[2], folder, built)
                problems += [how] if how else []
            settled.add(number)
    if counting is None:
        return problems
    open_ = [number for number in known if number in counting - settled - set(built)]
    if open_:
        problems.append(
            f"{PRD}: these points of {IN_A_RUN} count for this product and aren't "
            f"settled: {_named(open_)}. For each one, write a requirement with the "
            f'line "- Standard: {open_[0]}", or a row under "## {POINTS}" that says '
            "why not."
        )
    return problems


def _kind(
    standard: Standard, text: str, name: str, folder: Path, questions: int | None
) -> tuple[frozenset[str] | None, list[str]]:
    """The words that describe this product, and what is wrong with their table.

    In the brief a row may name the question that asks it. The requirements need the
    words of a person. Without the table nobody knows which points count: None.
    """
    wanted = [word for word in standard.words if word != EVERY]
    rows = list(table_rows(part(readable(text), KIND) or ""))
    if not rows:
        return None, [
            f'{name} needs a table under "## {KIND}", with a row for each of: '
            f'{", ".join(wanted)}. Each row says "Yes" or "No", and where that is '
            "settled."
        ]
    problems: list[str] = []
    answers: dict[str, bool] = {}
    for row in rows:
        word = row[0].casefold()
        if len(row) != 3 or word not in wanted:
            problems.append(
                f'{name}: every row under "## {KIND}" needs three cells, and starts '
                f'with one of: {", ".join(wanted)}. "{row[0]}" doesn\'t fit.'
            )
            continue
        where = f'{name}: "{word}" under "## {KIND}"'
        said_so = _YES_OR_NO.match(row[1])
        if word in answers:
            problems.append(f"{where} has two rows.")
        elif not said_so:
            problems.append(f'{where} must start with "Yes" or "No".')
        else:
            answers[word] = said_so[1].casefold() == "yes"
        if questions is None:
            why = _unasked(where, folder, row[2])
            why = _proof(where, folder, row[2]) if why is None else why
            problems += [why] if why else []
        else:
            problems += _asked_or_said(where, row[2], questions, folder)
    if missing := [word for word in wanted if word not in answers]:
        problems.append(
            f'{name}: "## {KIND}" needs a row with "Yes" or "No" for: '
            + "; ".join(f"{word} ({standard.means[word]})" for word in missing)
            + "."
        )
    for word, yes in answers.items():
        for also in standard.words[word]:
            if yes and answers.get(also) is False:
                problems.append(
                    f'{name}: "{word}" is "Yes" under "## {KIND}", so "{also}" '
                    f'can\'t be "No": in such a product, {standard.means[also]}.'
                )
    return frozenset(word for word, yes in answers.items() if yes), problems


def _row(
    point: Point,
    where: str,
    how: str,
    source: str,
    folder: Path,
    built: Mapping[str, str],
) -> str:
    """What is wrong with a point that is settled without a requirement, if anything."""
    waits, taken_out = _LATER.match(how), _TAKEN_OUT.match(how)
    not_needed = _NOT_NEEDED.match(how)
    if point.number in built and (waits or taken_out or not_needed):
        return (
            f'{where} says "{how}", but {built[point.number]} builds it. Only one '
            "can be true."
        )
    if not_needed:
        return _no_reason(where, how)
    if taken_out:
        # Only the person can take out what belongs to every product.
        return _proof(where, folder, source, own=True)
    built_itself = (
        f'Write a requirement with the line "- Standard: {point.number}", or '
        '"Doesn\'t apply:" and the reason.'
    )
    if waits and point.kind == ALWAYS:
        return (
            f"{where} can't wait for later: it belongs to every product like this "
            f'one. {built_itself} Only the person can take it out: "Taken out", with '
            "their own words."
        )
    if waits:
        missing = _proof(where, folder, source, anywhere=True)
        return f"{missing} If nobody was asked, ask now." if missing else ""
    if point.kind == ALWAYS:
        return f"{where} isn't a question for the person. {built_itself}"
    if point.kind == OFFERED:
        return (
            f"{where} is offered to the person. If they chose it, write a "
            f'requirement with the line "- Standard: {point.number}" and their words '
            'as its source. Otherwise write "Later".'
        )
    if not how.strip():
        return f"{where} needs what was decided."
    unasked = _unasked(where, folder, source)
    if unasked is not None:
        return unasked
    missing = _proof(where, folder, source)
    return f"{missing} If nobody was asked, ask now." if missing else ""


def assumed(standard: Standard, prd: str) -> list[str]:
    """What the requirements take for granted about the list, for the person to check.

    The person was asked and their answer didn't say it, so a suggestion counts.
    """
    text = readable(prd)
    lines = [
        f"{KIND}: {standard.means[row[0].casefold()]}: {row[1]}"
        for row in table_rows(part(text, KIND) or "")
        if len(row) == 3
        and row[0].casefold() in standard.means
        and _ASSUMED.fullmatch(row[2].strip())
    ]
    asked = {one.number: one.expected for one in standard.points if one.kind == ASKED}
    for row in table_rows(part(text, POINTS) or ""):
        if len(row) == 3 and _ASSUMED.fullmatch(row[2].strip()):
            lines += [
                f"{asked[number].partition('?')[0]}? {row[1]}"
                for number in POINT.findall(row[0])
                if number in asked
            ]
    return lines


def _unasked(where: str, folder: Path, cell: str) -> str | None:
    """For a cell that says "Assumed": what is wrong with that. None for other cells."""
    if not _ASSUMED.fullmatch(cell.strip()):
        return None
    if (folder / ANSWERS).is_file():
        return ""
    return (
        f'{where} says "Assumed", but the person wasn\'t asked anything. Ask, or name '
        "the file and the exact words that say it."
    )


def _chosen(item: Requirement, folder: Path) -> bool:
    """Whether a person asked for this, or picked it when it was offered."""
    for name, words in item.sources:
        path = folder / name
        if name != ANSWERS or not path.is_file():
            # The other checks of a source look at every other file.
            return True
        if chosen(words, path.read_text(encoding="utf-8")):
            return True
    return False


def _misplaced(
    number: str, known: Mapping[str, Point], counting: Collection[str] | None
) -> str:
    """Why a point can't be named for this product, or nothing when it can."""
    if number not in known:
        return f"{number}, which {IN_A_RUN} doesn't have."
    if counting is not None and number not in counting:
        return (
            f"{number}, which counts only for a product that is: "
            f'{", ".join(known[number].counts_for)}. "## {KIND}" says "No" to that.'
        )
    return ""


def _no_reason(where: str, how: str) -> str:
    found = _NOT_NEEDED.match(how)
    if found and len(found[1].split()) >= _FEWEST_WORDS:
        return ""
    return (
        f'{where}: "Doesn\'t apply" needs the reason, such as "Doesn\'t apply: '
        'people sign in with a phone number, so there is no email address".'
    )


def _asked_or_said(where: str, cell: str, questions: int, folder: Path) -> list[str]:
    """A cell of the brief names the questions that ask it, or the words that say it."""
    named = questions_named(cell)
    if not named:
        missing = _proof(where, folder, cell, anywhere=True)
        other = (
            'Or name the question by its number, such as "Question 3" or "Questions '
            '1 and 2", also when another table names it already.'
        )
        return [f"{missing} {other}"] * bool(missing)
    return [
        f"{where} names question {number}, which isn't there."
        for number in named
        if not 1 <= number <= questions
    ]


def _proof(
    where: str, folder: Path, cell: str, *, own: bool = False, anywhere: bool = False
) -> str:
    """Why a cell such as `00-answers.md, "exact words"` proves nothing, if so.

    The words stand in a file in which the person speaks. In the answers they are the
    person's own, or a suggestion that the person accepted. With `own`, only their own
    words count. With `anywhere`, the words of a question count too: it was asked.
    """
    found = quotes("Source", f"- Source: {cell.strip()}")
    if not found:
        shown = " ".join(cell.split())
        shown = shown if len(shown) <= _MOST_SHOWN else f"{shown[:_MOST_SHOWN]}..."
        return (
            f'{where} says "{shown}". It needs a file and the exact words, such as: '
            '00-answers.md, "exact words".'
        )
    name, words = found[0]
    path = folder / name
    attached = ATTACHED.fullmatch(name)
    known = SPOKEN.fullmatch(name) or attached or name == _PLAN
    if not known or not path.is_file() or is_linked_page(path):
        return f"{where} names {name}, which isn't a file in which the person says it."
    if attached and path.suffix not in WRITTEN:
        # A picture or a PDF. The Spec Critic reads it and judges what it says.
        return ""
    text = path.read_text(encoding="utf-8")
    if not said(words, text):
        return f'{where}: "{words}" isn\'t in {name}. Copy the words exactly.'
    if name != ANSWERS or anywhere:
        return ""
    only_accepts = ACCEPTS.fullmatch(words.strip(" ."))
    if own and (not said(words, own_words(text)) or only_accepts):
        return f"{where}: \"{words}\" isn't in the person's own answer."
    if was_replaced(words, text):
        return (
            f'{where}: "{words}" is from your own suggestion, but the person '
            "answered that question in their own words."
        )
    if not own and not accepted(words, text):
        return (
            f'{where}: "{words}" stands in a question of {name}, but the person '
            "didn't say or choose it."
        )
    return ""


def _named(numbers: list[str]) -> str:
    """Numbers in one sentence. Beyond a screenful, how many more there are."""
    more = len(numbers) - _MOST_NAMED
    listed = ", ".join(numbers[:_MOST_NAMED])
    return f"{listed} and {more} more" if more > 0 else listed
