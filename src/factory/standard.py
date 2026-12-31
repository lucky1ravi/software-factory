"""What every product has, whether anyone asks for it or not.

`screens.md` says how screens are built, and `situations.md` what happens when something
goes otherwise. `.factory/product-standard.md` lists the abilities themselves, such as a
way back for a forgotten password. Each point has a number, a kind, and the words that
say for which products it counts.

The Product Analyst settles the list for each new product. The brief says what kind of
product it is and which question asks what. In the requirements, every point that counts
is built, waits for later, or doesn't apply, with the reason. A gap is refused here.

The Product Planner settles it once for a product that is built in modules: its plan
gives every point to one module, and a module's own run settles only that share. For an
app that exists, the same table says what the app has and what it lacks.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from factory.documents import (
    ACCEPTS,
    ANSWERS,
    ATTACHED,
    POINT,
    PRD,
    REQUEST,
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
    standard: Standard,
    brief: str,
    questions: int,
    folder: Path,
    name: str,
    share: Collection[str] | None = None,
) -> list[str]:
    """What the first questions for a new product leave open.

    The kind of product is asked or was said. So is every point that counts for it and
    that the person decides. What is "always" goes in without a question. With a
    `share`, the run builds one module of a planned product, and only these points
    are its own.
    """
    words, problems = _kind(standard, brief, name, folder, questions)
    if words is None:
        return problems
    known = {point.number: point for point in standard.points}
    counting = {point.number for point in standard.for_product(words)}
    must = counting if share is None else set(share)
    counting |= must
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
        if point.number in must - seen and point.kind != ALWAYS
    ]
    if waiting:
        problems.append(
            f"{name}: the person decides these points of {IN_A_RUN}, and they "
            f"{_why_these(share)}: {_named(waiting)}. Ask each one, or name the file "
            f'that settles it, in a row under "## {POINTS}", such as: '
            "| S-12 | Question 4 |"
        )
    return problems


def prd_problems(
    standard: Standard,
    prd: str,
    folder: Path,
    share: Collection[str] | None = None,
) -> list[str]:
    """What the requirements of a new product leave unsettled.

    Every point that counts is met by a requirement, or has a row that says why not:
    it waits for later, doesn't apply, or the person took it out. With a `share`, the
    run builds one module of a planned product, and only these points must be settled.
    """
    words, problems = _kind(standard, prd, PRD, folder, None)
    known = {point.number: point for point in standard.points}
    counting = (
        None
        if words is None
        else {point.number for point in standard.for_product(words)}
    )
    must: set[str] = set()
    if counting is not None:
        must = counting if share is None else set(share)
        counting = counting | must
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
    open_ = [number for number in known if number in must - settled - set(built)]
    if open_:
        problems.append(
            f"{PRD}: these points of {IN_A_RUN} {_why_these(share)} and aren't "
            f"settled: {_named(open_)}. For each one, write a requirement with the "
            f'line "- Standard: {open_[0]}", or a row under "## {POINTS}" that says '
            "why not."
        )
    return problems


def _kind(
    standard: Standard,
    text: str,
    name: str,
    folder: Path,
    questions: int | None,
    *,
    may_assume: bool = False,
) -> tuple[frozenset[str] | None, list[str]]:
    """The words that describe this product, and what is wrong with their table.

    In the brief a row may name the question that asks it. The requirements need the
    words of a person. Without the table nobody knows which points count: None.
    The plan of a whole product `may_assume` what nobody said: its author asks only
    what changes the cut, and the person reads these rows before they approve.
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
        yes = said_so[1].casefold() == "yes" if said_so else None
        planned = _as_planned(where, word, yes, row[2], folder)
        if planned is not None:
            problems += [planned] if planned else []
        elif may_assume and _ASSUMED.fullmatch(row[2].strip()):
            pass
        elif questions is None:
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


# The plan of a whole product. It settles the list once: every point that counts gets
# one home. A module brings it, the app that exists has it already, or a reason says
# why nothing does.
_BRINGS = re.compile(r"(?:missing\b\W*)?(M\d+)\b", re.IGNORECASE)
_MISSING = re.compile(r"missing\b", re.IGNORECASE)
_HAS = re.compile(r"has it\b", re.IGNORECASE)
# What an app answers now to a point that asks a question, such as "Today: email only".
_TODAY = re.compile(r"today\b\W*(.*)", re.I | re.S)
_OWN_WAY = re.compile(r"its own way\b\W*(.*)", re.I | re.S)
_CANT_TELL = re.compile(r"can(?:['\u2019]t|not| not) tell\b\W*(.*)", re.I | re.S)
# What finished work on the app did. With the code map, it shows what an app has.
_EARLIER_WORK = "earlier-work.md"
_HOMES = (
    'a module such as M2, "Has it", "Today:", "Missing: M2", "Its own way:", '
    '"Can\'t tell:", "Later", "Doesn\'t apply:" or "Taken out"'
)


def plan_rows(plan: str) -> list[list[str]] | None:
    """The rows under "Standard" in the plan of a whole product. None without that part.

    A report on an app has a small table for each area. So every table counts, and the
    line before a line of dashes is a table's head.
    """
    text = part(readable(plan), POINTS)
    if text is None:
        return None
    lines = [_cells(line) for line in text.splitlines() if line.strip().startswith("|")]
    ruled = [not "".join(cells).strip("-: ") for cells in lines]
    return [
        cells
        for at, cells in enumerate(lines)
        if not ruled[at] and not (at + 1 < len(lines) and ruled[at + 1])
    ]


def homes(plan: str) -> dict[str, str] | None:
    """The module that a plan gives each point to. Empty where no module brings it.

    None when the plan settles no list, as every plan from before the list.
    """
    rows = plan_rows(plan)
    if rows is None:
        return None
    found: dict[str, str] = {}
    for cells in rows:
        brings = _BRINGS.match(cells[1]) if len(cells) > 1 else None
        for number in POINT.findall(cells[0]):
            found.setdefault(number, brings[1].upper() if brings else "")
    return found


def module_of(request: str, apps: Collection[str] = ()) -> str:
    """The module that a run builds, from the title of its request. Empty if none.

    A module's request begins with the app's name and the module's number, such as
    "Bench Tracker M3: candidates", or with the number alone. `milestones.py` and the
    list of modules on the screen know a module's run by the same rule.
    """
    title = request.split("\n", 1)[0].lstrip("# ").strip()
    for app in sorted(apps, key=len, reverse=True):
        if found := re.match(rf"{re.escape(app)}\s+(M\d+)\b", title, re.IGNORECASE):
            return found[1].upper()
    found = re.match(r"(M\d+)\b", title, re.IGNORECASE)
    return found[1].upper() if found else ""


def share_of(folder: Path, apps: Collection[str] = ()) -> frozenset[str] | None:
    """The points that count in this run because an approved plan says so.

    The plan of a whole product gives every point to one module. A run that builds one
    of its modules settles that module's share and nothing else, whether the app
    exists or not. None for every other run: a new product settles the whole list, and
    a change to an app nothing.
    """
    plan, request = folder / _PLAN, folder / REQUEST
    if not plan.is_file() or not request.is_file():
        return None
    return share_in(
        plan.read_text(encoding="utf-8"), request.read_text(encoding="utf-8"), apps
    )


def share_in(
    plan: str, request: str, apps: Collection[str] = ()
) -> frozenset[str] | None:
    """The same from the text of the plan and of the request, for the screens.

    None when the plan settles no list, or when the request is none of its modules.
    """
    given, module = homes(plan), module_of(request, apps)
    if given is None or not module:
        return None
    return frozenset(number for number, home in given.items() if home == module)


def plan_problems(
    standard: Standard,
    plan: str,
    modules: Mapping[str, Mapping[str, Any]],
    folder: Path,
    name: str,
    listed: str,
) -> list[str]:
    """What the plan of a whole product leaves unsettled about the list.

    `name` is the plan's file, and `listed` the file with its `modules`. Every point
    that counts has one home, and each module lists the points that it brings.
    """
    words, problems = _kind(standard, plan, name, folder, None, may_assume=True)
    rows = plan_rows(plan)
    if not rows:
        problems.append(
            f'{name} needs a table under "## {POINTS}": a row for every point of '
            f"{IN_A_RUN} that counts for this product, with the module that brings it, "
            "or why none does."
        )
    if words is None or not rows:
        return problems
    known = {point.number: point for point in standard.points}
    counting = {point.number for point in standard.for_product(words)}
    given: dict[str, set[str]] = {}
    seen: set[str] = set()
    for cells in rows:
        numbers = POINT.findall(cells[0])
        if not numbers or len(cells) < 2:
            problems.append(
                f'{name}: every row under "## {POINTS}" starts with a point, such as '
                "S-13, and then says where it is settled."
            )
            continue
        for number in numbers:
            where = f'{name}: {number} under "## {POINTS}"'
            if number in seen:
                problems.append(f"{where} has two rows.")
            elif why := _misplaced(number, known, counting):
                problems.append(f'{name}: "## {POINTS}" names {why}')
            else:
                proof = cells[2] if len(cells) > 2 else ""
                why, module = _home(known[number], where, cells[1], proof, folder)
                if module and module not in modules:
                    why = f"{where} names {module}, which isn't a module in {listed}."
                elif module:
                    given.setdefault(module, set()).add(number)
                problems += [why] if why else []
            seen.add(number)
    if open_ := [number for number in known if number in counting - seen]:
        problems.append(
            f"{name}: these points of {IN_A_RUN} count for this product and have no "
            f'row under "## {POINTS}": {_named(open_)}. Give each one to a module, or '
            "say why no module brings it."
        )
    for module, entry in modules.items():
        problems += _share(str(module), entry, given, known, name, listed)
    return problems


def _home(
    point: Point, where: str, how: str, proof: str, folder: Path
) -> tuple[str, str]:
    """What is wrong with the home of a point, if anything, and the module named."""
    if brings := _BRINGS.match(how):
        return "", brings[1].upper()
    wrong = ""
    if _MISSING.match(how):
        wrong = (
            f'{where} says "Missing" and names no module. Name the module that adds '
            'it, such as "Missing: M4", so that it can be sent as a request.'
        )
    elif _HAS.match(how):
        wrong = _shown(where, folder, proof)
    elif today := _TODAY.match(how):
        wrong = _shown(where, folder, proof)
        if not today[1].strip():
            wrong = (
                f'{where}: "Today" needs the answer that the app gives now, such as '
                '"Today: email only".'
            )
    elif own := _OWN_WAY.match(how):
        wrong = _shown(where, folder, proof)
        if len(own[1].split()) < _FEWEST_WORDS:
            wrong = (
                f'{where}: "Its own way" needs what the app does instead, such as '
                '"Its own way: people sign in with the account of their company".'
            )
    elif unknown := _CANT_TELL.match(how):
        if len(unknown[1].split()) < _FEWEST_WORDS:
            wrong = (
                f'{where}: "Can\'t tell" needs what somebody would have to look at, '
                "such as \"Can't tell: the map doesn't say how a session ends\"."
            )
    elif _NOT_NEEDED.match(how):
        wrong = _no_reason(where, how)
    elif _TAKEN_OUT.match(how):
        # Only the person can take out what belongs to every product.
        wrong = _proof(where, folder, proof, own=True)
    elif not _LATER.match(how):
        shown = " ".join(how.split())
        shown = shown if len(shown) <= _MOST_SHOWN else f"{shown[:_MOST_SHOWN]}..."
        wrong = f'{where} says "{shown}". It needs one of: {_HOMES}.'
    elif point.kind == ALWAYS:
        wrong = (
            f"{where} can't wait for later: it belongs to every product like this "
            'one. Give it to a module. Only the person can take it out: "Taken out", '
            "with the file and their own words in the third cell."
        )
    return wrong, ""


def _shown(where: str, folder: Path, cell: str) -> str:
    """Why a cell such as `code-map.md, "exact words"` shows nothing, if so.

    What an app has is shown by its map, by what finished work did, or by a person's
    own words. A guess is no proof, so the words are looked up.
    """
    found = quotes("Source", f"- Source: {cell.strip()}")
    if not found:
        return (
            f"{where} needs the file and the exact words that show it, in the third "
            'cell, such as: code-map.md, "exact words". If nothing shows it, write '
            '"Can\'t tell:" and what somebody would have to look at.'
        )
    name, words = found[0]
    path = folder / name
    attached = ATTACHED.fullmatch(name)
    known = SPOKEN.fullmatch(name) or attached or name == _EARLIER_WORK
    if not known or not path.is_file() or is_linked_page(path):
        return f"{where} names {name}, which isn't a file that shows what the app has."
    if attached and path.suffix not in WRITTEN:
        return ""
    if not said(words, path.read_text(encoding="utf-8")):
        return f'{where}: "{words}" isn\'t in {name}. Copy the words exactly.'
    return ""


def _share(
    module: str,
    entry: Mapping[str, Any],
    given: Mapping[str, Collection[str]],
    known: Mapping[str, Point],
    name: str,
    listed: str,
) -> list[str]:
    """Where a module's own list of points and the plan's table say different things."""
    named = entry.get("standard") or []
    if not isinstance(named, list) or any(str(one) not in known for one in named):
        return [
            f"{listed}: {module} needs a list of points of {IN_A_RUN} under "
            '"standard", such as [S-13, S-14], or no such line.'
        ]
    wanted, has = set(given.get(module, ())), {str(one) for one in named}
    table = f'the table under "## {POINTS}" in {name}'
    problems = []
    if lacks := [number for number in known if number in wanted - has]:
        problems.append(
            f'{listed}: {module} must list {_named(lacks)} under "standard", because '
            f"{table} gives them to it."
        )
    if extra := [number for number in known if number in has - wanted]:
        problems.append(
            f'{listed}: {module} lists {_named(extra)} under "standard", but {table} '
            "doesn't give them to it."
        )
    return problems


def _as_planned(
    where: str, word: str, yes: bool | None, cell: str, folder: Path
) -> str | None:
    """For a cell that names only the approved plan: what is wrong with that, if so.

    A module takes the kind of product from the plan of the whole product, which a
    person approved. None for any other cell.
    """
    if cell.strip() != _PLAN:
        return None
    path = folder / _PLAN
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    planned = {
        row[0].casefold(): found[1].casefold() == "yes"
        for row in table_rows(part(readable(text), KIND) or "")
        if len(row) > 1 and (found := _YES_OR_NO.match(row[1]))
    }
    if word not in planned:
        return (
            f'{where} names {_PLAN}, which has no row for "{word}" under "## {KIND}". '
            "Name the file and the exact words that say it."
        )
    if yes is not None and planned[word] != yes:
        return (
            f"{where} says otherwise than the approved plan. The plan decides which "
            "module brings what, so keep its word. If the person wants it otherwise "
            "now, say in your summary that the plan needs another look."
        )
    return ""


def _why_these(share: Collection[str] | None) -> str:
    """Why a run has to settle the points that a message names."""
    if share is None:
        return "count for this product"
    return f"are this module's share in {_PLAN}"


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


# From here on: how the list stands for one product, for the person at the first gate.
# They read words, so no number of a point leaves this part. Nothing above uses it.

# How a point stands: a requirement builds it, the person decided it, it waits, it
# doesn't apply, the person took it out, or nobody dealt with it.
BUILT, DECIDED, WAITS, UNFIT, OUT, OPEN = (
    "built",
    "decided",
    "later",
    "unfit",
    "out",
    "open",
)
# Where an issue of the reviewer can be, besides a requirement and a row of the list.
_HEADINGS = (
    "Goal",
    "Users",
    KIND,
    "Targets",
    "Assumptions",
    "Requirements",
    POINTS,
    "Scope",
    "Out of scope",
    "Later",
)
_REQUIREMENT = re.compile(r"REQ-\d+(?:\.[a-z])?")
_SENTENCE_END = re.compile(r"(?<=[.?!])\s+(?=[A-Z\"'(])")
_BULLET = re.compile(r"\s*(?:[-*]|\d+\.) ")


@dataclass(frozen=True)
class Stand:
    """How one point stands for one product, or one thing said about the product."""

    # Its number, or the word of a row that describes the product.
    number: str
    # What it is, in a few words and in full.
    name: str
    expected: str
    area: str
    state: str
    # The decision, the reason why not, or the requirements that build it.
    words: str = ""
    # Nobody said it, so a suggestion counts.
    assumed: bool = False
    # Why the reviewer doesn't believe it, if they don't.
    doubt: str = ""


@dataclass(frozen=True)
class Standing:
    """How the whole list stands for one product."""

    points: tuple[Stand, ...]
    # What is said about the product itself, which decides the points that count.
    product: tuple[Stand, ...] = ()


def short_name(expected: str) -> str:
    """What a point expects in a few of its own words: its question or first clause."""
    text = expected.replace("the person's own", "your own")
    asks = "?" in text
    first = (
        text.partition("?")[0]
        if asks
        else _SENTENCE_END.split(text, maxsplit=1)[0].rstrip(".")
    )
    head, colon, _ = first.partition(": ")
    if colon and len(head.split()) > 2:
        first = head
    head, such, examples = first.partition(", such as ")
    # Examples in the middle of a sentence belong to it.
    if such and (asks or ", " not in examples):
        first = head
    return f"{first}?" if asks else first


def standing(
    standard: Standard,
    prd: str,
    review: str = "",
    share: Collection[str] | None = None,
) -> Standing | None:
    """How each point that counts stands in these requirements.

    Nothing for requirements that don't say what kind of product it is: a change to
    an existing app, or a product from before the list. `review` is the newest review
    of the requirements. A row that it calls untrue is doubted. With a `share`, the
    run builds one module of a planned product: only these points are its own, and
    what else of the list it names itself. The plan gave the others to other modules.
    """
    text = readable(prd)
    kind = {
        row[0].casefold(): row
        for row in table_rows(part(text, KIND) or "")
        if len(row) == 3 and row[0].casefold() in standard.words
    }
    kind.pop(EVERY, None)
    if not kind:
        return None
    doubts = _doubts(review)
    product = tuple(
        Stand(
            word,
            standard.means.get(word, word),
            "",
            "",
            DECIDED,
            row[1].strip(),
            _ASSUMED.fullmatch(row[2].strip()) is not None,
            doubts.get(word, ""),
        )
        for word, row in kind.items()
    )
    yes = {
        word
        for word, row in kind.items()
        if (said_so := _YES_OR_NO.match(row[1])) and said_so[1].casefold() == "yes"
    }
    built: dict[str, list[str]] = {}
    for item in requirements(prd):
        for number in item.standard:
            if item.title not in built.setdefault(number, []):
                built[number].append(item.title)
    rows = {
        number: row
        for row in table_rows(part(text, POINTS) or "")
        if len(row) == 3
        for number in POINT.findall(row[0])
    }
    points = []
    for point in standard.for_product(yes):
        named = point.number in built or point.number in rows
        if share is not None and point.number not in share and not named:
            continue
        state, words, assumed_ = OPEN, "", False
        if point.number in built:
            state, words = BUILT, ", ".join(built[point.number])
        elif point.number in rows:
            _, how, source = rows[point.number]
            state, words = _how(how)
            assumed_ = _ASSUMED.fullmatch(source.strip()) is not None
        points.append(
            Stand(
                point.number,
                short_name(point.expected),
                point.expected.replace("the person's own", "your own"),
                point.area,
                state,
                words,
                assumed_,
                doubts.get(point.number, ""),
            )
        )
    return Standing(tuple(points), product)


def _how(cell: str) -> tuple[str, str]:
    """What a row under "Standard" says: how the point stands, and the words to it."""
    for pattern, state in ((_LATER, WAITS), (_TAKEN_OUT, OUT)):
        if found := pattern.match(cell):
            return state, cell[found.end() :].strip(" :.,-")
    if found := _NOT_NEEDED.match(cell):
        return UNFIT, found[1].strip()
    return DECIDED, cell.strip()


def _doubts(review: str) -> dict[str, str]:
    """The rows that the reviewer calls untrue, each with the reason."""
    found: dict[str, str] = {}
    for row in table_rows(part(readable(review), POINTS) or ""):
        if len(row) == 3 and row[1].strip().casefold() == "no":
            for name in POINT.findall(row[0]) or [row[0].strip().casefold()]:
                found[name] = row[2].strip()
    return found


def where(text: str, standard: Standard) -> tuple[list[str], str]:
    """The places that an issue names before its first colon, and what it says.

    The reviewer starts an issue with where it is, such as "S-27, Requirements:".
    Any other text has no places, and is returned whole.
    """
    head, colon, rest = text.partition(": ")
    items = [item.strip() for item in head.split(",")]
    # A word that describes a product is written small, as in its row. With a
    # capital letter it starts a sentence, or it is what a note is about.
    places = {*standard.words, *_HEADINGS}
    is_place = all(
        POINT.fullmatch(item) or _REQUIREMENT.fullmatch(item) or item in places
        for item in items
    )
    if not colon or not rest.strip() or not is_place:
        return [], text
    return items, rest


def about_the_list(items: Collection[str], standard: Standard) -> list[str]:
    """The rows of the list that an issue is about: points, and words for a product."""
    return [item for item in items if POINT.fullmatch(item) or item in standard.words]


def in_words(text: str, standard: Standard, places: bool = True) -> str:
    """A text for a person: the words of a point in the place of its number.

    Where an issue is says nothing to a person either. Only its requirements stay
    there, as in every other report of a fault. With `places=False` the start of a
    line stays as it is: what a person typed may only look like a place.
    """
    names = {point.number: short_name(point.expected) for point in standard.points}

    def named(found: re.Match[str]) -> str:
        name = names.get(found[0])
        return f"\u201c{name}\u201d" if name else found[0]

    lines = []
    for line in text.split("\n"):
        bullet = _BULLET.match(line)
        start = bullet[0] if bullet else ""
        items, rest = where(line[len(start) :], standard) if places else ([], "")
        if items and (about_the_list(items, standard) or {KIND, POINTS} & {*items}):
            kept = [item for item in items if _REQUIREMENT.fullmatch(item)]
            rest = f"{', '.join(kept)}: {rest}" if kept else rest
        else:
            rest = line[len(start) :]
        lines.append(start + POINT.sub(named, rest))
    return "\n".join(lines)
