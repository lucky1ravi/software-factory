"""What finished work on an app required and decided, for the agents that come next.

An agent remembers nothing between jobs. This is put together from the records of the
finished runs, so it costs nothing and can't say more than what was written then.
"""

from __future__ import annotations

from pathlib import Path

from factory import creating, milestones
from factory.documents import part
from factory.records import Records
from factory.routes import folder_of
from factory.state import RunState

EARLIER_WORK = "earlier-work.md"
# Pictures of the app's real screens, as they were after its last finished change.
TODAY = "app-today"
# An agent reads all of this at every step, so it is kept short.
LONGEST_RUN = 8_000
LONGEST_ALL = 30_000
CUT = "\n\n(Cut here. It was longer.)"


def work(records: Records, app: str) -> str:
    """The finished runs on this app, oldest first. Empty if there is none."""
    parts: list[str] = []
    room = LONGEST_ALL
    # The newest work matters most, so it gets its room first.
    for state in _finished(records):
        folder = records.folder(state.run_id)
        # A run without requirements, such as a plan or a small fix, decided nothing.
        if not (folder / "02-prd.md").is_file() or not _is_about(state, folder, app):
            continue
        # Nor did a run that ended when its cut into milestones was approved.
        if milestones.only_planned(state, folder):
            continue
        text = _one(state, folder)
        if len(text) > room:
            text = text.split("\n", 1)[0] + "\n\n(Left out to save room.)"
        parts.append(text)
        room -= len(text)
    if not parts:
        return ""
    return f"# Earlier work on {app}\n\n" + "\n\n".join(reversed(parts)) + "\n"


def screens(records: Records, app: str) -> dict[str, Path]:
    """Pictures of the app as it is, by file name. Empty if no finished run took any.

    The last task of a run saw the app with all changes in it, and a run's pictures
    show every screen, so nothing older is mixed in. A small fix has no tasks, and its
    pictures are in the run's own folder.
    """
    for state in _finished(records):
        folder = records.folder(state.run_id)
        if not _is_about(state, folder, app):
            continue
        own = folder / folder_of(app)
        place = own if own.is_dir() else folder
        for made in (place, *sorted(place.glob("tasks/*"), reverse=True)):
            found = sorted((made / "screens").glob("*.png"))
            if pictures := {p.name: p for p in found if not p.is_symlink()}:
                return pictures
    return {}


def _finished(records: Records) -> list[RunState]:
    """The finished runs, newest first."""
    return sorted(
        (state for state in records.all() if state.status == "done"),
        key=lambda state: state.started_at,
        reverse=True,
    )


def _read(path: Path) -> str:
    return path.read_text("utf-8", errors="replace") if path.is_file() else ""


def _is_about(state: RunState, folder: Path, app: str) -> bool:
    if app == state.app or app in state.apps:
        return True
    # The run that made a new app is known by its request.
    wanted = creating.in_request(_read(folder / "00-request.md"))
    return not state.app and wanted is not None and wanted.name == app


def _one(state: RunState, folder: Path) -> str:
    title = _read(folder / "00-request.md").split("\n", 1)[0].lstrip("# ").strip()
    lines = [f"## {title or state.run_id}"]
    prd = _read(folder / "02-prd.md")
    # What is open and what was decided come first: a cut takes from the end.
    decisions = []
    for path in sorted(folder.glob("adr/*.md")):
        text = _read(path)
        heading = text.split("\n", 1)[0].lstrip("# ").strip()
        decision = " ".join((part(text, "Decision") or "").split())
        decisions.append(f"- {heading}: {decision}" if decision else f"- {heading}")
    if decisions:
        lines += ["### Decisions", "\n".join(decisions)]
    if state.left_over:
        lines += ["### Still open", "\n".join(f"- {one}" for one in state.left_over)]
    for name in (
        "Done when",
        "Targets",
        "Assumptions",
        "Requirements",
        "Out of scope",
        "Later",
    ):
        if found := (part(prd, name) or "").strip():
            lines += [f"### {name}", found]
    text = "\n\n".join(lines)
    return text if len(text) <= LONGEST_RUN else text[: LONGEST_RUN - len(CUT)] + CUT
