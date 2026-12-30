"""Opens every screen of the app in a real browser, with made-up runs.

It fails on an accessibility fault that a program can find (WCAG 2.2 AA and the usual
good practice), on an error in the browser, and on a page that is wider than the
phone or desktop window. Run it after `npm ci` in `web`:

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
    "new",
    "connect",
    "lessons",
    "money",
    "report",
    "alerts",
    "factory",
    "settings",
)
SIZES = (("desktop", 1280, "light"), ("phone", 390, "light"), ("dark", 1280, "dark"))
# As many as the longest made-up review has. A higher number opens its last step.
STEPS = 7
# What opens over a page: which button of which part of a request opens it.
OPENS = {
    "": ("Menu", "Activity", "More for this request"),
    "/documents": ("All documents",),
    "/review/1": ("Look something up", "Decision 1"),
}
FIND = """axe.run().then(r => r.violations.map(
    v => `${v.id}: ${v.help} (${v.nodes[0].target.join(' ')})`))"""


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


def faults(page: Any, screen: str, errors: list[str]) -> list[str]:
    """What is wrong with one screen."""
    address, _, button = screen.partition(" > ")
    page.goto(f"{BASE}/#/{address}")
    page.wait_for_selector("h1")
    page.wait_for_load_state("networkidle")
    if button:
        there = page.get_by_role("button", name=button).locator("visible=true")
        # Some buttons are there only where the page has no room for the thing itself.
        if there.count() == 0:
            return errors
        there.first.click()
    found = []
    wider = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    if wider > 0:
        found.append(f"the page is {wider} pixels too wide")
    # What is folded away is looked at as well.
    page.evaluate("document.querySelectorAll('details').forEach(x => x.open = true)")
    page.add_script_tag(content=AXE.read_text(encoding="utf-8"))
    return found + page.evaluate(FIND) + errors


def main() -> int:
    """Look at every screen in every size."""
    server = start()
    bad = 0
    try:
        screens = [*SCREENS, *runs()]
        screens += over(screens)
        with sync_playwright() as playwright:
            # BROWSER can also be firefox, or webkit for Safari's engine. CHROMIUM names
            # a browser that is there already, where none can be fetched.
            kind = getattr(playwright, os.environ.get("BROWSER") or "chromium")
            browser = kind.launch(executable_path=os.environ.get("CHROMIUM") or None)
            for name, width, colours in SIZES:
                context = browser.new_context(
                    viewport={"width": width, "height": 900},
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
                    for fault in faults(page, screen, errors):
                        bad += 1
                        sys.stdout.write(f"{name} /{screen}: {fault}\n")
                    page.close()
                context.close()
            browser.close()
    finally:
        server.terminate()
    sys.stdout.write(f"{len(screens)} screens in {len(SIZES)} sizes, {bad} faults\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
