"""Opens small prototypes in a real browser, good ones and broken ones."""

from __future__ import annotations

import json
import shutil
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import REPO

from factory.browser import LAPTOP, MOST_SCREENS, PHONE, _browser, _Visit, look
from factory.pages import (
    KIT,
    PAGE,
    PARTS,
    PICTURES,
    PageReport,
    Screen,
    join,
    pictures,
    read_report,
)

HEAD = """<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<style>
  [data-screen] { display: none }
  [data-screen].open { display: block }
  body { margin: 0; font: 16px sans-serif }
</style>
"""
SCRIPT = """<script>
  const open = () => document.querySelectorAll('[data-screen]').forEach((e) =>
    e.classList.toggle('open', '#' + e.dataset.screen === location.hash));
  addEventListener('hashchange', open);
  open();
</script>
"""
LABEL = "<p>Sample data</p>"
LISTING = """<h1 data-req="REQ-1 REQ-2">Mill Street 12</h1>
<label>Days <select><option>7</option><option>14</option></select></label>
<label>Note <input></label>
<button onclick="document.getElementById('out').textContent = 'Bought'">Buy</button>
<p id="out"></p>
<a href="#boosts">All boosts</a>
"""
BOOSTS = """<h1 data-req="REQ-3">Boosts</h1>
<button onclick="this.after('No boosts yet')">Refresh</button>
"""
BUY = ["choose: Days = 14", "type: Note = Spring", "click: Buy", "see: Bought"]


def html(screens: Mapping[str, str], *paths: list[str], label: str = LABEL) -> str:
    """A prototype with these screens. Every path starts on the first one."""
    listed = [{"id": name, "title": name.title(), "role": "Staff"} for name in screens]
    first = next(iter(screens))
    played = [
        {"title": f"Path {n}", "start": first, "steps": p} for n, p in enumerate(paths)
    ]
    data = json.dumps({"screens": listed, "paths": played})
    parts = [
        f'<main data-screen="{name}">{label}{body}</main>\n'
        for name, body in screens.items()
    ]
    listing = f'<script type="application/json" id="screens">{data}</script>\n'
    return "".join([HEAD, listing, *parts, SCRIPT])


def height(picture: Path) -> int:
    """How tall a PNG picture is. Its first bytes say so."""
    return int.from_bytes(picture.read_bytes()[20:24])


def visit(folder: Path, page: str) -> PageReport:
    """Look at one page, and return what was found."""
    (folder / PAGE).parent.mkdir(exist_ok=True)
    (folder / PAGE).write_text(page, encoding="utf-8")
    report = look(folder)
    assert report is not None
    assert read_report(folder) == report
    return report


def test_a_good_prototype_has_no_problems(tmp_path: Path) -> None:
    report = visit(tmp_path, html({"listing": LISTING, "boosts": BOOSTS}, BUY))
    assert report.problems == ()
    assert [screen.name for screen in report.screens] == ["listing", "boosts"]
    assert report.tags == ("REQ-1", "REQ-2", "REQ-3")
    assert pictures(tmp_path) == [
        "prototype/pictures/laptop-boosts.png",
        "prototype/pictures/laptop-listing.png",
        "prototype/pictures/overview-1.png",
        "prototype/pictures/phone-1.png",
    ]
    assert report.paths == (f"Path 0: {'; '.join(BUY)}",)
    # Nothing of it stays when the next version has no page.
    (tmp_path / PAGE).unlink()
    assert look(tmp_path) is None
    assert read_report(tmp_path) is None
    assert pictures(tmp_path) == []


FAULTS = {
    "listing": LISTING,
    "wide": "<h1 style='width:900px'>Too wide</h1>",
    "empty-picture": "<img src='data:image/png;base64,x' alt='x'>",
    "internet": "<img src='http://a.example/x.png' alt='x'>",
    "other-file": "<iframe src='file:///etc/passwd'></iframe>",
    "dead": "<p style='height:900px'></p><button>Export</button>"
    "<button disabled>Off</button><a href='#dead' aria-current='page'>Off</a>",
    "box": "<button onclick=\"alert('Hi')\">Tell</button>",
    "error": "<button onclick='nothing()'>Break</button>",
    "covered": "<button>Under</button><div style='position:fixed;inset:0'>x</div>",
}


@pytest.fixture(scope="module")
def faults(tmp_path_factory: pytest.TempPathFactory) -> str:
    """Everything that was found in a page full of faults."""
    paths = [["see: Sold"], ["press: Buy"], ["choose: Days = 99"], ["click: Sell"]]
    page = html(FAULTS, *paths).replace(f"{LABEL}{LISTING}", LISTING)
    page = page.replace(
        '"id": "dead"', '"id": "ghost", "title": "x", "role": "x"}, ' '{"id": "dead"'
    )
    folder = tmp_path_factory.mktemp("faults")
    return "\n".join(visit(folder, page).problems)


@pytest.mark.parametrize(
    "problem",
    [
        '"Listing" on a laptop: the words "Sample data" are missing.',
        '"Wide" on a phone: it is too wide. This sticks out: "Too wide".',
        '"Empty-Picture" on a laptop: pictures that don\'t load: 1.',
        "It asks for http://a.example/x.png. Everything must be in the one file",
        "Not allowed to load local resource",
        '"x" on a laptop: #ghost must show the one element',
        '"Dead", after a click on "Export": nothing happens.',
        '"Box", after a click on "Tell": it opens a message box of the browser.',
        '"Error", after a click on "Break": error: nothing is not defined',
        '"Covered", after a click on "Under": it can\'t be clicked.',
        'The path "Path 0": step 1, "see: Sold", doesn\'t work.',
        'The path "Path 1": step 1, "press: Buy", must look like one of these',
        'The path "Path 2": step 1, "choose: Days = 99", doesn\'t work.',
        'The path "Path 3": step 1, "click: Sell", doesn\'t work.',
    ],
)
def test_what_does_not_work_is_noted(faults: str, problem: str) -> None:
    assert problem in faults


def test_nothing_else_is_noted(faults: str) -> None:
    assert "Off" not in faults
    assert faults.count("Not allowed to load") == 1
    assert "root:" not in faults
    assert 'Wide" on a laptop' not in faults


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ('"id": "boosts"', '"id": "All boosts"', "needs its own id"),
        ('"id": "boosts"', '"id": "listing"', "needs its own id"),
        ('"role"', '"for"', "can't be read. Every screen needs id, title and role"),
        ('id="screens"', 'id="list"', "can't be read"),
    ],
)
def test_the_list_of_screens_must_be_usable(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    page = html({"listing": LISTING, "boosts": BOOSTS})
    assert old in page
    report = visit(tmp_path, page.replace(old, new))
    assert problem in "\n".join(report.problems)
    assert report.screens == ()


def test_too_many_screens_are_cut(tmp_path: Path) -> None:
    names = [f"s-{number}" for number in range(MOST_SCREENS + 1)]
    report = visit(tmp_path, html(dict.fromkeys(names, "<h1>x</h1>")))
    assert report.problems == (
        f"{MOST_SCREENS + 1} screens are too many to look at. At most "
        f"{MOST_SCREENS} are possible.",
    )
    assert len(pictures(tmp_path)) == MOST_SCREENS * 3 // 2


EXAMPLE = sorted(path for path in (KIT / "example").glob("*") if path.is_file())
LIST = """<nav data-frame><button data-part="account" aria-haspopup="menu"
  onclick="this.after('Sign out')">Maya</button><button>Sign out</button></nav>
<div data-part="table" data-total="12" aria-label="People">
<table><tbody>{rows}</tbody></table></div>"""


@pytest.mark.parametrize("name", ["club-things", "equipment"])
def test_the_prototypes_that_the_builder_is_tested_with_open(
    tmp_path: Path, name: str
) -> None:
    parts = REPO / f"tests/builder/common/{name}/prototype/parts"
    shutil.copytree(parts, tmp_path / PARTS)
    join(tmp_path)
    report = look(tmp_path)
    assert report is not None
    assert report.problems == ()
    assert len(report.screens) > 1


def test_the_example_of_the_kit_has_no_problems(tmp_path: Path) -> None:
    """Agent 4 learns from it, so it has to pass everything that agent 4 must pass."""
    parts = tmp_path / PARTS
    parts.mkdir(parents=True)
    for path in EXAMPLE:
        shutil.copy(path, parts)
    join(tmp_path)
    report = look(tmp_path)
    assert report is not None
    assert report.problems == ()
    assert report.untried == ()
    roles = {screen.role for screen in report.screens if screen.door}
    assert roles == {"Customer", "Workshop owner"}
    first = next(s for s in report.screens if s.home and s.role == "Workshop owner")
    assert first.parts["stat"] >= 3
    assert first.parts["chart"] >= 1


def test_the_menu_folds_news_stand_apart_and_a_photo_can_change(tmp_path: Path) -> None:
    """What a person who looked at a prototype missed in the parts of the kit."""
    (tmp_path / PARTS).mkdir(parents=True)
    for path in EXAMPLE:
        shutil.copy(path, tmp_path / PARTS)
    join(tmp_path)
    address = (tmp_path / PAGE).as_uri()
    picture = tmp_path / "me.png"
    with _browser() as browser:
        page = browser.new_page(viewport={"width": 1366, "height": 860})
        page.goto(f"{address}#my-settings")
        side = page.locator(".k-side")
        wide = side.evaluate("(e) => e.offsetWidth")
        page.get_by_role("button", name="Hide the menu").click()
        page.wait_for_function("document.querySelector('.k-side').offsetWidth < 80")
        page.keyboard.press("Control+b")
        page.wait_for_function(
            f"document.querySelector('.k-side').offsetWidth == {wide}"
        )

        bell = page.locator("[data-id=news]")
        assert bell.locator("em").inner_text() == "2"
        bell.click()
        panel = page.locator(".k-news")
        headings = panel.locator("h3").all_inner_texts()
        assert [text.split() for text in headings] == [["New", "2"], ["Earlier"]]
        panel.locator(".k-one.new").first.click()
        assert "my-repair" in page.url
        assert bell.locator("em").inner_text() == "1"
        bell.click()
        panel.get_by_text("Mark all as read").click()
        assert panel.locator(".new").count() == 0

        page.goto(f"{address}#my-settings")
        page.locator(".k-me").screenshot(path=picture)
        upload, photo = page.locator("input[type=file]"), page.locator(".k-me img")
        upload.set_input_files(picture)
        page.wait_for_selector('.k-me img[src^="data:image/jpeg"]')
        upload.set_input_files(tmp_path / PAGE)
        assert "isn't a picture" in page.locator(".k-toasts").inner_text()
        page.get_by_role("button", name="Remove", exact=True).click()
        assert photo.count() == 0
        assert page.locator(".k-me .k-face").inner_text() == "GH"


def test_a_profile_without_a_photo_shows_the_first_letters(tmp_path: Path) -> None:
    """A person may keep no photos of people. The profile still counts as one."""
    parts = tmp_path / PARTS
    parts.mkdir(parents=True)
    (parts / "1-start.js").write_text(
        """kit.app({ name: "Stockroom", mark: kit.icon("layers", 19), language: "en-GB",
  data: () => ({}), start: "me", pages: {
    me: { title: "Your profile", who: "one", standard: true,
      view: () => kit.photo({ name: "Ben Okafor", none: true, text: "Member" }) } },
  who: {
    one: { title: "Member", role: "Member", name: "Ben Okafor", home: "me",
      menu: [{ items: [{ page: "me", icon: "user", title: "Your profile" }] }] } } });
""",
        encoding="utf-8",
    )
    join(tmp_path)
    with _browser() as browser:
        page = browser.new_page(viewport={"width": 1366, "height": 860})
        page.goto(f"{(tmp_path / PAGE).as_uri()}#me")
        part = page.locator("[data-part=photo]")
        assert part.count() == 1
        assert part.locator(".k-face").inner_text() == "BO"
        assert part.locator("b").inner_text() == "Ben Okafor"
        assert part.locator("p").inner_text() == "Member"
        assert part.locator("input, button, label, img").count() == 0


def test_whoever_has_one_page_gets_no_menu(tmp_path: Path) -> None:
    """The finished product does the same, so nobody is surprised by it later."""
    parts = tmp_path / PARTS
    parts.mkdir(parents=True)
    (parts / "1-start.js").write_text(
        """kit.app({ name: "Stockroom", mark: kit.icon("layers", 19), language: "en-GB",
  data: () => ({}), start: "own", pages: {
    own: { title: "Mine", who: "one", view: () => kit.head({ title: "Mine" }) },
    all: { title: "All", who: "two", view: () => kit.head({ title: "All" }) },
    more: { of: "own", who: "two" } },
  who: {
    one: { title: "Member", role: "Member", name: "Ben Okafor", home: "own",
      menu: [{ items: [{ page: "own", icon: "list", title: "Mine", phone: true }] }] },
    two: { title: "Admin", role: "Admin", name: "Asha Rao", home: "all",
      menu: [{ items: [{ page: "all", icon: "list", title: "All", phone: true },
        { page: "more", icon: "box", title: "More", phone: true }] }] } } });
""",
        encoding="utf-8",
    )
    join(tmp_path)
    address = (tmp_path / PAGE).as_uri()
    with _browser() as browser:
        for width, height in (LAPTOP, PHONE):
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(f"{address}#more")
            top, name = page.locator(".k-top"), page.get_by_text("Stockroom")
            menu = page.locator("nav:visible")
            assert menu.locator("[aria-current]").inner_text() == "More"
            page.keyboard.press("Control+b")
            page.goto(f"{address}#own")
            assert page.locator("nav").count() == 0
            assert top.get_by_role("button").count() == 1, "only the account"
            assert name.first.is_visible()
            page.close()


def test_a_list_behind_an_open_dialog_stops_nothing(tmp_path: Path) -> None:
    """A state of a page may open with a dialog over a list that has views."""
    (tmp_path / PARTS).mkdir(parents=True)
    for path in EXAMPLE:
        shutil.copy(path, tmp_path / PARTS)
    join(tmp_path)
    screen = Screen("repairs-over", "Repairs: behind a panel", "Workshop owner")
    with _browser() as browser:
        source = (tmp_path / PAGE).read_text(encoding="utf-8")
        state = '"repairs-over": { title: "Panel", of: "repairs", opens: ["service"] },'
        source = source.replace("  pages: {", f"  pages: {{ {state}", 1)
        visit = _Visit(browser, source, tmp_path)
        with visit._page(LAPTOP) as page:
            visit._use_lists(page, screen)
            assert page.locator(".k-panel").count() == 1
            assert visit.notes.problems == []
            visit._use_lists(page, replace(screen, name="repairs"))
            assert visit.notes.problems == []


def test_a_poor_list_and_sign_out_in_the_menu_are_noted(tmp_path: Path) -> None:
    rows = "".join(f"<tr><td>{n}</td></tr>" for n in range(12))
    found = "\n".join(visit(tmp_path, html({"list": LIST.format(rows=rows)})).problems)
    assert "Sign out" in found
    assert 'the list "People": it has only 12 entries' in found


def test_an_open_dialog_may_cover_the_screen(tmp_path: Path) -> None:
    dialog = """<button>Behind it</button>
<div style="position:fixed;inset:0"><div role="dialog" aria-label="Pay">
  <button onclick="this.after('Paid')">Pay</button><button>Dead</button></div></div>"""
    long = "<p style='height:1500px'>Long</p>"
    page = html({"pay": dialog + long, "list": LISTING + long})
    problems = visit(tmp_path, page).problems
    assert problems == ('"Pay", after a click on "Dead": nothing happens.',)
    # Its picture shows only the part of the page that the dialog covers.
    heights = [height(tmp_path / PICTURES / f"laptop-{n}.png") for n in ("pay", "list")]
    assert heights[0] == LAPTOP[1] < 1500 < heights[1]


def test_a_path_finds_the_visible_field_with_this_label(tmp_path: Path) -> None:
    body = """<label hidden>Password <input></label>
<form aria-label="Choose a new password" onsubmit="return false">
<label>Old password <input></label><label>Password <input id="right"></label>
<label>City <select><option>Leeds</option><option>York</option></select></label>
<button type="button" onclick="this.after(document.getElementById('right').value)">
Save</button></form>"""
    steps = ["type: Password = Maple-7", "choose: cit = York"]
    page = html({"new": body}, [*steps, "click: Save", "see: Maple-7"])
    assert visit(tmp_path, page).problems == ()


def test_a_form_that_the_preview_would_stop_is_noted(tmp_path: Path) -> None:
    form = "<form onsubmit='this.after(1); return false'><button>Send</button></form>"
    problems = visit(tmp_path, html({"new": form})).problems
    assert "it sends a form, which the preview stops" in "\n".join(problems)


def test_every_visible_reaction_counts(tmp_path: Path) -> None:
    actions = [
        "document.querySelector('input').focus()",
        "document.querySelector('input').value = 'x'",
        "print()",
        "window.scrollTo(0, 500)",
        "setTimeout(() => this.after('Later'), 50)",
    ]
    buttons = "".join(f'<button onclick="{action}">Do</button>' for action in actions)
    body = f"<input>{buttons}<p style='height:3000px'></p>"
    assert visit(tmp_path, html({"one": body})).problems == ()
