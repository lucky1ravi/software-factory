"""Fixed checks on the auditor's report: its runs, numbers and files are real."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

from factory.checks import CheckInput, Finding
from factory.overview import OVERVIEW

HOME = Path(__file__).parents[1]
MONEY = re.compile(r"US\$[\d,.]*\d")


def check(given: CheckInput) -> list[Finding]:
    """Find problems in the form that the auditor fills in."""
    text = (given.files / OVERVIEW).read_text(encoding="utf-8")
    folder = given.files / "runs"
    finished = {path.name for path in folder.iterdir()} if folder.is_dir() else set()
    return [Finding("fix", one) for one in _problems(given.answer, text, finished)]


def _problems(
    answer: Mapping[str, Any], text: str, finished: set[str]
) -> Iterator[str]:
    for point in answer["points"]:
        if point["run"] is not None and point["run"] not in text:
            yield f"There is no run {point['run']} in {OVERVIEW}."
    said = " ".join(
        [answer["summary"]]
        + [f"{point['what']} {point['next_step']}" for point in answer["points"]]
        + [rule["because"] for rule in answer["rules"]]
    )
    known = {float(amount) for amount in _amounts(text)}
    for amount in sorted(set(_amounts(said))):
        if float(amount) not in known:
            yield f"US${amount} isn't in {OVERVIEW}. Use only its numbers."
    for rule in answer["rules"]:
        if not (HOME / rule["where"]).is_file():
            yield f"There is no file {rule['where']} in the factory."
    for name in sorted(finished ^ {goal["run"] for goal in answer["goals"]}):
        yield f"{name} must be under goals exactly when it's in runs/."


def _amounts(text: str) -> list[str]:
    return [found.removeprefix("US$").replace(",", "") for found in MONEY.findall(text)]


def score(right: Mapping[str, Any], answer: Mapping[str, Any]) -> dict[str, bool]:
    """Whether the planted problem was found, and nothing was made up on a good day."""
    given = {point["kind"] for point in answer["points"]}
    wanted = set(right["kinds"])
    return {"found": wanted <= given, "calm": len(given - wanted) <= bool(wanted)}
