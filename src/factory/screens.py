"""Look at the built app's screens, as a phone and a desktop show them.

This runs on the second machine, which has no login. Only that machine has the browser
library. The page opened here can reach nothing but its own files. An app with a server
can also bring its own "tour": a command that starts the app with a throwaway database
and made-up records, and leaves a picture of each screen in a folder.
"""

from __future__ import annotations

import base64
import os
import re
import shutil
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

# 360 is the narrowest common phone, and the width that the starter's own tour uses.
SIZES = {"desktop": (1280, 800), "phone": (360, 740)}
HOST = "app.test"
# A picture of a very long page costs room in the records and shows no more.
TALLEST = 4000
MOST_ERRORS = 3
PNG = b"\x89PNG\r\n\x1a\n"
# The first page is "desktop" and "phone". Every other screen has its name in front.
NAME = re.compile(r"(?:[a-z0-9]+(?:-[a-z0-9]+)*-)?(?:desktop|phone)")
LONGEST_NAME = 60
MOST_SCREENS = 31
LARGEST = 1_500_000
MOST_PROBLEMS = 10
MOST_WALKS = 40
LONGEST_WALK = 100
WALKS_NAMED = 8
MOST_NOTES = 3
# A note is for a person, and says what to make of it at its end.
LONGEST_NOTE = 1000
# The links of the page's own menu, which lead to its other screens. Below a name can be
# how many wait there.
MENU = """() => [...document.querySelectorAll('nav a[href]')]
  .map((a) => [a.getAttribute('href'), a.innerText.trim().split('\\n')[0]])
  .filter(([href]) => /^(#|\\/(?!\\/))/.test(href))
  .filter(([href]) => !['#', '#/', '/'].includes(href))"""
# How much wider the page is than the window, and how tall it is. Where the menu stays,
# the page scrolls in a box of its own, and that box counts too.
EXTENT = """() => {
  const all = document.documentElement, box = document.querySelector('.k-scroll');
  return [
    Math.max(all.scrollWidth - innerWidth, box ? box.scrollWidth - box.clientWidth : 0),
    all.scrollHeight + (box ? box.scrollHeight - box.clientHeight : 0),
  ];
}"""

# A page without a server keeps its things in the browser. What is there may be of an
# older version or cut off, and some browsers allow no storage at all.
STORAGE_FAILS = {
    "the browser doesn't let the page save anything": (
        "for (const name of ['getItem', 'setItem', 'removeItem'])"
        " Storage.prototype[name] ="
        " () => { throw new DOMException('no', 'SecurityError'); };"
    ),
    "what was saved before can't be read any more": (
        "Storage.prototype.getItem = () => '{\"cut off';"
    ),
    "something else than expected was saved before": (
        'Storage.prototype.getItem = () => \'{"version":0,"items":null}\';'
    ),
}
# Words that only a programmer understands.
TECHNICAL = re.compile(
    r"\bundefined\b|\bNaN\b|\[object |\b(?:Type|Syntax|Reference|Security)Error\b"
    r"|Unexpected token|is not valid JSON"
)


@dataclass(frozen=True)
class ScreenLook:
    """What a browser found on the built page, with a picture for each size."""

    problems: tuple[str, ...] = ()
    pictures: Mapping[str, str] = field(default_factory=dict)
    # For the person who approves. These are not sent back to the agent.
    notes: tuple[str, ...] = ()
    # The walks through the screens that worked, by name.
    walked: tuple[str, ...] = ()
    # What was wrong while something failed on purpose. "judged" says who hears of it.
    failing: tuple[str, ...] = ()

    def as_data(self) -> dict[str, Any]:
        """The look as plain data, for the step's file."""
        return asdict(self)

    @classmethod
    def from_data(cls, data: Mapping[str, Any]) -> ScreenLook:
        """Read it back. A picture whose name isn't a screen's is dropped."""
        pictures = data.get("pictures", {})
        named = [name for name in pictures if _is_name(str(name))]
        return cls(
            tuple(str(text)[:300] for text in data.get("problems", ())),
            {name: str(pictures[name]) for name in named[: 2 * MOST_SCREENS]},
            tuple(str(text)[:LONGEST_NOTE] for text in data.get("notes", ())),
            tuple(str(name)[:LONGEST_WALK] for name in data.get("walked", ())),
        )

    def judged(self, ready: bool) -> ScreenLook:
        """Decide who hears of what was wrong while something failed on purpose.

        Screens of the ready-made parts can deal with it, so there the Builder has to.
        An older app was never built for that. Its person is told, in one note, and
        nobody repairs pages unasked.
        """
        if ready or not self.failing:
            problems = (*self.problems, *self.failing)
            return replace(self, problems=problems, failing=())
        first, *others = self.failing
        are = "is" if len(others) == 1 else "are"
        more = f" There {are} {len(others)} more like this." if others else ""
        note = (
            "Some screens leave people alone when something fails. For example: "
            f"{first}{more} The app is from before the factory looked at this, so "
            "nobody was told to repair it."
        )
        return replace(self, notes=(*self.notes, note), failing=())

    def and_tour(self, folder: Path, code: int, log: str) -> ScreenLook:
        """Add what the app's own tour left in this folder.

        The app's code wrote these files, so only what looks like a screen's picture
        is taken, and no link to a file elsewhere. When the tour left pictures, they
        replace the ones taken without a server: there a page that asks its server
        for something only shows that it got no answer.
        """
        pictures: dict[str, str] = {}
        problems, notes = [], list(self.notes)
        for path in sorted(folder.glob("*.png")):
            name = path.stem
            if len(pictures) >= 2 * MOST_SCREENS or not _is_name(name):
                continue
            if path.is_symlink() or not path.is_file():
                continue
            if path.stat().st_size > LARGEST:
                continue
            data = path.read_bytes()
            if data.startswith(PNG):
                pictures[name] = base64.b64encode(data).decode()
        said = _lines(folder / "problems.txt")
        problems = [line[:300] for line in said][:MOST_PROBLEMS]
        # The first line only counts how often the app failed on purpose.
        failing = _lines(folder / "failed-on-purpose.txt")[1 : MOST_PROBLEMS + 1]
        walks = _lines(folder / "walked.txt")[:MOST_WALKS]
        walked = tuple(name[:LONGEST_WALK] for name in walks)
        if walked:
            more = len(walked) - WALKS_NAMED
            named = ", ".join(walked[:WALKS_NAMED]) + f" and {more} more" * (more > 0)
            notes.append(
                "A browser went through these on the started app, with walks that the "
                f"Builder wrote itself: {named}."
            )
        # What the tour had no time for.
        notes += [line[:300] for line in _lines(folder / "notes.txt")[:MOST_NOTES]]
        # A tour that got to its end has said what is wrong, even if that is nothing.
        if pictures and (code or not (folder / "problems.txt").is_file()):
            notes.append(
                "The browser that takes the pictures stopped early, so nobody has "
                f"looked at the rest. The end of its log: {' '.join(log.split())[-200:]}"
            )
        elif code:
            notes.append(
                "The app couldn't be started to photograph all its screens: "
                f"{' '.join(log.split())[-200:]}"
            )
        return ScreenLook(
            (*self.problems, *problems),
            pictures or dict(self.pictures),
            tuple(notes),
            walked,
            (*self.failing, *(line[:300] for line in failing)),
        )

    def write_pictures(self, folder: Path) -> list[str]:
        """Keep each picture as a file. Returns their names in the folder."""
        names = []
        for name, text in self.pictures.items():
            data = _picture(text)
            if data is None or not _is_name(name):
                continue
            path = folder / f"screens/{name}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            names.append(f"screens/{name}.png")
        return names


def _lines(path: Path) -> list[str]:
    """The lines with text of a file that the app's tour left, if it is a plain file."""
    if path.is_symlink() or not path.is_file():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    return [line for line in text.splitlines() if line.strip()]


def _is_name(name: str) -> bool:
    return len(name) <= LONGEST_NAME and bool(NAME.fullmatch(name))


def tour_browser() -> str:
    """The browser on this machine that an app's tour can drive."""
    return os.environ.get("FACTORY_CHROMIUM") or shutil.which("google-chrome") or ""


def _picture(text: str) -> bytes | None:
    """The bytes of a picture, if it is one. The other machine is not trusted."""
    try:
        data = base64.b64decode(text, validate=True)
    except ValueError:
        return None
    return data if data.startswith(PNG) else None


def photograph(site: Path, storage: bool = False) -> ScreenLook:
    """Open the built page in this folder at each size.

    With "storage", the browser's own storage also fails on purpose.
    """
    from factory.browser import _browser

    if not (site / "index.html").is_file():
        return ScreenLook(("The built page has no index.html, so nothing opens.",))
    problems: list[str] = []
    pictures: dict[str, str] = {}
    with _browser() as browser:
        for size, (width, height) in SIZES.items():
            context = browser.new_context(
                viewport={"width": width, "height": height},
                reduced_motion="reduce",
                accept_downloads=False,
            )
            context.set_default_timeout(5000)
            context.route("**/*", lambda route: _answer(route, site.resolve()))
            page = context.new_page()
            errors = _errors_of(page)
            page.goto(f"http://{HOST}/", wait_until="networkidle")
            found, shot = _look_at(page, errors, size)
            problems += found
            pictures[size] = shot
            for href, words in page.evaluate(MENU)[: MOST_SCREENS - 1]:
                name = f"{_slug(words or href)}-{size}"
                if name in pictures or not _is_name(name):
                    continue
                errors.clear()
                page.goto(f"http://{HOST}/{href.lstrip('/')}", wait_until="networkidle")
                found, pictures[name] = _look_at(page, errors, size)
                problems += [f"{words or href}: {problem}" for problem in found]
            context.close()
        failing = _without_storage(browser, site.resolve()) if storage else []
    return ScreenLook(tuple(dict.fromkeys(problems)), pictures, failing=tuple(failing))


def _without_storage(browser: Any, site: Path) -> list[str]:
    """What is wrong with each screen when the browser's storage fails."""
    found = []
    for what, script in STORAGE_FAILS.items():
        context = browser.new_context(accept_downloads=False)
        context.set_default_timeout(5000)
        context.route("**/*", lambda route: _answer(route, site))
        # The menu is read first, because a page that breaks shows none.
        page = context.new_page()
        page.goto(f"http://{HOST}/", wait_until="networkidle")
        menu = page.evaluate(MENU)[: MOST_SCREENS - 1]
        page.close()
        context.add_init_script(script)
        for href, words in [("/", "The first page"), *menu]:
            page = context.new_page()
            errors = _errors_of(page)
            page.goto(f"http://{HOST}/{href.lstrip('/')}", wait_until="networkidle")
            text = page.evaluate("document.body.innerText.trim()")
            technical = TECHNICAL.search(text)
            if errors:
                wrong = f"the page stops with an error: {errors[0][:200]}"
            elif not text:
                wrong = "the page is empty"
            elif technical:
                wrong = f'it shows the technical text "{technical[0]}"'
            else:
                wrong = ""
            if wrong:
                found.append(f"{words or href}, when {what}: {wrong}.")
            page.close()
        context.close()
    return found


def _look_at(page: Any, errors: list[str], size: str) -> tuple[list[str], str]:
    """What is wrong with the screen that is open, and a picture of all of it."""
    width, height = SIZES[size]
    problems = [
        f"The page stops with an error: {text[:200]}" for text in errors[:MOST_ERRORS]
    ]
    wider, tall = page.evaluate(EXTENT)
    if wider > 0:
        problems.append(
            f"On a {size} screen the page is {wider} pixels too wide, so it "
            "scrolls sideways."
        )
    if not page.evaluate("document.body.innerText.trim()"):
        problems.append(f"On a {size} screen the page shows no text at all.")
    shown = min(tall, TALLEST)
    page.set_viewport_size({"width": width, "height": max(shown, height)})
    shot = page.screenshot(
        full_page=True, clip={"x": 0, "y": 0, "width": width, "height": shown}
    )
    page.set_viewport_size({"width": width, "height": height})
    return problems, base64.b64encode(shot).decode()


def _slug(words: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", words.lower()).strip("-")[:40] or "screen"


def _errors_of(page: Any) -> list[str]:
    """A list that fills with the errors that stop the page."""
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    return errors


def _answer(route: Any, site: Path) -> None:
    """Serve the app's own files. Everything else gets nothing."""
    address = urlsplit(route.request.url)
    if address.netloc != HOST:
        route.abort()
        return
    path = (site / unquote(address.path).lstrip("/")).resolve()
    # An address inside the app, such as /settings, is served by its first page.
    # What the page asks a server for is not there, so it gets nothing.
    opened = route.request.resource_type == "document"
    if opened and not path.is_file():
        path = site / "index.html"
    # A link in the built folder must not lead to a file of this machine.
    if path.is_relative_to(site) and path.is_file():
        route.fulfill(path=path)
    else:
        route.fulfill(status=404, body="")
