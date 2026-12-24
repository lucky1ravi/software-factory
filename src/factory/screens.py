"""Look at the built page of an app, as a phone and a desktop show it.

This runs on the second machine, which has no login. The page can reach nothing but
its own files. Only that machine has the browser library.
"""

from __future__ import annotations

import base64
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

SIZES = {"desktop": (1280, 800), "phone": (390, 844)}
HOST = "app.test"
# A picture of a very long page costs room in the records and shows no more.
TALLEST = 4000
MOST_ERRORS = 3
PNG = b"\x89PNG\r\n\x1a\n"


@dataclass(frozen=True)
class ScreenLook:
    """What a browser found on the built page, with a picture for each size."""

    problems: tuple[str, ...] = ()
    pictures: Mapping[str, str] = field(default_factory=dict)

    def as_data(self) -> dict[str, Any]:
        """The look as plain data, for the step's file."""
        return asdict(self)

    @classmethod
    def from_data(cls, data: Mapping[str, Any]) -> ScreenLook:
        """Read it back. Names that aren't a known size are dropped."""
        pictures = data.get("pictures", {})
        return cls(
            tuple(str(text)[:300] for text in data.get("problems", ())),
            {size: str(pictures[size]) for size in SIZES if size in pictures},
        )

    def write_pictures(self, folder: Path) -> list[str]:
        """Keep each picture as a file. Returns their names in the folder."""
        names = []
        for size, text in self.pictures.items():
            data = _picture(text)
            if data is None:
                continue
            path = folder / f"screens/{size}.png"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            names.append(f"screens/{size}.png")
        return names


def _picture(text: str) -> bytes | None:
    """The bytes of a picture, if it is one. The other machine is not trusted."""
    try:
        data = base64.b64decode(text, validate=True)
    except ValueError:
        return None
    return data if data.startswith(PNG) else None


def photograph(site: Path) -> ScreenLook:
    """Open the built page in this folder at each size."""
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
            problems += [
                f"The page stops with an error: {text[:200]}"
                for text in errors[:MOST_ERRORS]
            ]
            wider = page.evaluate("document.documentElement.scrollWidth - innerWidth")
            if wider > 0:
                problems.append(
                    f"On a {size} screen the page is {wider} pixels too wide, so it "
                    "scrolls sideways."
                )
            if not page.evaluate("document.body.innerText.trim()"):
                problems.append(f"On a {size} screen the page shows no text at all.")
            tall = page.evaluate("document.documentElement.scrollHeight")
            shot = page.screenshot(
                full_page=True,
                clip={"x": 0, "y": 0, "width": width, "height": min(tall, TALLEST)},
            )
            pictures[size] = base64.b64encode(shot).decode()
            context.close()
    return ScreenLook(tuple(dict.fromkeys(problems)), pictures)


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
