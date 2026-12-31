"""What a browser found in a prototype, in a file that people and checks can read."""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from factory import design_set
from factory.config import read_json
from factory.errors import RecordError
from factory.stepfolder import StepFolder

log = logging.getLogger(__name__)

FOLDER = "prototype"
PAGE = f"{FOLDER}/index.html"
PICTURES = f"{FOLDER}/pictures"
REPORT = f"{FOLDER}/pages.json"
# What an agent writes. The program joins it with the kit into the one page.
PARTS = f"{FOLDER}/parts"
KIT = Path(__file__).parent / "kit"
# Everything about the kit that an agent may read, by the name that it sees.
KIT_FOLDER = "kit"
# The time for one look at a prototype. Every button is clicked on a fresh page.
LOOK_MINUTES = 45
# What a prototype may do when somebody opens it in the app: run its own scripts, and
# nothing else. The browser that tries it out follows the same rules, because a page
# that works only without them would be broken for the person.
PREVIEW_RULES = (
    "sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; "
    "style-src 'unsafe-inline'; img-src data:; font-src data:; "
    "frame-ancestors 'self'"
)


@dataclass(frozen=True)
class Screen:
    """One screen of a prototype, or one state of it, as one role sees it."""

    name: str
    title: str
    role: str
    tags: tuple[str, ...] = ()
    # Whether people sign in here, and whether it's the first page after that.
    door: bool = False
    home: bool = False
    # How many key figures, charts, tables and so on it shows, by name.
    parts: Mapping[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class PageReport:
    """Everything that was found."""

    screens: tuple[Screen, ...]
    tags: tuple[str, ...]
    paths: tuple[str, ...]
    problems: tuple[str, ...]
    # What nobody tried out, because there was no time left.
    untried: tuple[str, ...] = ()

    def as_data(self) -> dict[str, Any]:
        """The report as plain data, for its file."""
        return asdict(self)


def was_changed(folder: StepFolder) -> bool:
    """Whether the agent worked on a prototype, so that a browser has to open it."""
    changes = folder.changes()
    names = (*changes.written, *changes.removed)
    return any(name.startswith(f"{FOLDER}/") for name in names)


def has_drawings(folder: StepFolder) -> bool:
    """Whether the agent wrote documents, whose drawings a browser makes pictures of."""
    return any(name.startswith("documents/") for name in folder.changes().written)


def open_in_browser(folder: StepFolder) -> None:
    """Look at a prototype, or draw the documents, that an agent has just worked on."""
    if was_changed(folder):
        join(folder.work)
        look_at(folder.work)
    if has_drawings(folder):
        draw(folder.work)


def draw(folder: Path) -> None:
    """Keep a picture of each drawing beside the design documents that hold it."""
    texts = [p.read_text(encoding="utf-8") for p in folder.glob("documents/*.md")]
    wanted = design_set.drawings(texts)
    for old in (folder / design_set.PICTURES).glob("*.png"):
        if f"{design_set.PICTURES}/{old.name}" not in wanted:
            old.unlink()
    missing = {n: svg for n, svg in wanted.items() if not (folder / n).is_file()}
    for name, data in (photograph(missing) if missing else {}).items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)


def photograph(drawings: Mapping[str, str]) -> Mapping[str, bytes]:
    """Pictures of the drawings. Without a browser there are none, but tables."""
    try:
        # Only some machines have the browser library.
        from playwright.sync_api import Error

        from factory import browser
    except ImportError as error:
        log.warning("The drawings become tables, for there is no browser: %s", error)
        return {}
    try:
        return browser.photograph(drawings)
    except Error as error:
        log.warning("The drawings become tables, for no browser works here: %s", error)
        return {}


def kit_files() -> dict[str, Path]:
    """The kit as an agent sees it: how to use it, and a whole example."""
    return {
        f"{KIT_FOLDER}/{path.relative_to(KIT).as_posix()}": path
        for path in sorted(KIT.rglob("*"))
        if path.is_file()
    }


def join(folder: Path) -> None:
    """Make the one page out of the kit and the parts that an agent wrote.

    The kit always comes from the factory itself, never from the agent's folder. A
    prototype without parts, from before the kit, stays as it is.
    """
    parts = sorted(path for path in (folder / PARTS).glob("*") if path.is_file())
    if not parts:
        return
    styles = [KIT / "kit.css", *(path for path in parts if path.suffix == ".css")]
    scripts = [KIT / "kit.js", *(path for path in parts if path.suffix == ".js")]
    # Each script stands alone, so that a fault in one names its file.
    code = "\n".join(
        "<script>\n"
        + path.read_text(encoding="utf-8").replace("</script", "<\\/script")
        + f"\n//# sourceURL={path.name}\n</script>"
        for path in scripts
    )
    look = "\n".join(path.read_text(encoding="utf-8") for path in styles)
    page = (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>Prototype</title>\n"
        f"<style>\n{look.replace('</style', '')}\n</style>\n</head>\n<body>\n"
        f"{code}\n</body>\n</html>\n"
    )
    (folder / PAGE).write_text(page, encoding="utf-8", newline="\n")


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
            untried=_texts(data.get("untried", ())),
        )
    except (KeyError, TypeError) as error:
        raise RecordError(f"{path} is damaged: {error}") from error


def pictures(folder: Path) -> list[str]:
    """The names of all pictures, those of a laptop first."""
    found = (folder / PICTURES).glob("*.png")
    return [f"{PICTURES}/{path.name}" for path in sorted(found)]


def _texts(items: Sequence[object]) -> tuple[str, ...]:
    return tuple(str(item) for item in items)
