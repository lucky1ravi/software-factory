"""Notices new weak points in the packages of the apps. No AI takes part here.

The first look at an app only remembers what is there. Later looks report what was
published since, and agent 13 turns that into tickets.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from factory.errors import RecordError
from factory.packages import Ask, Package, Weakness, weaknesses

MOST_SIGNALS = 15


@dataclass(frozen=True)
class Look:
    """What one look found: what to report, and what to remember."""

    signals: tuple[dict[str, Any], ...]
    known: tuple[str, ...]


def look(
    packages: Sequence[Package],
    known: frozenset[str] | None,
    now: str,
    ask: Ask | None = None,
) -> Look:
    """Compare the serious weak points of today with those seen before."""
    serious = [weak for weak in weaknesses(packages, ask) if weak.serious]
    keys = tuple(sorted(_key(weak) for weak in serious))
    if known is None:
        return Look((), keys)
    fresh = [weak for weak in serious if _key(weak) not in known]
    names = sorted({weak.package.name for weak in fresh})
    signals = []
    for number, name in enumerate(names[:MOST_SIGNALS], 1):
        own = [weak for weak in fresh if weak.package.name == name]
        fixed = sorted({version for weak in own for version in weak.fixed_in})
        text = (
            f"Version {own[0].package.version} has {len(own)} new serious weak "
            f"point(s), such as {own[0].name}: {own[0].summary}."
        )
        if fixed:
            text += f" Fixed in {', '.join(fixed[:4])}."
        signals.append(
            {
                "id": f"D{number}",
                "source": "dependency",
                "time": now,
                "package": name,
                "text": text,
            }
        )
    # What didn't fit this time is reported at the next look.
    reported = {weak.package.name for weak in fresh} - set(names[:MOST_SIGNALS])
    later = {_key(weak) for weak in fresh if weak.package.name in reported}
    return Look(tuple(signals), tuple(key for key in keys if key not in later))


def read_known(path: Path) -> frozenset[str] | None:
    """What was seen before, or None at the first look."""
    if not path.is_file():
        return None
    try:
        return frozenset(json.loads(path.read_text(encoding="utf-8"))["known"])
    except (ValueError, KeyError, TypeError) as error:
        raise RecordError(f"{path.name} is damaged: {error}") from error


def write_known(path: Path, known: Sequence[str]) -> None:
    """Remember what has been seen."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"known": list(known)}, indent=1) + "\n", "utf-8")


def _key(weak: Weakness) -> str:
    return f"{weak.name} {weak.package.name}"
