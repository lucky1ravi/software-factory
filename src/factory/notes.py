"""The notes that a gate shows, sorted into kinds.

A run keeps its notes as lines of text. The first word says what kind a line is, so
runs that were saved before there were kinds can still be read. A decision and a theme
have several fields, so they follow that word as JSON.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

TARGET, ASSUMPTION = "Target: ", "Assumption: "
# Only with its fields after it. An agent may start a sentence with this word too.
DECISION, THEME = 'Decision: {"', 'Theme: {"'


@dataclass(frozen=True)
class Notes:
    """What a person checks at a gate."""

    # What the product has to reach, and how that is measured.
    targets: tuple[str, ...]
    # What nobody said.
    assumptions: tuple[str, ...]
    others: tuple[str, ...]
    # The few points that need a person's judgement, each with its choices.
    decisions: tuple[Mapping[str, Any], ...] = ()
    # Which assumptions belong together.
    themes: tuple[Mapping[str, Any], ...] = ()


def sort_notes(notes: Iterable[str]) -> Notes:
    """Every note in its group, without the word that names the group."""
    lines = tuple(notes)
    kinds = (TARGET, ASSUMPTION, DECISION, THEME)
    return Notes(
        targets=_of_kind(TARGET, lines),
        assumptions=_of_kind(ASSUMPTION, lines),
        others=tuple(x for x in lines if not x.startswith(kinds)),
        decisions=_with_fields(DECISION, lines),
        themes=_with_fields(THEME, lines),
    )


def _of_kind(kind: str, lines: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(x.removeprefix(kind) for x in lines if x.startswith(kind))


def _with_fields(kind: str, lines: tuple[str, ...]) -> tuple[Mapping[str, Any], ...]:
    found = (x.partition(": ")[2] for x in lines if x.startswith(kind))
    return tuple(json.loads(fields) for fields in found)
