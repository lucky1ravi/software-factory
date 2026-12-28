"""Work one milestone ahead: the next module is designed while this one is built.

A module's run is known by its title, which begins with the app's name and the module's
number, such as "Bench Tracker M3: candidates". A later module of the same app stops
before its tests and tasks are written, until the earlier one is merged or given up.
"""

from __future__ import annotations

import re
from pathlib import Path

from factory import creating
from factory.records import Records
from factory.state import RunState

# The first step that depends on what is really built. Everything before it is design.
FIRST_HELD = "test-designer"
# What the architect is told when the earlier module has been merged.
CHECK_AGAIN = (
    "The milestone before this one is now finished. Check your design against the code "
    "and earlier-work.md as they are now. Change only what no longer fits, and list "
    'it under "Changes", or say there that nothing did.'
)


def held_by(records: Records, state: RunState, folder: Path) -> str:
    """The earlier module's run that this one has to wait for. Empty if none."""
    mine = _module(state, folder)
    if not mine:
        return ""
    for other in records.all():
        if other.run_id == state.run_id or other.status in ("done", "stopped"):
            continue
        if other.started_at >= state.started_at:
            continue
        theirs = _module(other, records.folder(other.run_id))
        if theirs and theirs[0] == mine[0] and theirs[1] != mine[1]:
            return other.run_id
    return ""


def _module(state: RunState, folder: Path) -> tuple[str, str] | None:
    """The app and the module number of a module's run."""
    request = folder / "00-request.md"
    if not request.is_file() or state.type == "plan":
        return None
    text = request.read_text("utf-8", errors="replace")
    app = state.app
    if not app:
        wanted = creating.in_request(text)
        app = wanted.name if wanted else None
    if not app:
        return None
    title = text.split("\n", 1)[0].lstrip("# ").strip()
    found = re.match(rf"(?:{re.escape(app)}\s+)?(M\d+)\b", title, re.IGNORECASE)
    return (app, found[1].upper()) if found else None
