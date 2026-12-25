"""An agent's questions: written for people to read, and read back for the app.

The choices stand in the text itself, so GitHub shows them too, and the answers
file keeps what was offered.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

ITEM = re.compile(r"(\d{1,2})\. (.+)")
SUGGESTED = re.compile(r"(.*) \(suggested: (.*)\)")
CHOICES = re.compile(r"\s+- Choose (one|any): (.+)")


@dataclass(frozen=True)
class Asked:
    """One question, as the app shows it."""

    number: int
    question: str
    suggested: str
    choices: tuple[str, ...] = ()
    # Whether more than one choice can be true.
    many: bool = False


def line(question: Mapping[str, Any]) -> str:
    """One question from an agent's form, as text for a numbered list."""
    text = _flat(question["question"])
    # Without a suggestion, nothing is chosen for the person.
    if suggested := _flat(question.get("suggested") or ""):
        text += f" (suggested: {suggested})"
    offered = (_flat(one).replace("|", "/") for one in question.get("choices") or [])
    choices = [one for one in offered if one]
    if not choices:
        return text
    how = "any" if question.get("many") else "one"
    return f"{text}\n   - Choose {how}: {' | '.join(choices)}"


def read(note: str) -> tuple[Asked, ...]:
    """The questions in a numbered list, or none if it is anything else.

    Text that doesn't fit is better shown whole, with one box for the answer.
    """
    found: list[Asked] = []
    for row in filter(str.strip, note.splitlines()):
        if item := ITEM.fullmatch(row):
            if int(item[1]) != len(found) + 1:
                return ()
            text = item[2].strip()
            parts = SUGGESTED.fullmatch(text)
            question, suggested = (parts[1], parts[2]) if parts else (text, "")
            found.append(Asked(len(found) + 1, question, suggested))
        elif (more := CHOICES.fullmatch(row)) and found and not found[-1].choices:
            choices = tuple(more[2].split(" | "))
            found[-1] = replace(found[-1], choices=choices, many=more[1] == "any")
        else:
            return ()
    return tuple(found)


def _flat(text: str) -> str:
    return " ".join(str(text).split())
