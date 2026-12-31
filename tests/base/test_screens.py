"""Pictures of the built app, taken where its tests run."""

from __future__ import annotations

import base64
import os
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import TINY, Bench

from factory import workbench
from factory.screens import LARGEST, PNG, ScreenLook, photograph
from factory.web.views import title_of
from factory.workbench import _made_of_parts

GOOD = base64.b64encode(PNG + b"a picture").decode()


def test_only_real_pictures_are_kept(tmp_path: Path) -> None:
    looked = ScreenLook.from_data(
        {
            "problems": ["x" * 500],
            "pictures": {
                "desktop": GOOD,
                "phone": base64.b64encode(b"<script>").decode(),
                "../../outside": GOOD,
            },
        }
    )

    assert looked.write_pictures(tmp_path) == ["screens/desktop.png"]
    assert [len(text) for text in looked.problems] == [300]


def test_a_picture_has_a_plain_title() -> None:
    assert title_of("screens/phone.png") == "On a phone"
    assert title_of("tasks/T2/screens/desktop.png") == "T2: On a computer"


def test_the_apps_own_tour_adds_every_screen(tmp_path: Path) -> None:
    (tmp_path / "team-phone.png").write_bytes(PNG + b"team")
    (tmp_path / "team-desktop.png").write_bytes(PNG + b"team")
    (tmp_path / "Not a screen.png").write_bytes(PNG)
    (tmp_path / "words-phone.png").write_bytes(b"<script>")
    (tmp_path / "huge-phone.png").write_bytes(PNG + bytes(LARGEST))
    (tmp_path / "linked-phone.png").symlink_to("/etc/hostname")
    (tmp_path / "problems.txt").write_text("Team: too wide.\n\n", encoding="utf-8")

    looked = ScreenLook((), {"phone": GOOD}).and_tour(tmp_path, 0, "")

    # The picture taken without a server is left out.
    assert sorted(looked.pictures) == ["team-desktop", "team-phone"]
    assert looked.problems == ("Team: too wide.",)
    assert not looked.notes
    assert title_of("screens/team-phone.png") == "Team: on a phone"
    assert ScreenLook.from_data(looked.as_data()) == looked


def test_the_walks_that_worked_are_named_to_the_person(tmp_path: Path) -> None:
    (tmp_path / "walked.txt").write_text("Add a person\n\n" + "x" * 300 + "\n")

    looked = ScreenLook().and_tour(tmp_path, 0, "")

    assert looked.walked == ("Add a person", "x" * 100)
    assert "Add a person" in looked.notes[0]
    assert not looked.problems
    assert ScreenLook.from_data(looked.as_data()) == looked


FAILED = "Failed on purpose 64 of 64 times.\n"
SILENT = "Team, when the connection is lost: it goes on loading for ever."
EMPTY = "History, when it isn't there any more: the page is empty."


def test_a_long_list_of_walks_is_cut_for_the_person(tmp_path: Path) -> None:
    (tmp_path / "walked.txt").write_text("\n".join(f"Walk {n}" for n in range(1, 13)))

    looked = ScreenLook().and_tour(tmp_path, 0, "")

    assert len(looked.walked) == 12
    assert looked.notes[0].endswith("Walk 7, Walk 8 and 4 more.")


def test_what_the_tour_had_no_time_for_is_told_to_the_person(tmp_path: Path) -> None:
    left = "Nobody has looked at these pages, because there was only time for 30: Help."
    (tmp_path / "notes.txt").write_text(f"{left}\n")

    looked = ScreenLook().and_tour(tmp_path, 0, "")

    assert looked.notes == (left,)
    assert not looked.problems


def test_what_fails_on_purpose_goes_to_the_builder_of_a_new_app(tmp_path: Path) -> None:
    (tmp_path / "problems.txt").write_text("Team: too wide.")
    (tmp_path / "failed-on-purpose.txt").write_text(f"{FAILED}{SILENT}\n{EMPTY}")

    looked = ScreenLook().and_tour(tmp_path, 0, "").judged(ready=True)

    assert looked.problems == ("Team: too wide.", SILENT, EMPTY)
    assert not looked.notes and not looked.failing
    assert ScreenLook.from_data(looked.as_data()) == looked


def test_in_an_older_app_the_person_is_told_once(tmp_path: Path) -> None:
    (tmp_path / "problems.txt").write_text("Team: too wide.")
    (tmp_path / "failed-on-purpose.txt").write_text(f"{FAILED}{SILENT}\n{EMPTY}")

    looked = ScreenLook().and_tour(tmp_path, 0, "").judged(ready=False)

    # What is wrong without any failure still goes back.
    assert looked.problems == ("Team: too wide.",)
    (note,) = looked.notes
    assert SILENT in note and EMPTY not in note
    assert "There are 1 more" not in note and "There is 1 more like this." in note


@pytest.mark.parametrize("ready", [True, False])
def test_an_app_that_copes_with_every_failure_hears_nothing(
    tmp_path: Path, ready: bool
) -> None:
    (tmp_path / "failed-on-purpose.txt").write_text(FAILED)
    assert ScreenLook().and_tour(tmp_path, 0, "").judged(ready) == ScreenLook()


@pytest.mark.parametrize(
    ("first", "made_of_parts"),
    [('import { Kit } from "./kit/Kit";\n', True), ("export const App = 1;\n", False)],
)
def test_having_the_parts_is_not_using_them(
    tmp_path: Path, first: str, made_of_parts: bool
) -> None:
    screens = tmp_path / "frontend/src"
    (screens / "kit").mkdir(parents=True)
    (screens / "kit/Kit.tsx").write_text("export const Kit = 1;\n")
    assert not _made_of_parts(tmp_path)
    (screens / "App.tsx").write_text(first)
    assert _made_of_parts(tmp_path) is made_of_parts


def test_a_list_of_walks_that_links_elsewhere_is_not_read(tmp_path: Path) -> None:
    (tmp_path / "walked.txt").symlink_to("/etc/hostname")

    assert ScreenLook().and_tour(tmp_path, 0, "").walked == ()


def test_without_tour_pictures_the_first_page_stays(tmp_path: Path) -> None:
    looked = ScreenLook((), {"phone": GOOD}).and_tour(tmp_path, 1, "no database")

    assert looked.pictures == {"phone": GOOD}


def test_a_tour_that_fails_is_told_to_the_person_not_the_agent(tmp_path: Path) -> None:
    looked = ScreenLook().and_tour(tmp_path, 1, "BUILD FAILED\nno database")

    assert not looked.problems
    assert "couldn't be started" in looked.notes[0]
    assert "no database" in looked.notes[0]


@pytest.mark.parametrize("code", [0, 1])
def test_half_a_tour_is_never_taken_for_a_whole_one(tmp_path: Path, code: int) -> None:
    (tmp_path / "sign-in-phone.png").write_bytes(PNG + b"sign-in")
    (tmp_path / "team-phone.png").mkdir()

    looked = ScreenLook().and_tour(tmp_path, code, "Timeout 15000ms exceeded")

    assert list(looked.pictures) == ["sign-in-phone"]
    (note,) = looked.notes
    assert "stopped early" in note and note.endswith("Timeout 15000ms exceeded")
    # A tour that got to its end leaves this file, also with nothing in it.
    (tmp_path / "problems.txt").write_text("")
    assert bool(ScreenLook().and_tour(tmp_path, code, "").notes) == bool(code)


def test_a_note_reaches_the_person_with_its_end(tmp_path: Path) -> None:
    long = "Team, when the server is being restarted: " + "it goes on loading. " * 20
    (tmp_path / "failed-on-purpose.txt").write_text(f"{FAILED}{long}\n{EMPTY}")

    looked = ScreenLook().and_tour(tmp_path, 0, "").judged(ready=False)

    (note,) = ScreenLook.from_data(looked.as_data()).notes
    assert note == looked.notes[0] and note.endswith("nobody was told to repair it.")


def test_a_folder_with_no_first_page_is_a_problem(tmp_path: Path) -> None:
    assert photograph(tmp_path).problems


# Needs a browser on this machine. GitHub's machines that run these tests have none.
browser = pytest.mark.skipif(
    not os.environ.get("FACTORY_CHROMIUM"), reason="no browser here"
)


@browser
def test_a_page_that_fits_has_a_picture_for_each_size(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<!doctype html><meta name="viewport" content="width=device-width">'
        "<h1>Tasks</h1><script>fetch('/api/tasks').then(r => r.ok)</script>",
        encoding="utf-8",
    )

    looked = photograph(tmp_path)

    assert not looked.problems
    assert looked.write_pictures(tmp_path) == [
        "screens/desktop.png",
        "screens/phone.png",
    ]


@browser
def test_each_screen_in_the_menu_is_photographed_too(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<!doctype html><meta name="viewport" content="width=device-width">'
        '<nav><a href="#/">Home</a><a href="#/past">Past bills</a>'
        '<a href="https://example.com/">Elsewhere</a></nav><h1>Bills</h1>',
        encoding="utf-8",
    )

    looked = photograph(tmp_path)

    assert not looked.problems
    assert sorted(looked.pictures) == [
        "desktop",
        "past-bills-desktop",
        "past-bills-phone",
        "phone",
    ]


@browser
def test_a_wide_page_and_an_error_are_problems(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<!doctype html><meta name="viewport" content="width=device-width">'
        '<div style="width:900px">Wide</div><script>missing()</script>',
        encoding="utf-8",
    )

    found = " ".join(photograph(tmp_path).problems)

    assert "stops with an error" in found
    assert "On a phone screen" in found
    assert "On a desktop screen" not in found


@browser
def test_a_page_that_scrolls_inside_its_frame_is_seen_whole(tmp_path: Path) -> None:
    """The menu of the ready-made parts stays, and the page moves in a box beside it."""
    (tmp_path / "index.html").write_text(
        '<!doctype html><meta name="viewport" content="width=device-width">'
        "<style>body { margin: 0 } .k-scroll { height: 100vh; overflow: auto }</style>"
        '<nav><a href="#/tasks">Tasks <br>3</a></nav><div class="k-scroll">'
        '<div style="width: 900px; height: 2000px">Tasks</div></div>',
        encoding="utf-8",
    )

    looked = photograph(tmp_path)

    assert sorted(looked.pictures)[1:3] == ["phone", "tasks-desktop"]
    picture = base64.b64decode(looked.pictures["desktop"])
    assert int.from_bytes(picture[20:24]) > 2000
    told = " ".join(looked.problems)
    assert "On a phone screen the page is 540 pixels too wide" in told
    assert "On a desktop screen" not in told


KEEPS = """<!doctype html><meta name="viewport" content="width=device-width">
<nav><a href="#/past">Past bills</a></nav><h1>Bills</h1><p id="p"></p><script>
const show = (text) => { document.getElementById("p").innerText = text; };
%s</script>"""


@browser
def test_a_page_that_breaks_with_the_storage_is_told(tmp_path: Path) -> None:
    script = "show(JSON.parse(localStorage.getItem('bills') ?? '[]').length)"
    (tmp_path / "index.html").write_text(KEEPS % script, encoding="utf-8")

    looked = photograph(tmp_path, storage=True)

    assert not looked.problems
    told = " ".join(looked.failing)
    assert "Past bills, when the browser doesn't let the page save anything" in told
    assert "when what was saved before can't be read any more" in told
    assert 'shows the technical text "undefined"' in told
    assert not photograph(tmp_path).failing


@browser
def test_a_page_that_copes_with_the_storage_is_fine(tmp_path: Path) -> None:
    script = """let n;
    try { n = JSON.parse(localStorage.getItem('bills') ?? '[]').length; } catch {}
    show(n ?? "Your bills can't be read, so the list starts empty.");"""
    (tmp_path / "index.html").write_text(KEEPS % script, encoding="utf-8")

    assert not photograph(tmp_path, storage=True).failing


def test_the_pictures_reach_the_person_and_a_fault_goes_to_the_builder(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A whole small fix on an app whose page is looked at."""
    build = (
        "python3 -c \"import pathlib; p = pathlib.Path('dist'); p.mkdir(); "
        "(p / 'index.html').touch()\""
    )
    code = replace(TINY, commands={**TINY.commands, "build": build}, screens="dist")
    bench.apps = tuple(replace(a, code=code) if a.code else a for a in bench.apps)
    bench.reload()
    looks = iter([ScreenLook(("The page is too wide.",), {"phone": GOOD})])
    last = ScreenLook((), {"desktop": GOOD, "phone": GOOD})
    monkeypatch.setattr(workbench, "photograph", lambda *_, **__: next(looks, last))
    bench.play({}, type="small_fix")
    bench.start()

    state = bench.go()

    assert state.step.name == "gate-3"
    first = next(a for a in state.attempts if a.agent == "builder")
    assert "The page is too wide." in first.problems
    kept = [name for a in state.attempts for name in a.files if name.endswith(".png")]
    assert "screens/desktop.png" in kept
    # The next agent is not given the pictures of the work it checks.
    assert not [f for f in bench.last_seen("verifier")["files"] if "screens/" in f]


def test_the_tour_of_an_app_runs_after_its_build(
    bench: Bench,
) -> None:
    """The app's command leaves pictures, and they are kept with the step."""
    png = "bytes.fromhex('89504e470d0a1a0a')"
    tour = (
        'python3 -c "import os, pathlib; '
        "(pathlib.Path(os.environ['SCREENS_DIR']) / 'team-phone.png')"
        f'.write_bytes({png})"'
    )
    commands = {**TINY.commands, "build": "true", "tour": tour}
    code = replace(TINY, commands=commands)
    bench.apps = tuple(replace(a, code=code) if a.code else a for a in bench.apps)
    bench.reload()
    bench.play({}, type="small_fix")
    bench.start()

    state = bench.go()

    kept = [name for a in state.attempts for name in a.files if name.endswith(".png")]
    assert kept == ["screens/team-phone.png"]
