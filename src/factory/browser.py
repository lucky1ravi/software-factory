"""Open a prototype in a real browser: take pictures, and use every page like a person.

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
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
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
    FloatRect,
    Locator,
    Page,
    Request,
    Route,
    ViewportSize,
    sync_playwright,
)

from factory.pages import (
    LOOK_MINUTES,
    PAGE,
    PICTURES,
    PREVIEW_RULES,
    REPORT,
    PageReport,
    Screen,
)

ADDRESS = "http://prototype.test/"
LAPTOP, PHONE = (1440, 900), (375, 812)
# It only keeps a mistake from running for hours. The prototype of a product with 58
# requirements needed 80, and each of its milestones may add some.
MOST_SCREENS, MOST_CLICKS = 120, 80
# Pictures and lists come first. This much is left for the buttons.
CLICK_SECONDS = (LOOK_MINUTES - 15) * 60
# A list with fewer entries doesn't show how the screen behaves in real life.
FEWEST_ROWS = 60
TALLEST = 2000
ON_ONE_SHEET = 4
# Long enough for the page's own scripts. Animations are switched off.
SETTLE_MS = 120
# Before a click, the page only has to be there.
READY_MS = 20
# How the browser says that the rules of the page keep it from loading something.
REFUSED = re.compile(r"'(\w+://[^']+)' violates the following Content Security")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CLICKABLE = (
    "button, a[href], [role=button], [role=tab], [role=switch], summary, "
    "input[type=submit], input[type=button]"
)
ROLES = ("button", "link", "tab", "radio", "checkbox", "switch", "menuitem")
STEP = re.compile(r"(click|type|choose|see): (.+)")

# What the page looks like at this moment.
LOOK = """() => {
  const visible = (e) => e.checkVisibility({ visibilityProperty: true })
    && e.getBoundingClientRect().width > 0;
  const tags = (elements) => [...new Set(elements
    .flatMap((e) => e.dataset.req.split(/[\\s,]+/)).filter(Boolean))];
  const root = document.documentElement;
  const all = (what) => [...document.querySelectorAll(what)].filter(visible);
  // The page itself may stay still while its content scrolls in a box.
  let box = document.querySelector('[data-screen]');
  while (box && !/auto|scroll/.test(getComputedStyle(box).overflowY)) {
    box = box.parentElement;
  }
  const slides = (e) => { while ((e = e.parentElement)) {
    if (/auto|scroll/.test(getComputedStyle(e).overflowX)
      && e.scrollWidth > e.clientWidth + 1 && e !== box) return true; } return false; };
  const parts = {};
  for (const e of all('[data-part]')) {
    parts[e.dataset.part] = (parts[e.dataset.part] || 0) + 1;
  }
  // Many wide things below each other, outside a real table: a list without end.
  const flat = [...document.querySelectorAll('[data-screen] *')]
    .filter((e) => e.childElementCount > 30
      && !e.closest('[data-part=table], [data-part=chart], select, svg, datalist'))
    .map((e) => [...e.children].filter((c) => visible(c)
      && c.offsetWidth > e.offsetWidth / 2).length)
    .find((n) => n > 30) || 0;
  const right = (e) => e.getBoundingClientRect().right;
  const wide = [...document.body.querySelectorAll('*')]
    .filter((e) => visible(e) && right(e) > root.clientWidth + 1 && !slides(e))
    .sort((a, b) => right(b) - right(a))[0];
  return {
    open: [...document.querySelectorAll('[data-screen]')].filter(visible)
      .map((e) => e.dataset.screen),
    text: document.body.innerText,
    tags: tags([...document.querySelectorAll('[data-req]')]),
    shown: tags([...document.querySelectorAll('[data-req]')].filter(visible)),
    sideways: root.scrollWidth > root.clientWidth + 1
      || (!!box && box.scrollWidth > box.clientWidth + 1),
    cut: all('button, a[href], h1, h2, input, select')
      .filter((e) => right(e) > root.clientWidth + 1 && !slides(e))
      .map((e) => (e.innerText || e.getAttribute('aria-label') || e.tagName).trim())
      .slice(0, 3),
    parts, flat,
    leave: all('button, a').some((e) =>
      /^(sign|log) ?(out|off)$/i.test((e.innerText || '').trim())),
    widest: wide ? (wide.innerText || wide.outerHTML).trim().slice(0, 60) : '',
    broken: [...document.images].filter((i) => visible(i) && !i.naturalWidth).length,
    height: root.scrollHeight,
  };
}"""
# How much taller the window must be to show everything, when a box in the page scrolls.
MORE = """() => {
  let box = document.querySelector('[data-screen]');
  while (box && !/auto|scroll/.test(getComputedStyle(box).overflowY)) {
    box = box.parentElement;
  }
  if (!box || box === document.documentElement || box === document.body
    || document.querySelector('.k-stage.phone')) return 0;
  return Math.max(0, box.scrollHeight - box.clientHeight);
}"""
# Number everything that can be clicked, and return its names. Things that repeat, such
# as a button in every row, belong to one group. The page frame is the same everywhere.
# The chosen one of several, such as an open tab, may do nothing.
NUMBER = """(clickable) => [...document.querySelectorAll(clickable)]
  .filter((e) => e.checkVisibility({ visibilityProperty: true }) && !e.disabled
    && e.getAttribute('aria-disabled') !== 'true' && !e.hasAttribute('aria-current')
    && !/^(mailto|tel):/.test(e.getAttribute('href') || '')
    && !(e.getAttribute('aria-pressed') === 'true'
      && e.parentElement.querySelector(':scope > [aria-pressed=false]')))
  .map((e, n) => {
    e.setAttribute('data-number', n);
    const name = (e.innerText || e.value || e.getAttribute('aria-label') || e.title
      || '?').trim().replace(/\\s+/g, ' ').slice(0, 60);
    const d = e.dataset, row = e.closest('tr, li');
    const many = row && row.parentElement.childElementCount > 8;
    const own = d.do || d.open || d.kit;
    const group = own ? [d.do, d.open, d.kit, many ? '' : d.id].join('|')
      : many ? ['row', e.tagName, e.className].join('|') : '';
    return { name, group, frame: !!e.closest('[data-frame]') };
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
TABLE = "[data-part=table]"
SUBMIT = "[data-screen] button[type=submit]"
# An email first and a code after it, at most.
MOST_DOORS = 3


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


def photograph(drawings: Mapping[str, str]) -> dict[str, bytes]:
    """A sharp picture of each drawing. The page has no internet and runs no scripts."""
    taken = {}
    with _browser() as browser:
        context = browser.new_context(java_script_enabled=False, device_scale_factor=2)
        page = context.new_page()
        for name, svg in drawings.items():
            page.set_content(f'<body style="margin:0">{svg}</body>')
            taken[name] = page.locator("svg").screenshot()
    return taken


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
            chromium_sandbox=getattr(os, "geteuid", lambda: 1)() != 0,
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
        """Open every screen at both sizes, and use everything on it."""
        shots = []
        with self._page(LAPTOP) as page:
            screens, paths = self._contents(page)
            for number, screen in enumerate(screens):
                screens[number] = self._screen(page, screen, LAPTOP)
                shots.append((screen.title, _picture(page, LAPTOP)))
                picture = self.pictures / f"laptop-{screen.name}.png"
                picture.write_bytes(shots[-1][1])
        # Four laptop screens fit on one picture, so a reader sees them all quickly.
        self._sheets("overview", shots, columns=2, width=768)
        shots = []
        with self._page(PHONE) as page:
            for screen in screens:
                self._screen(page, screen, PHONE)
                shots.append((screen.title, _picture(page, PHONE)))
        self._sheets("phone", shots, columns=4, width=PHONE[0])
        with self._page(LAPTOP) as page:
            for screen in screens:
                if screen.parts.get("table"):
                    self._use_lists(page, screen)
            self._come_and_go(page, screens, "a laptop")
            for path in paths:
                self._play(page, path)
        with self._page(PHONE) as page:
            self._come_and_go(page, screens, "a phone")
        with self._page(LAPTOP) as page:
            untried = self._click_all(page, screens)
        return PageReport(
            screens=tuple(screens),
            tags=tuple(sorted(self.notes.tags)),
            paths=tuple(f"{one['title']}: {'; '.join(one['steps'])}" for one in paths),
            problems=tuple(self.notes.problems),
            untried=tuple(untried),
        )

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
        page.on("pageerror", lambda error: self.notes.error(_told(error)))
        page.on("console", self._console)
        page.on("dialog", self._box)
        try:
            yield page
        finally:
            context.close()

    def _answer(self, route: Route, request: Request) -> None:
        address = request.url.split("#")[0].split("?")[0]
        if address == ADDRESS and request.is_navigation_request():
            route.fulfill(
                body=self.html,
                content_type="text/html; charset=utf-8",
                headers={"Content-Security-Policy": PREVIEW_RULES},
            )
            return
        if not address.endswith("/favicon.ico"):
            self._asks_for(address)
        route.abort()

    def _asks_for(self, address: str) -> None:
        self.notes.add(
            f"It asks for {address[:120]}. Everything must be in the one file, "
            "because it has to work without the internet."
        )

    def _console(self, message: ConsoleMessage) -> None:
        # A request that was stopped has a note of its own.
        if message.type != "error" or "Failed to load resource" in message.text:
            return
        if refused := REFUSED.search(message.text):
            self._asks_for(refused[1])
        elif "allow-modals" in message.text:
            self._says_a_box()
        elif "allow-forms" in message.text:
            self.notes.here(
                "it sends a form, which the preview stops. Use `kit.form`, or give "
                'the button `type="button"`.'
            )
        else:
            self.notes.error(message.text)

    def _box(self, dialog: Dialog) -> None:
        self._says_a_box()
        dialog.dismiss()

    def _says_a_box(self) -> None:
        self.notes.here("it opens a message box of the browser. Use the page itself.")

    def _contents(self, page: Page) -> tuple[list[Screen], list[dict[str, Any]]]:
        """The lists of screens and paths, which the page itself holds."""
        page.goto(ADDRESS)
        raw = page.evaluate("() => document.getElementById('screens')?.textContent")
        try:
            data = json.loads(raw or "")
            screens = [
                Screen(
                    entry["id"],
                    str(entry["title"]),
                    str(entry["role"]),
                    door=bool(entry.get("door")),
                    home=bool(entry.get("home")),
                )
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
                f"{len(screens)} screens are too many to look at. At most "
                f"{MOST_SCREENS} are possible."
            )
        return screens[:MOST_SCREENS], paths

    def _open(self, page: Page, name: str, settle: int = SETTLE_MS) -> None:
        # Another address each time, because a new # alone doesn't load the page.
        page.goto(f"{ADDRESS}?{os.urandom(4).hex()}#{name}")
        page.wait_for_timeout(settle)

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
        if seen["cut"] and not seen["sideways"]:
            cut = '", "'.join(seen["cut"])
            self.notes.here(f'this is cut off at the right: "{cut}".')
        if seen["flat"]:
            self.notes.here(
                f"it shows {seen['flat']} entries below each other. A long list needs "
                "search, filters and pages, as `kit.table` has them."
            )
        if seen["leave"]:
            self.notes.here(
                '"Sign out" stands on the page. It belongs only in the account menu, '
                "which opens at the top right."
            )
        self.notes.tags |= set(seen["tags"])
        tags = tuple(sorted(seen["shown"]))
        return replace(screen, tags=tags, parts=dict(sorted(seen["parts"].items())))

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

    def _use_lists(self, page: Page, screen: Screen) -> None:
        """Search, sort, filter and turn the pages of each table on this screen."""
        self.notes.where = f'"{screen.title}"'
        self._open(page, screen.name)
        for number in range(page.locator(TABLE).locator("visible=true").count()):
            self._open(page, screen.name)
            table = page.locator(TABLE).locator("visible=true").nth(number)
            title = table.get_attribute("aria-label") or "a list"
            self.notes.where = f'"{screen.title}", the list "{title}"'
            total = int(table.get_attribute("data-total") or 0)
            if table.get_attribute("data-few") or not total:
                continue
            # The same page without the dialog is a screen of its own.
            if table.evaluate(BEHIND):
                continue
            if total < FEWEST_ROWS:
                self.notes.here(
                    f"it has only {total} entries. Fill it with at least "
                    f"{FEWEST_ROWS}, or say in `few` why there are never more."
                )
                continue
            try:
                _shows_most(page, table)
            except Error:
                self.notes.here("its views can't be clicked.")
                continue
            for what, use in LISTS.items():
                try:
                    fits = use(page, table)
                except Error:
                    fits = False
                if not fits:
                    self.notes.here(f"{what} is missing or doesn't work.")

    def _come_and_go(self, page: Page, screens: Sequence[Screen], device: str) -> None:
        """Sign in as each kind of user, and find the way out in the account menu."""
        for role in dict.fromkeys(screen.role for screen in screens):
            doors = [one for one in screens if one.role == role and one.door]
            if not doors:
                continue
            self.notes.where = f'"{role}" on {device}'
            self._open(page, doors[0].name)
            if not self._gets_in(page, {door.name for door in doors}):
                self.notes.here(
                    f'nobody gets in at "{doors[0].title}". Fill the fields with '
                    "sample data, so that one click on the main button signs in."
                )
            elif not _finds_the_way_out(page):
                self.notes.here('there is no "Sign out" in an account menu at the top.')

    def _gets_in(self, page: Page, doors: set[str]) -> bool:
        """Press the main button, also of a second page that asks for a code."""
        for _ in range(MOST_DOORS):
            try:
                page.locator(SUBMIT).locator("visible=true").first.click()
                page.wait_for_timeout(SETTLE_MS)
                now = page.locator("[data-screen]").locator("visible=true").first
                if now.get_attribute("data-screen") not in doors:
                    return True
            except Error:
                return False
        return False

    def _click_all(self, page: Page, screens: Sequence[Screen]) -> list[str]:
        """Click everything on every screen. Returns what there was no time for."""
        end = time.monotonic() + CLICK_SECONDS
        frame: set[tuple[str, str]] = set()
        untried = []
        for screen in screens:
            if time.monotonic() > end:
                untried.append(f'The buttons of "{screen.title}"')
            else:
                self._click_everything(page, screen, frame, end)
        return untried

    def _click_everything(
        self, page: Page, screen: Screen, frame: set[tuple[str, str]], end: float
    ) -> None:
        """Click each button and link once, on a fresh page each time.

        `frame` holds what was clicked in the frame around the pages, for each role.
        """
        self.notes.where = f'"{screen.title}"'
        self._open(page, screen.name)
        found: list[dict[str, Any]] = page.evaluate(NUMBER, CLICKABLE)
        for number, name in _worth_a_click(found, screen.role, frame)[:MOST_CLICKS]:
            if time.monotonic() > end:
                return
            self.notes.where = f'"{screen.title}", after a click on "{name}"'
            self._open(page, screen.name, READY_MS)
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


def _picture(page: Page, size: tuple[int, int]) -> bytes:
    """The whole page as a picture, or what a dialog covers."""
    width, height = size
    more = 0 if page.evaluate(f"{DIALOGS}.length") else page.evaluate(MORE)
    if more:
        tall = min(height + more, TALLEST)
        page.set_viewport_size(ViewportSize(width=width, height=tall))
        page.wait_for_timeout(SETTLE_MS)
    shown = min(page.evaluate(HEIGHT), TALLEST)
    clip = FloatRect(x=0, y=0, width=width, height=shown)
    picture = page.screenshot(full_page=True, clip=clip)
    if more:
        page.set_viewport_size(ViewportSize(width=width, height=height))
    return picture


def _told(error: Error) -> str:
    """An error of the page, with the file and line where it happened."""
    place = re.search(r"([\w.-]+\.js):(\d+)", error.stack or "")
    return f"{error.message}{f' ({place[1]}, line {place[2]})' if place else ''}"


def _worth_a_click(
    found: Sequence[Mapping[str, Any]], role: str, frame: set[tuple[str, str]]
) -> list[tuple[int, str]]:
    """The number and name of what to click: of a group, only the first and last."""
    groups: dict[str, list[int]] = {}
    for number, one in enumerate(found):
        if one["frame"]:
            if (role, one["name"]) in frame:
                continue
            frame.add((role, one["name"]))
        key = one["group"] if one["group"] and not one["frame"] else f"#{number}"
        groups.setdefault(key, []).append(number)
    chosen = sorted({n for group in groups.values() for n in (group[0], group[-1])})
    return [(number, found[number]["name"]) for number in chosen]


def _finds_the_way_out(page: Page) -> bool:
    try:
        page.locator("[data-part=account]").locator("visible=true").first.click()
    except Error:
        return False
    page.wait_for_timeout(SETTLE_MS)
    return bool(page.evaluate(LOOK)["leave"])


def _shows_most(page: Page, table: Locator) -> None:
    """Open the view with the most entries. A list may begin with those of today."""
    views = table.locator(".k-views button").all()
    if views:
        numbers = [re.sub(r"\D", "", one.locator("i").inner_text()) for one in views]
        views[max(range(len(views)), key=lambda at: int(numbers[at] or 0))].click()
        page.wait_for_timeout(SETTLE_MS)


def _count(table: Locator) -> int:
    return int(table.get_attribute("data-found") or 0)


def _searches(page: Page, table: Locator) -> bool:
    """A word of the first entry finds something, and nonsense finds nothing."""
    words = table.locator("tbody tr, .k-list > *").first.inner_text().split()
    word = max(words, key=len)
    box = table.locator("input[type=search]")
    box.fill("zzqqxx")
    page.wait_for_timeout(SETTLE_MS)
    none = _count(table)
    for one in (word, *words):
        box.fill(one)
        page.wait_for_timeout(SETTLE_MS)
        if _count(table):
            break
    some = _count(table)
    box.fill("")
    page.wait_for_timeout(SETTLE_MS)
    return none == 0 < some


def _sorts(page: Page, table: Locator) -> bool:
    orders = table.get_by_label("Order", exact=True)
    if orders.count():
        return orders.locator("option").count() > 1
    for button in table.locator("th button").all()[:2]:
        button.click()
        page.wait_for_timeout(SETTLE_MS)
    return table.locator("th[aria-sort]").count() == 1


def _filters(page: Page, table: Locator) -> bool:
    before = _count(table)
    table.locator("[data-part=filter]").first.click()
    page.locator("[role=menuitemcheckbox]").last.click()
    page.wait_for_timeout(SETTLE_MS)
    after = _count(table)
    page.keyboard.press("Escape")
    clear = table.get_by_role("button", name="Clear all")
    if clear.count():
        clear.click()
    page.wait_for_timeout(SETTLE_MS)
    return 0 <= after < before


def _turns(page: Page, table: Locator) -> bool:
    first = table.locator("tbody tr, .k-list > *").first
    before = first.inner_text()
    table.get_by_role("button", name="Next page").click()
    page.wait_for_timeout(SETTLE_MS)
    return first.inner_text() != before


LISTS: Mapping[str, Callable[[Page, Locator], bool]] = {
    "search": _searches,
    "sorting": _sorts,
    "a filter": _filters,
    "turning to the next page": _turns,
}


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
    # A menu item may show how many entries wait behind it, such as "Repairs 5".
    number = re.compile(rf"^{re.escape(name)}\s*[\d.,]+$")
    counted = page.get_by_role("link", name=number)
    counted = counted.or_(page.get_by_role("button", name=number))
    if counted.count():
        return counted.first
    return page.get_by_text(name, exact=True).locator("visible=true").first
