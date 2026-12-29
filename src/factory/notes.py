"""The notes that a gate shows, sorted into targets, assumptions and the rest.

A run keeps its notes as lines of text. The first word says what kind a line is, so
runs that were saved before there were kinds can still be read.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

TARGET, ASSUMPTION = "Target: ", "Assumption: "


@dataclass(frozen=True)
class Notes:
    """What a person checks at a gate."""

    # What the product has to reach, and how that is measured.
    targets: tuple[str, ...]
    # What nobody said.
    assumptions: tuple[str, ...]
    others: tuple[str, ...]


def sort_notes(notes: Iterable[str]) -> Notes:
    """Every note in its group, without the word that names the group."""
    lines = tuple(notes)
    return Notes(
        targets=_of_kind(TARGET, lines),
        assumptions=_of_kind(ASSUMPTION, lines),
        others=tuple(x for x in lines if not x.startswith((TARGET, ASSUMPTION))),
    )


def _of_kind(kind: str, lines: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(x.removeprefix(kind) for x in lines if x.startswith(kind))
