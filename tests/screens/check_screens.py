"""Opens every screen of the app in a real browser, with made-up runs.

It fails on an accessibility fault that a program can find (WCAG 2.2 AA and the usual
good practice), on an error in the browser, and on a page that is wider than its
window. It also fails if something lies over a button, if a line ends although the next
word still fits, if there is an empty strip at the left, and if a button that opens
something doesn't close it with a second click on the same spot. Run it after `npm ci`
in `web`:

    python tests/screens/check_screens.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
AXE = ROOT / "web" / "node_modules" / "axe-core" / "axe.min.js"
RULES = Path(__file__).with_name("rules.js")
PORT = 8799
BASE = f"http://127.0.0.1:{PORT}"
SCREENS = (
    "",
    "products",
    "products/smart-queue",
    "products/smart-queue/development",
    "products/Todo%20list/releases",
    "products/smart-queue/fixes",
    "requests",
    "teams",
    "starters",
    "starters/agent",
    "new",
    "connect",
    "lessons",
    "money",
    "report",
    "alerts",
    "factory",
    "settings",
    "settings/anthropic",
)
# The longest made-up document. Its lines have to fill the page.
LONG = "run/0018-a-to-do-list-for-the-team/file/02-prd.md"
# A laptop and a large monitor with the whole menu, a phone, and a window that starts
# with the small menu.
SIZES = (
    ("laptop", 1536, 730, "light"),
    ("monitor", 1920, 1000, "light"),
    ("phone", 390, 780, "light"),
    ("dark", 1100, 900, "dark"),
)
# As many as the longest made-up review has. A higher number opens its last step.
STEPS = 12
# This one is a small list that lies over the page while it is open.
SMALL_LIST = "More for this request"
# On a phone this one covers the whole window, and has its own button to close it.
COVERS_A_PHONE = "Activity"
# What opens over a page or beside it: which button of which part of a request opens it.
OPENS = {
    "": ("Menu", "Activity", SMALL_LIST),
    "/documents": ("All documents", "Activity"),
    LONG: ("the list",),
    # The first step is the prototype and the second the milestones. Then come decisions.
    "/review/2": ("Look something up", "Decision 1"),
}
FIND = """axe.run().then(r => r.violations.map(
    v => `${v.id}: ${v.help} (${v.nodes[0].target.join(' ')})`))"""
# The button at a place, whether it is open, and whether a window lies over the page.
THERE = """([x, y]) => {
    const it = document.elementFromPoint(x, y)?.closest('button');
    const window = document.querySelector('dialog[open]') !== null;
    return [it?.getAttribute('aria-label'), it?.getAttribute('aria-expanded'), window];
}"""


def start() -> subprocess.Popen[bytes]:
    """The app with made-up runs, once it answers."""
    words = [sys.executable, "-m", "factory.web", "--demo", "--no-browser"]
    server = subprocess.Popen(
        [*words, "--port", str(PORT)],
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
    )
    for _ in range(50):
        try:
            urllib.request.urlopen(f"{BASE}/api/setup", timeout=1)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(0.2)
        else:
            return server
    server.kill()
    raise SystemExit("The app didn't start.")


def runs() -> list[str]:
    """The addresses of the made-up runs, and of each step that they ask for."""
    with urllib.request.urlopen(f"{BASE}/api/home", timeout=10) as answer:
        home = json.load(answer)
    found = []
    for run in home["runs"]:
        here = f"run/{run['id']}"
        found += [here, f"{here}/documents"]
        part = {"gate": "review", "answer": "questions"}.get(run["waiting"])
        if part:
            found += [f"{here}/{part}/{n}" for n in range(STEPS)]
    return found


def over(screens: list[str]) -> list[str]:
    """The same addresses with what opens over them, once for each button."""
    found = []
    for part, buttons in OPENS.items():
        here = next(s for s in screens if s.startswith("run/") and s.endswith(part))
        found += [f"{here} > {button}" for button in buttons]
    return found


def press(page: Any, at: tuple[float, float]) -> list[Any]:
    """Click on a spot, and say what is there then."""
    page.mouse.click(*at)
    page.wait_for_timeout(200)
    return list(page.evaluate(THERE, at))


def faults(page: Any, screen: str, errors: list[str]) -> list[str] | None:
    """What is wrong with one screen, or None if it has no such button in this size."""
    address, _, button = screen.partition(" > ")
    page.goto(f"{BASE}/#/{address}")
    page.wait_for_selector("h1")
    page.wait_for_load_state("networkidle")
    at, before, after = (0.0, 0.0), [], []
    if button:
        there = page.get_by_role("button", name=button).locator("visible=true")
        # Some buttons are there only where the page has no room for the thing itself.
        if there.count() == 0:
            return None
        box = there.first.bounding_box()
        at = (box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        before = page.evaluate(THERE, at)
        after = press(page, at)
    found = []
    if page.get_by_text("no such").count():
        found.append("the app doesn't know this address")
    wider = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    if wider > 0:
        found.append(f"the page is {wider} pixels too wide")
    # What is folded away is looked at as well.
    page.evaluate("document.querySelectorAll('details').forEach(x => x.open = true)")
    for script in (AXE, RULES):
        page.add_script_tag(content=script.read_text(encoding="utf-8"))
    found += page.evaluate(FIND)
    found += page.evaluate("[...shortLines(), ...strips()]")
    if button != SMALL_LIST:
        found += page.evaluate("covered()")
    if button and before == after:
        found.append("the button does nothing")
    # With aria-expanded, a button says that it opens something, and closes it again.
    whole = button == COVERS_A_PHONE and page.viewport_size["width"] < 640
    if button and before[1] and not whole and press(page, at) != before:
        found.append("a second click on the same spot doesn't undo the first one")
    return found + errors


def main() -> int:
    """Look at every screen in every size."""
    server = start()
    bad = 0
    seen = set()
    try:
        screens = [*SCREENS, *runs(), LONG]
        screens += over(screens)
        # HALF=0 or HALF=1 looks at every second one, so that two can share the work.
        if half := os.environ.get("HALF"):
            screens = screens[int(half) :: 2]
        with sync_playwright() as playwright:
            # BROWSER can also be firefox, or webkit for Safari's engine. CHROMIUM names
            # a browser that is there already, where none can be fetched.
            kind = getattr(playwright, os.environ.get("BROWSER") or "chromium")
            browser = kind.launch(executable_path=os.environ.get("CHROMIUM") or None)
            for name, width, height, colours in SIZES:
                context = browser.new_context(
                    viewport={"width": width, "height": height},
                    color_scheme=colours,
                    # A page is judged as it stands, and not while it comes in.
                    reduced_motion="reduce",
                    # Only so that the checking script can be added to the page.
                    bypass_csp=True,
                )
                for screen in screens:
                    page = context.new_page()
                    errors: list[str] = []
                    page.on("pageerror", lambda e, to=errors: to.append(str(e)))
                    found = faults(page, screen, errors)
                    if found is not None:
                        seen.add(screen)
                    for fault in found or []:
                        bad += 1
                        sys.stdout.write(f"{name} /{screen}: {fault}\n")
                    page.close()
                context.close()
            browser.close()
        for screen in [one for one in screens if one not in seen]:
            bad += 1
            sys.stdout.write(f"/{screen}: no size has such a button\n")
    finally:
        server.terminate()
    sys.stdout.write(f"{len(screens)} screens in {len(SIZES)} sizes, {bad} faults\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
