"""What each app runs on staging and production, read from its own release runs.

The starter apps name each run of their release and UAT workflows after what it did,
so nothing has to be kept by the factory. A run with another title is from an app made
before that, and is counted as not known rather than guessed at.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from factory.web.remote import AppRun

RELEASE_WORKFLOW = "release.yml"
UAT_WORKFLOW = "uat.yml"
RELEASE = re.compile(r"Release ([0-9a-f]{40}) to (staging|production)")
UAT = re.compile(r"UAT (passed|failed) ([0-9a-f]{40})")
SHORT = 7
# The most runs that the history reads, so that one page never asks without end.
HISTORY_MOST = 500


def released(releases: Sequence[AppRun], sign_offs: Sequence[AppRun]) -> dict[str, Any]:
    """Both lists are newest first, as GitHub gives them."""
    named = [
        (run, found) for run in releases if (found := RELEASE.fullmatch(run.title))
    ]
    where: dict[str, Any] = {}
    for environment in ("staging", "production"):
        own = [(run, found[1]) for run, found in named if found[2] == environment]
        if not own:
            continue
        newest = own[0][0]
        running = next(((r, v) for r, v in own if r.conclusion == "success"), None)
        where[environment] = {
            "version": running[1][:SHORT] if running else "",
            "at": running[0].at if running else "",
            "uat": _sign_off(sign_offs, running[1]) if running else "",
            # What is newer than the version that runs, if anything.
            "newer": _newer(newest),
        }
    return {"where": where, "unknown": bool(releases) and not named}


def history(
    releases: Sequence[AppRun], sign_offs: Sequence[AppRun]
) -> list[dict[str, Any]]:
    """Every release that is named, newest first."""
    rows = []
    for run in releases:
        found = RELEASE.fullmatch(run.title)
        if not found:
            continue
        version, environment = found[1], found[2]
        rows.append(
            {
                "version": version[:SHORT],
                "sha": version,
                "environment": environment,
                "at": run.at,
                "result": _result(run.conclusion),
                # UAT signs off a version on staging, and only once it runs there.
                "uat": (
                    _sign_off(sign_offs, version)
                    if environment == "staging" and run.conclusion == "success"
                    else ""
                ),
                "url": run.url,
            }
        )
    return rows


def _result(conclusion: str) -> str:
    if not conclusion:
        return "under way"
    if conclusion == "success":
        return "released"
    return "not released" if conclusion in ("cancelled", "skipped") else "failed"


def _newer(run: AppRun) -> str:
    if run.conclusion == "success":
        return ""
    return "under way" if not run.conclusion else "failed"


def _sign_off(sign_offs: Sequence[AppRun], version: str) -> str:
    for run in sign_offs:
        found = UAT.fullmatch(run.title)
        if found and found[2] == version and run.conclusion == "success":
            return found[1]
    return ""
