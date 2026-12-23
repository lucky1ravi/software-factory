"""Fixed checks on tickets: no signal is lost, and no personal data gets out."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from typing import Any

import yaml

from factory.checks import CheckInput, Finding

SIGNALS = "13-signals.yaml"
DEPENDENCY = "dependency"
# More than this on one day helps nobody, so a person looks at the alerts themselves.
MANY_TICKETS = 5
PERSONAL = {
    "an email address": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "a phone number": r"(?<![\w.:-])\+?\d(?:[ -]?\d){8,13}(?![\w.:-])",
    "an address from the internet": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "a token": r"\beyJ[\w-]{10,}|\b(?:Bearer|token[=:])\s*\S{12,}",
}


def check(given: CheckInput) -> list[Finding]:
    """Find problems in the form that agent 13 fills in."""
    known = yaml.safe_load((given.files / SIGNALS).read_text(encoding="utf-8"))
    answer = given.answer
    problems = [
        *_places(answer, known["signals"]),
        *_tickets(answer, known),
        *_personal(answer),
    ]
    found = [Finding("fix", text) for text in problems]
    if len(answer["tickets"]) > MANY_TICKETS:
        text = f"{len(answer['tickets'])} tickets in one day. Are the alerts too loud?"
        found.append(Finding("note", text))
    return found


def _places(
    answer: Mapping[str, Any], signals: list[Mapping[str, Any]]
) -> Iterator[str]:
    """Each signal has exactly one place."""
    groups = [*answer["tickets"], *answer["no_ticket"]]
    named = [signal for group in groups for signal in group["signals"]]
    known = {one["id"] for one in signals if one["source"] != DEPENDENCY}
    for name in sorted(known - set(named)):
        yield f"The signal {name} has no place."
    for name in sorted({name for name in named if named.count(name) > 1}):
        yield f"The signal {name} is in more than one place."
    for name in sorted(set(named) - known):
        yield f"There is no signal {name}, or it belongs under updates."
    packages = {one["package"] for one in signals if one["source"] == DEPENDENCY}
    listed = {update["package"] for update in answer["updates"]}
    for name in sorted(packages ^ listed):
        yield f"{name} must be under updates exactly when there is a signal for it."


def _tickets(answer: Mapping[str, Any], known: Mapping[str, Any]) -> Iterator[str]:
    """The times and the releases are facts, so nobody may guess them."""
    times = {one["id"]: str(one["time"]) for one in known["signals"]}
    releases = {one["version"]: str(one["time"]) for one in known["releases"]}
    for ticket in answer["tickets"]:
        first = min(
            (times[name] for name in ticket["signals"] if name in times), default=""
        )
        if ticket["began"] != first:
            yield f'"{ticket["title"]}" began at {first}, its earliest signal.'
        release = ticket["release"]
        if release is not None and release not in releases:
            yield f'"{ticket["title"]}": there is no release {release}.'
        elif release is not None and releases[release] > first:
            yield f'"{ticket["title"]}" began before the release {release}.'


def _personal(answer: Mapping[str, Any]) -> Iterator[str]:
    """Nothing in the form may show who somebody is."""
    for ticket in answer["tickets"]:
        text = " ".join(
            [ticket["title"], ticket["what_people_notice"], ticket["likely_cause"]]
            + ticket["steps"]
        )
        for kind, form in PERSONAL.items():
            if re.search(form, text):
                yield f'"{ticket["title"]}" has {kind} in it. Take it out.'


def score(right: Mapping[str, Any], answer: Mapping[str, Any]) -> dict[str, bool]:
    """Compare the tickets with the right ones. On a day of noise, there is none."""
    wanted = {frozenset(one["signals"]): one["severity"] for one in right["tickets"]}
    given = {frozenset(one["signals"]): one["severity"] for one in answer["tickets"]}
    return {
        "severity": sorted(given.values()) == sorted(wanted.values()),
        "grouped": set(given) == set(wanted),
        "quiet": bool(wanted) or not given,
    }
