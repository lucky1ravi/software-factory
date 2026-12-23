"""Asks each running app whether it is up, and tells agent 13 when one stops answering.

No AI takes part here. Nothing of the app's answer is passed on: only that it failed.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from factory.errors import RecordError

TRIES = 3
BETWEEN_TRIES_SECONDS = 20
WAIT_SECONDS = 20

# Returns "" when the address answers well, else what went wrong.
Fetch = Callable[[str], str]


@dataclass(frozen=True)
class Health:
    """What one look found: what to report, and since when the app has been down."""

    signal: dict[str, Any] | None
    down_since: str
    note: str


def look(
    address: str,
    down_since: str,
    now: str,
    fetch: Fetch | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> Health:
    """Report an app once when it stops answering, not at every look after that."""
    fetch = fetch or _fetch
    problem = ""
    for attempt in range(1, TRIES + 1):
        problem = fetch(address)
        if not problem:
            break
        if attempt < TRIES:
            sleep(BETWEEN_TRIES_SECONDS)
    if not problem:
        note = (
            f"It answers again. It was down since {down_since}." if down_since else ""
        )
        return Health(None, "", note)
    if down_since:
        return Health(None, down_since, f"Still down since {down_since}: {problem}.")
    signal = {
        "id": "A1",
        "source": "alert",
        "time": now,
        "text": f"CRITICAL: the app's health address failed {TRIES} times: {problem}.",
    }
    return Health(signal, now, f"Down: {problem}.")


def read_down_since(path: Path) -> str:
    """Since when the app has been down, or "" when it was up."""
    if not path.is_file():
        return ""
    try:
        return str(json.loads(path.read_text(encoding="utf-8"))["down_since"])
    except (ValueError, KeyError, TypeError) as error:
        raise RecordError(f"{path.name} is damaged: {error}") from error


def write_down_since(path: Path, down_since: str) -> None:
    """Remember it. An app that was always up leaves no file."""
    if not down_since and not path.is_file():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"down_since": down_since}) + "\n", "utf-8")


def _fetch(address: str) -> str:
    try:
        # The address comes from apps.yaml, and the schema allows only https.
        with urllib.request.urlopen(
            address, timeout=WAIT_SECONDS
        ) as answer:  # noqa: S310
            answer.read(1)
    except urllib.error.HTTPError as error:
        return f"it answered {error.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        reason = getattr(error, "reason", error)
        return f"no answer ({type(reason).__name__})"
    return ""
