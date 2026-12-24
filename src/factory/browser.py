"""Open a prototype in a real browser: take pictures, and note what doesn't work.

The page comes from an agent, so it gets no internet, no other file and no login. Only
the machine that runs an agent has the browser library.
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import tempfile
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from html import escape
from pathlib import Path
from typing import Any

from playwright.sync_api import (
    Browser,
    ConsoleMessage,
    Dialog,
    Error,
    Locator,
    Page,
    Request,
    Route,
    ViewportSize,
    sync_playwright,
)

from factory.pages import PAGE, PICTURES, REPORT, PageReport, Screen

ADDRESS = "http://prototype.test/"
LAPTOP, PHONE = (1280, 800), (375, 812)
MOST_SCREENS, MOST_CLICKS = 20, 40
TALLEST = 2000
ON_ONE_SHEET = 4
# Long enough for the page's own scripts. Animations are switched off.
SETTLE_MS = 120
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CLICKABLE = (
    "button, a[href], [role=button], [role=tab], [role=switch], summary, "
    "input[type=submit], input[type=button]"
)
ROLES = ("button", "link", "tab", "radio", "checkbox", "switch", "menuitem", "option")
STEP = re.compile(r"(click|type|choose|see): (.+)")

# What the page looks like at this moment.
LOOK = """() => {
  const visible = (e) => e.checkVisibility({ visibilityProperty: true })
    && e.getBoundingClientRect().width > 0;
  const tags = (elements) => [...new Set(elements
    .flatMap((e) => e.dataset.req.split(/[\\s,]+/)).filter(Boolean))];
  const root = document.documentElement;
  const right = (e) => e.getBoundingClientRect().right;
  const wide = [...document.body.querySelectorAll('*')]
    .filter((e) => visible(e) && right(e) > root.clientWidth + 1)
    .sort((a, b) => right(b) - right(a))[0];
  return {
    open: [...document.querySelectorAll('[data-screen]')].filter(visible)
      .map((e) => e.dataset.screen),
    text: document.body.innerText,
    tags: tags([...document.querySelectorAll('[data-req]')]),
    shown: tags([...document.querySelectorAll('[data-req]')].filter(visible)),
    sideways: root.scrollWidth > root.clientWidth + 1,
    widest: wide ? (wide.innerText || wide.outerHTML).trim().slice(0, 60) : '',
    broken: [...document.images].filter((i) => visible(i) && !i.naturalWidth).length,
    height: root.scrollHeight,
  };
}"""
# Number everything that can be clicked, and return its names.
NUMBER = """(clickable) => [...document.querySelectorAll(clickable)]
  .filter((e) => e.checkVisibility({ visibilityProperty: true }) && !e.disabled
    && e.getAttribute('aria-disabled') !== 'true' && !e.hasAttribute('aria-current')
    && !/^(mailto|tel):/.test(e.getAttribute('href') || ''))
  .map((e, n) => {
    e.setAttribute('data-number', n);
    return (e.innerText || e.value || e.getAttribute('aria-label') || e.title || '?')
      .trim().replace(/\\s+/g, ' ').slice(0, 60);
  })"""
WATCH = """() => {
  const entries = () => [...document.querySelectorAll('input, select, textarea')]
    .map((e) => [e.value, e.checked]);
  const now = () => JSON.stringify([location.href, scrollX, scrollY, entries()]);
  const before = now();
  window.happened = false;
  new MutationObserver(() => { window.happened = true; }).observe(document,
    { subtree: true, childList: true, attributes: true, characterData: true });
  window.print = () => { window.happened = true; };
  window.somethingHappened = (clicked) => window.happened || now() !== before
    || ![document.body, clicked].includes(document.activeElement);
}"""
DIALOGS = """[...document.querySelectorAll(
    'dialog[open], [role=dialog], [role=alertdialog]')]
    .filter((dialog) => dialog.checkVisibility())"""
# Whether this element lies behind an open dialog, where nobody can click it.
BEHIND = f"""(e) => {{
  const box = e.getBoundingClientRect();
  const top = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
  return !e.contains(top) && {DIALOGS}.some((dialog) => !dialog.contains(e));
}}"""
# An open dialog covers only what is on the screen, so the rest would look broken.
HEIGHT = f"""() => {DIALOGS}.length ? innerHeight
  : document.documentElement.scrollHeight"""
FIELDS = "input, select, textarea, [contenteditable=true]"


@dataclass
class Notes:
    """Collects what doesn't work, each thing once."""

    problems: list[str] = field(default_factory=list)
    errors: set[str] = field(default_factory=set)
    tags: set[str] = field(default_factory=set)
    where: str = "When it opens"

    def add(self, problem: str) -> None:
        """Note a problem, unless it's there already."""
        if problem not in self.problems:
            self.problems.append(problem)

    def here(self, problem: str) -> None:
        """Note a problem together with the place."""
        self.add(f"{self.where}: {problem}")

    def error(self, message: str) -> None:
        """Note an error of the page, but only where it shows up first."""
        if message not in self.errors:
            self.errors.add(message)
            self.here(f"error: {message[:200]}")


def look(folder: Path) -> PageReport | None:
    """Open the prototype in this folder. The pictures and the report go next to it."""
    shutil.rmtree(folder / PICTURES, ignore_errors=True)
    (folder / REPORT).unlink(missing_ok=True)
    if not (folder / PAGE).is_file():
        return None
    (folder / PICTURES).mkdir(parents=True)
    html = (folder / PAGE).read_text(encoding="utf-8")
    with _browser() as browser:
        report = _Visit(browser, html, folder / PICTURES).everything()
    text = json.dumps(report.as_data(), indent=1, ensure_ascii=False) + "\n"
    (folder / REPORT).write_text(text, encoding="utf-8")
    return report


@contextmanager
def _browser() -> Iterator[Browser]:
    with tempfile.TemporaryDirectory() as home, sync_playwright() as player:
        # A browser that is on the machine already, where Chrome isn't.
        own = os.environ.get("FACTORY_CHROMIUM")
        browser = player.chromium.launch(
            channel=None if own else "chrome",
            executable_path=own,
            env={"PATH": os.environ.get("PATH", ""), "HOME": home},
            args=["--host-resolver-rules=MAP * ~NOTFOUND"],
            # Chrome can't have its sandbox when it runs as root.
            chromium_sandbox=os.geteuid() != 0,
        )
        try:
            yield browser
        finally:
            browser.close()


class _Visit:
    """One look at one prototype."""

    def __init__(self, browser: Browser, html: str, pictures: Path) -> None:
        self.browser = browser
        self.html = html
        self.pictures = pictures
        self.notes = Notes()

    def everything(self) -> PageReport:
        """Open every screen at both sizes, click everything, and play the paths."""
        shots = []
        with self._page(LAPTOP) as page:
            screens, paths = self._contents(page)
            for number, screen in enumerate(screens):
                screens[number] = self._screen(page, screen, LAPTOP)
                shots.append((screen.title, page.screenshot(**_whole(page))))
                picture = self.pictures / f"laptop-{screen.name}.png"
                picture.write_bytes(shots[-1][1])
        # Four laptop screens fit on one picture, so a reader sees them all quickly.
        self._sheets("overview", shots, columns=2, width=768)
        shots = []
        with self._page(PHONE) as page:
            for screen in screens:
                self._screen(page, screen, PHONE)
                shots.append((screen.title, page.screenshot(**_whole(page))))
        self._sheets("phone", shots, columns=4, width=PHONE[0])
        with self._page(LAPTOP) as page:
            for screen in screens:
                self._click_everything(page, screen)
            for path in paths:
                self._play(page, path)
        titles = tuple(f"{path['title']}: {'; '.join(path['steps'])}" for path in paths)
        problems = tuple(self.notes.problems)
        tags = tuple(sorted(self.notes.tags))
        return PageReport(tuple(screens), tags, titles, problems)

    @contextmanager
    def _page(self, size: tuple[int, int]) -> Iterator[Page]:
        """A fresh page that can reach nothing but the prototype."""
        width, height = size
        context = self.browser.new_context(
            viewport={"width": width, "height": height},
            reduced_motion="reduce",
            accept_downloads=False,
        )
        context.set_default_timeout(3000)
        context.route("**/*", self._answer)
        page = context.new_page()
        page.on("pageerror", lambda error: self.notes.error(str(error)))
        page.on("console", self._console)
        page.on("dialog", self._box)
        try:
            yield page
        finally:
            context.close()

    def _answer(self, route: Route, request: Request) -> None:
        address = request.url.split("#")[0].split("?")[0]
        if address == ADDRESS and request.is_navigation_request():
            route.fulfill(body=self.html, content_type="text/html; charset=utf-8")
            return
        if not address.endswith("/favicon.ico"):
            self.notes.add(
                f"It asks for {address[:120]}. Everything must be in the one file, "
                "because it has to work without the internet."
            )
        route.abort()

    def _console(self, message: ConsoleMessage) -> None:
        # A request that was stopped has a note of its own.
        if message.type == "error" and "Failed to load resource" not in message.text:
            self.notes.error(message.text)

    def _box(self, dialog: Dialog) -> None:
        self.notes.here("it opens a message box of the browser. Use the page itself.")
        dialog.dismiss()

    def _contents(self, page: Page) -> tuple[list[Screen], list[dict[str, Any]]]:
        """The lists of screens and paths, which the page itself holds."""
        page.goto(ADDRESS)
        raw = page.evaluate("() => document.getElementById('screens')?.textContent")
        try:
            data = json.loads(raw or "")
            screens = [
                Screen(entry["id"], str(entry["title"]), str(entry["role"]))
                for entry in data["screens"]
            ]
            paths = [
                {
                    "title": str(path["title"]),
                    "start": str(path["start"]),
                    "steps": [str(step) for step in path["steps"]],
                }
                for path in data["paths"]
            ]
        except (ValueError, KeyError, TypeError) as error:
            self.notes.add(
                'The list in <script id="screens"> can\'t be read. Every screen needs '
                "id, title and role, and every path title, start and steps. "
                f"({type(error).__name__}: {error})"
            )
            return [], []
        names = [screen.name for screen in screens]
        good = all(isinstance(name, str) and NAME.fullmatch(name) for name in names)
        if not good or len(set(names)) < len(names):
            self.notes.add(
                "Each screen needs its own id, with only small letters, digits and "
                'single hyphens, such as "pay-rent".'
            )
            return [], []
        if len(screens) > MOST_SCREENS:
            self.notes.add(
                f"{len(screens)} screens are too many to review. Keep the "
                f"{MOST_SCREENS} most important ones."
            )
        return screens[:MOST_SCREENS], paths

    def _open(self, page: Page, name: str) -> None:
        # Another address each time, because a new # alone doesn't load the page.
        page.goto(f"{ADDRESS}?{os.urandom(4).hex()}#{name}")
        page.wait_for_timeout(SETTLE_MS)

    def _screen(self, page: Page, screen: Screen, size: tuple[int, int]) -> Screen:
        """Open one screen, and note what is wrong with it."""
        device = "laptop" if size == LAPTOP else "phone"
        self.notes.where = f'"{screen.title}" on a {device}'
        self._open(page, screen.name)
        seen: Mapping[str, Any] = page.evaluate(LOOK)
        if seen["open"] != [screen.name]:
            shown = ", ".join(seen["open"]) or "nothing"
            self.notes.here(
                f'#{screen.name} must show the one element with data-screen="'
                f'{screen.name}". It shows {shown}.'
            )
        if "sample data" not in seen["text"].lower():
            self.notes.here('the words "Sample data" are missing.')
        if seen["sideways"]:
            self.notes.here(f'it is too wide. This sticks out: "{seen["widest"]}".')
        if seen["broken"]:
            self.notes.here(f"pictures that don't load: {seen['broken']}.")
        self.notes.tags |= set(seen["tags"])
        return replace(screen, tags=tuple(sorted(seen["shown"])))

    def _sheets(
        self, name: str, shots: Sequence[tuple[str, bytes]], columns: int, width: int
    ) -> None:
        """Put four screens on each picture. Every picture costs a reader money."""
        size = ViewportSize(width=columns * (width + 16) + 16, height=600)
        context = self.browser.new_context(viewport=size)
        page = context.new_page()
        for start in range(0, len(shots), ON_ONE_SHEET):
            cells = "".join(
                f"<figure><figcaption>{escape(title)}</figcaption><img src='data:image/"
                f"png;base64,{base64.b64encode(picture).decode()}'></figure>"
                for title, picture in shots[start : start + ON_ONE_SHEET]
            )
            page.set_content(
                "<style>body{margin:16px;display:grid;gap:16px;align-items:start;"
                f"grid-template-columns:repeat({columns},{width}px);background:#888;"
                "font:16px sans-serif;color:#fff}figure{margin:0}figcaption{margin-"
                f"bottom:8px}}img{{width:{width}px;display:block}}</style>{cells}"
            )
            path = self.pictures / f"{name}-{start // ON_ONE_SHEET + 1}.png"
            path.write_bytes(page.screenshot(full_page=True))
        context.close()

    def _click_everything(self, page: Page, screen: Screen) -> None:
        """Click each button and link once, on a fresh page each time."""
        self.notes.where = f'"{screen.title}"'
        self._open(page, screen.name)
        names: list[str] = page.evaluate(NUMBER, CLICKABLE)
        for number, name in enumerate(names[:MOST_CLICKS]):
            self.notes.where = f'"{screen.title}", after a click on "{name}"'
            self._open(page, screen.name)
            page.evaluate(NUMBER, CLICKABLE)
            element = page.locator(f'[data-number="{number}"]')
            try:
                # The click would scroll there, and that must not count as a reaction.
                element.scroll_into_view_if_needed()
                if element.evaluate(BEHIND):
                    continue
                handle = element.element_handle()
                page.evaluate(WATCH)
                element.click(timeout=1000)
                page.wait_for_timeout(SETTLE_MS)
                if not page.evaluate("(e) => window.somethingHappened(e)", handle):
                    self.notes.here("nothing happens.")
                self.notes.tags |= set(page.evaluate(LOOK)["tags"])
            except Error:
                self.notes.here(
                    "it can't be clicked. Something may cover it. An open dialog may "
                    'do that, if it has role="dialog".'
                )

    def _play(self, page: Page, path: Mapping[str, Any]) -> None:
        """Play one main path, step by step."""
        self.notes.where = f'The path "{path["title"]}"'
        self._open(page, path["start"])
        for number, step in enumerate(path["steps"], 1):
            found = STEP.fullmatch(step)
            if found is None:
                self.notes.here(
                    f'step {number}, "{step}", must look like one of these: "click: '
                    'Pay", "type: Name = Ada", "choose: Days = 14", "see: Paid".'
                )
                return
            try:
                _carry_out(page, found[1], found[2])
            except Error:
                self.notes.here(f'step {number}, "{step}", doesn\'t work.')
                return
            page.wait_for_timeout(SETTLE_MS)
        self.notes.tags |= set(page.evaluate(LOOK)["tags"])


def _whole(page: Page) -> dict[str, Any]:
    """Picture options for the whole page, or for what a dialog covers."""
    size = page.viewport_size or {"width": LAPTOP[0], "height": LAPTOP[1]}
    height = min(page.evaluate(HEIGHT), TALLEST)
    clip = {"x": 0, "y": 0, "width": size["width"], "height": height}
    return {"full_page": True, "clip": clip}


def _carry_out(page: Page, action: str, what: str) -> None:
    label, _, value = (piece.strip() for piece in what.partition(" = "))
    match action:
        case "click":
            _named(page, what.strip()).click()
        case "type":
            _field(page, label).fill(value)
        case "choose":
            _field(page, label).select_option(label=value)
        case "see":
            page.get_by_text(what.strip()).locator("visible=true").first.wait_for()


def _field(page: Page, label: str) -> Locator:
    """The visible field with this label. Another one may only contain these words."""
    fields = page.locator(FIELDS).locator("visible=true")
    exact = fields.and_(page.get_by_label(label, exact=True))
    return exact.first if exact.count() else fields.and_(page.get_by_label(label)).first


def _named(page: Page, name: str) -> Locator:
    """The visible thing to click that has exactly this name."""
    for role in ROLES:
        found = page.locator(f"role={role}[name={json.dumps(name)}]")
        if found.count():
            return found.first
    return page.get_by_text(name, exact=True).locator("visible=true").first
