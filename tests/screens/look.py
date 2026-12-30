"""Temporary: walks through a review and the questions, and takes pictures.

Nothing is sent: every POST is answered here.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

import check_screens
from playwright.sync_api import sync_playwright

TEAM = "run/0018-a-to-do-list-for-the-team"
ASKS = "run/0014-send-a-reminder-before-an-appointment"
BASE = check_screens.BASE
OUT = Path("pictures")


def say(*words: object) -> None:
    sys.stdout.write(" ".join(map(str, words)) + "\n")
    sys.stdout.flush()


def walk(page: Any, name: str) -> None:
    def title() -> str:
        return str(page.inner_text("h1"))

    def shot(what: str) -> None:
        page.screenshot(path=OUT / f"{name}-{what}.png")

    page.goto(f"{BASE}/#/")
    page.wait_for_selector("h1")
    page.wait_for_timeout(800)
    shot("today")
    page.get_by_role("link", name="Review: A to-do list for the team").click()
    page.wait_for_function("location.hash.includes('/review')")
    page.wait_for_timeout(900)
    shot("review")
    seen = []
    for number in range(12):
        before = title()
        seen.append(before)
        if number == 1:
            page.keyboard.press("2")
            page.wait_for_timeout(300)
            shot("decide")
        if number == 2:
            page.keyboard.press("3")
            page.keyboard.type("At most 2 hours a month")
            page.wait_for_timeout(300)
            shot("own-words")
            page.keyboard.press("Control+Enter")
        else:
            page.keyboard.press("Enter")
        page.wait_for_timeout(700)
        if title() == before:
            break
    say(name, "review:", seen)
    shot("finish")
    page.locator("main footer button").last.click()
    page.wait_for_timeout(1500)
    say(name, "end:", title())
    shot("sent")
    page.get_by_role("link", name="Back to Today").click()
    page.wait_for_timeout(1200)
    say(name, "today again:", title())
    shot("today-again")
    page.goto(f"{BASE}/#/{ASKS}/questions/0")
    page.wait_for_timeout(900)
    shot("question")
    seen = []
    for _ in range(8):
        before = title()
        seen.append(before)
        page.keyboard.press("1")
        page.keyboard.press("Enter")
        page.wait_for_timeout(700)
        if title() == before:
            break
    say(name, "questions:", seen)
    shot("check")
    for what, where in (
        ("overview", TEAM),
        ("documents", f"{TEAM}/documents"),
        ("money", "money"),
        ("new", "new"),
    ):
        page.goto(f"{BASE}/#/{where}")
        page.wait_for_timeout(1200)
        shot(what)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    server = check_screens.start()
    try:
        with sync_playwright() as playwright:
            kind = os.environ.get("BROWSER") or "chromium"
            browser = getattr(playwright, kind).launch()
            say(kind, browser.version)
            for name, width, height, colours in (
                ("laptop", 1536, 730, "light"),
                ("monitor", 1920, 1000, "light"),
                ("phone", 390, 844, "dark"),
            ):
                context = browser.new_context(
                    viewport={"width": width, "height": height}, color_scheme=colours
                )
                context.route(
                    "**/api/**",
                    lambda r: (
                        r.continue_()
                        if r.request.method == "GET"
                        else r.fulfill(json={})
                    ),
                )
                if name == "laptop":
                    context.add_init_script(
                        "try { localStorage.setItem('menu-full', 'false') } catch {}"
                    )
                page = context.new_page()
                page.on("pageerror", lambda e: say("PAGE ERROR", str(e)[:400]))
                page.on(
                    "console",
                    lambda m: (
                        say("CONSOLE", m.text[:300]) if m.type == "error" else None
                    ),
                )
                try:
                    walk(page, name)
                except Exception as error:  # noqa: BLE001
                    say("STOPPED", name, str(error)[:600])
                    page.screenshot(path=OUT / f"{name}-stopped.png")
                context.close()
            browser.close()
    finally:
        server.terminate()


if __name__ == "__main__":
    main()
