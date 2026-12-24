"""Pictures of the built app, taken where its tests run."""

from __future__ import annotations

import base64
import os
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import TINY, Bench

from factory import workbench
from factory.screens import PNG, ScreenLook, photograph
from factory.web.views import title_of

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
    monkeypatch.setattr(workbench, "photograph", lambda _: next(looks, last))
    bench.play({}, type="small_fix")
    bench.start()

    state = bench.go()

    assert state.step.name == "gate-3"
    first = next(a for a in state.attempts if a.agent == "builder")
    assert "The page is too wide." in first.problems
    kept = [name for a in state.attempts for name in a.files if name.endswith(".png")]
    assert "screens/desktop.png" in kept
    # The next agent is not given the pictures of the work it checks.
    assert not [f for f in bench.last_seen("verifier")["files"] if "screens" in f]
