"""Later starter fixes reach an app, and the app's own changes stay."""

from __future__ import annotations

import os
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import REPO

from factory.config import load_apps, load_factory
from factory.errors import ConfigError
from factory.new_app import COMPLETE, KITS, TAKEN, copy_kit, trial_app
from factory.starter_update import (
    FIRST,
    Update,
    _as_given,
    _files,
    _knows,
    merge,
    update_app,
    words,
)

# The last commit before the starters got the screens of the prototypes. An app from
# then takes the largest update that there has been.
OLDER = "0b814021f0e3547319270acd5b68f444d8e277fa"


def put(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def git(folder: Path, *words_: str) -> str:
    settings = ("user.name=t", "user.email=t@t", "core.autocrlf=false")
    command = ["git", "-C", str(folder), *(w for s in settings for w in ("-c", s))]
    done = subprocess.run([*command, *words_], check=True, capture_output=True)
    return done.stdout.decode()


LINES = "one\ntwo\nthree\nfour\nfive\n"


def test_only_what_the_starter_changed_is_taken(tmp_path: Path) -> None:
    before, now, app = (tmp_path / name for name in ("before", "now", "app"))
    given = {
        "fixed.txt": "old\n",
        "both.txt": LINES,
        "clash.txt": "old\n",
        "mine.txt": "old\n",
        "gone.txt": "old\n",
        "package-lock.json": LINES,
    }
    put(before, given)
    fixed = {
        **given,
        "fixed.txt": "new\n",
        "both.txt": LINES.replace("one", "ONE"),
        "clash.txt": "new\n",
        "added.txt": "new\n",
        "package-lock.json": LINES.replace("one", "ONE"),
    }
    del fixed["gone.txt"]
    put(now, fixed)
    put(
        app,
        {
            **given,
            "both.txt": LINES.replace("five", "FIVE"),
            "clash.txt": "the app's\n",
            "mine.txt": "the app's\n",
            "package-lock.json": LINES.replace("five", "FIVE"),
        },
    )
    done = merge(before, now, app)
    assert done.changed == ("added.txt", "both.txt", "fixed.txt", "gone.txt")
    assert done.left == ("clash.txt", "package-lock.json")
    assert (app / "both.txt").read_text() == "ONE\ntwo\nthree\nfour\nFIVE\n"
    assert (app / "clash.txt").read_text() == "the app's\n"
    assert (app / "mine.txt").read_text() == "the app's\n"
    assert not (app / "gone.txt").exists()


@pytest.mark.parametrize("kind", ["web", "page"])
def test_an_older_app_that_nobody_changed_gets_every_fix(
    tmp_path: Path, kind: str
) -> None:
    """The real starters, then and now. Nothing may be held back without a reason."""
    if not _knows(REPO, OLDER):
        assert "CI" not in os.environ, f"The workflow has to fetch {OLDER}."
        pytest.skip("This copy of the factory has no history.")
    app, kit = trial_app(REPO, kind), KITS[kind]
    before, now, copy = (tmp_path / name for name in ("before", "now", "app"))
    for folder in (before, copy):
        _as_given(REPO, kind, app, copy, folder, OLDER, {})
    copy_kit(REPO / kit.folder, kit, app.name, now)
    done = merge(before, now, copy)
    assert done.left == ()
    assert len(done.changed) > 20
    assert {n: (copy / n).read_bytes() for n in _files(copy)} == {
        n: (now / n).read_bytes() for n in _files(now)
    }


FIRST_METHOD = "class A {\n    void one() {}\n"


@pytest.mark.parametrize(
    "name, new, own, together",
    [
        ("A.java", "\n    void two() {}\n", "\n    void ours() {}\n", True),
        # Nobody knows whether the order counts here.
        ("a.yml", "\n    void two() {}\n", "\n    void ours() {}\n", False),
        # Halves of two methods would make one that nobody wrote.
        ("A.java", "\n    void two() {\n", "\n    void ours() {\n", False),
        ("a.ts", "import b;\nimport c;\n", "import d;\nimport b;\n", False),
    ],
)
@pytest.mark.parametrize("ends", ["\n", "\r\n"])
def test_two_additions_at_one_place_both_stay(
    tmp_path: Path, name: str, new: str, own: str, together: bool, ends: str
) -> None:
    before, now, app = (tmp_path / folder for folder in ("before", "now", "app"))
    for folder, text in ((before, ""), (now, new), (app, own)):
        folder.mkdir()
        whole = f"{FIRST_METHOD}{text}}}\n"
        (folder / name).write_text(whole, encoding="utf-8", newline=ends)
    done = merge(before, now, app)
    assert done == (Update((name,), ()) if together else Update((), (name,)))
    text = (app / name).read_bytes().decode("utf-8").replace(ends, "\n")
    assert text == f"{FIRST_METHOD}{new if together else ''}{own}}}\n"


def test_an_app_takes_the_fixes_made_after_it_was_created(tmp_path: Path) -> None:
    home, app_folder = tmp_path / "factory", tmp_path / "app"
    kit = KITS["page"]
    given = tmp_path / "given"
    copy_kit(REPO / kit.folder, kit, "Trial App", given)
    # A factory whose starter has changed one file since the app was made.
    copy_kit(
        REPO / kit.folder,
        replace(kit, named={}, short_named={}),
        "x",
        home / kit.folder,
    )
    put(home / kit.folder, {"later.txt": "A fix.\n"})
    git(home, "init", "-q")
    git(home, "add", "-A")
    git(home, "commit", "-qm", "later")
    put(app_folder, {})
    subprocess.run(["cp", "-a", f"{given}/.", str(app_folder)], check=True)
    git(app_folder, "init", "-q")
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", FIRST)
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")

    done = update_app(home, app, app_folder)

    assert done == Update(changed=("later.txt",))
    assert (app_folder / "later.txt").read_text() == "A fix.\n"
    head = git(home, "rev-parse", "HEAD").strip()
    assert (app_folder / TAKEN).read_text().split() == [head, "complete"]
    assert "`later.txt`" in words(app, done)
    # The next time it compares with the commit it noted, so there is nothing to do.
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", "taken")
    assert update_app(home, app, app_folder) == Update()


def test_an_app_from_before_the_starters_moved_gets_only_the_fixes(
    tmp_path: Path,
) -> None:
    home, app_folder, kit = tmp_path / "factory", tmp_path / "app", KITS["page"]
    plain = replace(kit, named={}, short_named={})
    copy_kit(REPO / kit.folder, plain, "x", home / "starter-page")
    git(home, "init", "-q")
    git(home, "add", "-A")
    git(home, "commit", "-qm", "before")
    then = git(home, "rev-parse", "HEAD").strip()
    (home / "starters").mkdir()
    git(home, "mv", "starter-page", kit.folder)
    put(home / kit.folder, {"later.txt": "A fix.\n"})
    git(home, "add", "-A")
    git(home, "commit", "-qm", "moved, with a fix")
    copy_kit(REPO / kit.folder, kit, "Trial App", app_folder)
    put(app_folder, {TAKEN: f"{then}\ncomplete\n"})
    git(app_folder, "init", "-q")
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", FIRST)
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")
    assert update_app(home, app, app_folder) == Update(changed=("later.txt",))


def test_an_app_that_no_starter_made_is_left_alone(tmp_path: Path) -> None:
    put(tmp_path, {"a.txt": "a\n"})
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "Our own app")
    apps = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")
    with pytest.raises(ConfigError, match="wasn't made from a starter"):
        update_app(REPO, apps[0], tmp_path)
    with pytest.raises(ConfigError, match="didn't start as a copy"):
        update_app(REPO, replace(apps[0], starter="page"), tmp_path)


def test_the_apps_the_factory_made_name_their_starter() -> None:
    apps = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")
    named = {app.name: app.starter for app in apps if app.starter}
    assert named["Bench Tracker"] == "web"
    assert named["Bill Splitter"] == "page"


def test_a_fix_that_was_left_out_is_offered_again(tmp_path: Path) -> None:
    home, app_folder = tmp_path / "factory", tmp_path / "app"
    kit = KITS["page"]
    given = tmp_path / "given"
    copy_kit(REPO / kit.folder, kit, "Trial App", given)
    plain = replace(kit, named={}, short_named={})
    copy_kit(REPO / kit.folder, plain, "x", home / kit.folder)
    put(home / kit.folder, {"later.txt": "A fix.\n", "both.txt": "new\n"})
    git(home, "init", "-q")
    git(home, "add", "-A")
    git(home, "commit", "-qm", "later")
    subprocess.run(["cp", "-a", f"{given}/.", str(app_folder)], check=True)
    git(app_folder, "init", "-q")
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", FIRST)
    # The app has its own file of that name, so the starter's can't go in.
    put(app_folder, {"both.txt": "the app's own\n"})
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")

    first = update_app(home, app, app_folder)
    assert first == Update(changed=("later.txt",), left=("both.txt",))

    # Offered again the next time, and taken once the app no longer stands in the way.
    assert update_app(home, app, app_folder) == Update(left=("both.txt",))
    (app_folder / "both.txt").unlink()
    put(home / kit.folder, {"both.txt": "newer\n"})
    git(home, "commit", "-aqm", "newer")
    assert update_app(home, app, app_folder) == Update(changed=("both.txt",))
    assert (app_folder / "both.txt").read_text() == "newer\n"


def test_an_older_note_has_everything_looked_at_again(tmp_path: Path) -> None:
    home, app_folder = tmp_path / "factory", tmp_path / "app"
    kit = KITS["page"]
    given = tmp_path / "given"
    copy_kit(REPO / kit.folder, kit, "Trial App", given)
    plain = replace(kit, named={}, short_named={})
    copy_kit(REPO / kit.folder, plain, "x", home / kit.folder)
    put(home / kit.folder, {"later.txt": "A fix.\n"})
    git(home, "init", "-q")
    git(home, "add", "-A")
    git(home, "commit", "-qm", "later")
    subprocess.run(["cp", "-a", f"{given}/.", str(app_folder)], check=True)
    git(app_folder, "init", "-q")
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", FIRST)
    # As written before: the commit only, although later.txt never reached the app.
    put(app_folder, {TAKEN: git(home, "rev-parse", "HEAD")})
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")

    assert update_app(home, app, app_folder) == Update(changed=("later.txt",))
    assert update_app(home, app, app_folder) == Update()


def test_what_an_app_took_with_an_older_note_gets_later_fixes(tmp_path: Path) -> None:
    home, app_folder = tmp_path / "factory", tmp_path / "app"
    kit = KITS["page"]
    plain = replace(kit, named={}, short_named={})
    copy_kit(REPO / kit.folder, plain, "x", home / kit.folder)
    copy_kit(REPO / kit.folder, kit, "Trial App", app_folder)
    git(app_folder, "init", "-q")
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", FIRST)
    # Two tools that came later. The app took both, and then made one its own.
    tools = {"tool.txt": "first\n", "other.txt": "first\n"}
    put(home / kit.folder, tools)
    git(home, "init", "-q")
    git(home, "add", "-A")
    git(home, "commit", "-qm", "two tools")
    note = git(home, "rev-parse", "HEAD")
    put(app_folder, {**tools, "other.txt": "the app's\n", TAKEN: note})
    put(home / kit.folder, {"tool.txt": "better\n", "other.txt": "better\n"})
    git(home, "commit", "-aqm", "better tools")
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")

    done = update_app(home, app, app_folder)
    assert done == Update(changed=("tool.txt",), left=("other.txt",))
    assert (app_folder / "tool.txt").read_text() == "better\n"
    assert (app_folder / "other.txt").read_text() == "the app's\n"
    assert update_app(home, app, app_folder) == Update(left=("other.txt",))


def test_an_older_note_of_an_unknown_commit_is_no_obstacle(tmp_path: Path) -> None:
    home, app_folder = tmp_path / "factory", tmp_path / "app"
    kit = KITS["page"]
    plain = replace(kit, named={}, short_named={})
    copy_kit(REPO / kit.folder, plain, "x", home / kit.folder)
    put(home / kit.folder, {"later.txt": "A fix.\n"})
    git(home, "init", "-q")
    git(home, "add", "-A")
    git(home, "commit", "-qm", "later")
    copy_kit(REPO / kit.folder, kit, "Trial App", app_folder)
    git(app_folder, "init", "-q")
    git(app_folder, "add", "-A")
    git(app_folder, "commit", "-qm", FIRST)
    put(app_folder, {TAKEN: "a" * 40})
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")
    assert update_app(home, app, app_folder) == Update(changed=("later.txt",))


@pytest.mark.parametrize(
    ("note", "says"),
    [
        (f"{'a' * 40}\n{COMPLETE}\n", "Trial App names a commit that this copy"),
        (f"NOW\n{COMPLETE}\nleft {'b' * 40} both.txt\n", "doesn't have: bbbb"),
        (f"NOW\n{COMPLETE}\nleft both.txt\n", "doesn't read as it should"),
        (f"main\n{COMPLETE}\n", "doesn't name a commit"),
        ("", "doesn't name a commit"),
    ],
)
def test_a_note_that_can_not_be_right_is_said(
    tmp_path: Path, note: str, says: str
) -> None:
    now = git(REPO, "rev-parse", "HEAD").strip()
    put(tmp_path, {TAKEN: note.replace("NOW", now)})
    known = load_apps(load_factory(REPO), REPO / ".factory" / "apps.yaml")[0]
    app = replace(known, name="Trial App", starter="page")
    with pytest.raises(ConfigError, match=says):
        update_app(REPO, app, tmp_path)
    assert [one.name for one in tmp_path.iterdir()] == [TAKEN]


def test_a_new_file_that_leans_on_a_removed_part_is_left_out(tmp_path: Path) -> None:
    before, now, app = (tmp_path / name for name in ("before", "now", "app"))
    java = "backend/src/main/java/com/wissen/product"
    screens = "frontend/src"
    added = {
        f"{java}/apps/Filter.java": (
            "package com.wissen.product.apps;\n\n"
            "import com.wissen.product.data.CompanyScope;\nclass Filter {}\n"
        ),
        # Part of the same new feature, so it doesn't come without the filter.
        f"{java}/apps/Config.java": "package com.wissen.product.apps;\n",
        "backend/src/test/java/com/wissen/product/apps/CallsTest.java": (
            "package com.wissen.product.apps;\n"
        ),
        f"{java}/other/Alone.java": (
            "package com.wissen.product.other;\n\n"
            "import java.util.List;\nimport com.wissen.product.web.Errors;\n"
            "record Alone() {}\n"
        ),
        f"{screens}/team/Switch.tsx": (
            'import type { Member, Role } from "../api/types";\n'
        ),
        f"{screens}/team/Switch.test.tsx": 'import { Switch } from "./Switch";\n',
        f"{screens}/badge/Badge.tsx": 'import type { Role } from "../api/types";\n',
    }
    put(before, {"README.md": "a\n"})
    put(now, {"README.md": "a\n", **added})
    # The app dropped the company scope, and has no members.
    put(
        app,
        {
            "README.md": "a\n",
            f"{java}/web/Errors.java": "package com.wissen.product.web;\n",
            f"{java}/data/Other.java": "package com.wissen.product.data;\n",
            f"{screens}/api/types.ts": "export type Role = string;\n",
        },
    )
    done = merge(before, now, app)
    assert done.changed == (f"{java}/other/Alone.java", f"{screens}/badge/Badge.tsx")
    assert done.left == (
        f"{java}/apps/Config.java",
        f"{java}/apps/Filter.java",
        "backend/src/test/java/com/wissen/product/apps/CallsTest.java",
        f"{screens}/team/Switch.test.tsx",
        f"{screens}/team/Switch.tsx",
    )
    assert not (app / f"{java}/apps/Filter.java").exists()


def test_the_helpers_of_the_tour_come_only_with_the_tour(tmp_path: Path) -> None:
    before, now = tmp_path / "before", tmp_path / "now"
    old, new = 'go("Start")\n', 'import "./failures.mjs";\ngo("Start")\n'
    for folder, text in ((before, old), (now, new)):
        (folder / "e2e").mkdir(parents=True)
        (folder / "e2e/tour.mjs").write_text(text, encoding="utf-8")
    (now / "e2e/failures.mjs").write_text("fail()\n", encoding="utf-8")
    kept, own = tmp_path / "kept", tmp_path / "own"
    for app, text in ((kept, old), (own, 'mine("Start")\n')):
        (app / "e2e").mkdir(parents=True)
        (app / "e2e/tour.mjs").write_text(text, encoding="utf-8")

    files = ("e2e/failures.mjs", "e2e/tour.mjs")
    assert merge(before, now, kept) == Update(changed=files)
    assert merge(before, now, own) == Update(left=files)
    assert not (own / "e2e/failures.mjs").exists()


def test_a_test_tool_that_expects_the_starter_fits_it_to_the_app(
    tmp_path: Path,
) -> None:
    before, now, app = (tmp_path / name for name in ("before", "now", "app"))
    for root in (before, now, app):
        root.mkdir()
    walks = 'export const walks = [\n  { name: "Add a person" },\n];\n'
    for name, text in (("e2e/signed-in.mjs", "scan\n"), ("e2e/walks.mjs", walks)):
        (now / name).parent.mkdir(exist_ok=True)
        (now / name).write_text(text)
    sign_in = app / "backend/src/main/java/SignIn.java"
    menu = app / "frontend/src/components/Layout.tsx"
    for file in (sign_in, menu):
        file.parent.mkdir(parents=True)
    sign_in.write_text('@PostMapping("/api/sign-in")\n')
    menu.write_text('pages.push(["/people", "People"]);\n')

    done = merge(before, now, app)

    assert done == Update(changed=("e2e/walks.mjs",), left=("e2e/signed-in.mjs",))
    assert not (app / "e2e/signed-in.mjs").exists()
    assert (app / "e2e/walks.mjs").read_text() == "export const walks = [];\n"
    # An app that kept the starter's sign-in and menu gets both as they are.
    (app / "e2e/walks.mjs").unlink()
    sign_in.write_text('@GetMapping("/code-setup")\n')
    menu.write_text("<NavLink>\n  Team\n</NavLink>\n")
    assert merge(before, now, app).left == ()
    assert (app / "e2e/walks.mjs").read_text() == walks
