"""The notes that a gate shows, sorted into kinds.

A run keeps its notes as lines of text. The first word says what kind a line is, so
runs that were saved before there were kinds can still be read. A decision and a theme
have several fields, so they follow that word as JSON.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

TARGET, ASSUMPTION = "Target: ", "Assumption: "
# Only with its fields after it. An agent may start a sentence with this word too.
DECISION, THEME = 'Decision: {"', 'Theme: {"'
# What a person still has to decide, with its number: "Not decided yet (D2): How long?"
UNDECIDED = "Not decided yet ("
# What the design documents promise beyond the design, with the document that says it:
# "Added to the design (Architecture): An alarm. Nobody looks at a log all day".
ADDED = "Added to the design ("
# What a program writes before a fault that the Builder saw and left alone.
LEFT_ALONE = "The Builder noticed this and left it as it is: "
# A report of a fault, such as "T-001: REQ-12.a, REQ-27; task, account: It is slow."
_REPORT = re.compile(
    rf"(?P<task>T-\d+: )?(?:{LEFT_ALONE}(?:- )?)?"
    r"(?:(?P<requirements>REQ-\d+(?:\.[a-z])?(?:, REQ-\d+(?:\.[a-z])?)*)"
    r"(?:; (?P<screens>[\w ,-]+))?: (?=.))?(?P<says>.*)",
    re.DOTALL,
)
_NOTHING = re.compile(r"\W*(?:nothing|none)(?: else| more)?\W*", re.IGNORECASE)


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


@dataclass(frozen=True)
class Report:
    """A report of a fault, taken apart: what it is about, and what it says."""

    task: str
    # With the letter of a single check, as in "REQ-12.a".
    requirements: tuple[str, ...]
    # The screens of the prototype that show it.
    screens: tuple[str, ...]
    says: str


def read_report(text: str) -> Report:
    """A report without codes is only words."""
    found = _REPORT.fullmatch(text)
    assert found, "Every part of the pattern may be missing."
    return Report(
        task=found["task"] or "",
        requirements=_names(found["requirements"]),
        screens=_names(found["screens"]),
        says=found["says"],
    )


def says_nothing(report: str) -> bool:
    """Whether an agent only reports that there is nothing to report."""
    return _NOTHING.fullmatch(read_report(report).says) is not None


def _names(listed: str | None) -> tuple[str, ...]:
    return tuple(name.strip() for name in (listed or "").split(",") if name.strip())


def _of_kind(kind: str, lines: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(x.removeprefix(kind) for x in lines if x.startswith(kind))


def _with_fields(kind: str, lines: tuple[str, ...]) -> tuple[Mapping[str, Any], ...]:
    found = (x.partition(": ")[2] for x in lines if x.startswith(kind))
    return tuple(json.loads(fields) for fields in found)
