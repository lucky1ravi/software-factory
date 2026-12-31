"""What every product has, whether anyone asks for it or not.

`screens.md` says how screens are built, and `situations.md` what happens when something
goes otherwise. `.factory/product-standard.md` lists the abilities themselves, such as a
way back for a forgotten password. Each point has a number, a kind, and the words that
say for which products it counts.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from factory.errors import ConfigError

STANDARD_FILE = ".factory/product-standard.md"
# It goes in by itself, the person ticks it, or it is asked on its own.
KINDS = ("always", "offered", "asked")
# The word of a point that counts for every product.
EVERY = "every"
# Long enough for two sentences. A longer one is two points, or belongs in another file.
LONGEST = 300

_AREA = re.compile(r"## \d+\. (.+)")
_NUMBER = re.compile(r"S-[1-9]\d*")
# The first cell of a table's head says what its rows are.
_WORDS, _POINTS = "Word", "No."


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
        elif table == _POINTS or cells[0].startswith("S-"):
            points.append(_point(path, cells, areas, words))
    _refuse_doubles(path, points, words)
    return Standard(tuple(points), tuple(areas), words)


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
