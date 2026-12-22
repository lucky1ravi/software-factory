"""What a browser found in a prototype, in a file that people and checks can read."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from factory.config import read_json
from factory.errors import RecordError
from factory.stepfolder import StepFolder

FOLDER = "prototype"
PAGE = f"{FOLDER}/index.html"
PICTURES = f"{FOLDER}/pictures"
REPORT = f"{FOLDER}/pages.json"


@dataclass(frozen=True)
class Screen:
    """One screen of a prototype, or one state of it, as one role sees it."""

    name: str
    title: str
    role: str
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class PageReport:
    """Everything that was found."""

    screens: tuple[Screen, ...]
    tags: tuple[str, ...]
    paths: tuple[str, ...]
    problems: tuple[str, ...]

    def as_data(self) -> dict[str, Any]:
        """The report as plain data, for its file."""
        return asdict(self)


def was_changed(folder: StepFolder) -> bool:
    """Whether the agent worked on a prototype, so that a browser has to open it."""
    changes = folder.changes()
    names = (*changes.written, *changes.removed)
    return any(name.startswith(f"{FOLDER}/") for name in names)


def open_in_browser(folder: StepFolder) -> None:
    """Look at a prototype that an agent has just worked on."""
    if was_changed(folder):
        look_at(folder.work)


def look_at(folder: Path) -> None:
    """Take pictures of the prototype in this folder, and write the report."""
    # Only a machine that runs agents has the browser library.
    from factory.browser import look

    look(folder)


def read_report(folder: Path) -> PageReport | None:
    """Read the report in a run's or step's folder, if there is one."""
    path = folder / REPORT
    if not path.is_file():
        return None
    data: Mapping[str, Any] = read_json(path)
    try:
        screens = [
            {**screen, "tags": tuple(screen["tags"])} for screen in data["screens"]
        ]
        return PageReport(
            screens=tuple(Screen(**screen) for screen in screens),
            tags=_texts(data["tags"]),
            paths=_texts(data["paths"]),
            problems=_texts(data["problems"]),
        )
    except (KeyError, TypeError) as error:
        raise RecordError(f"{path} is damaged: {error}") from error


def pictures(folder: Path) -> list[str]:
    """The names of all pictures, those of a laptop first."""
    found = (folder / PICTURES).glob("*.png")
    return [f"{PICTURES}/{path.name}" for path in sorted(found)]


def _texts(items: Sequence[object]) -> tuple[str, ...]:
    return tuple(str(item) for item in items)
