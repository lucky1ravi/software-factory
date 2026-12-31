"""A starter's fix that can't work in an app is held back, not half taken."""

from __future__ import annotations

from pathlib import Path

import pytest

from factory.starter_update import Update, merge

JAVA = "backend/src/main/java/com/wissen/product"
STEPS = "backend/src/main/resources/db/migration"
SAMPLES = "backend/src/test/resources/db/sample"
SRC = "frontend/src"


def _update(
    root: Path, before: dict[str, str], now: dict[str, str], own: dict[str, str]
) -> tuple[Update, Path]:
    """`own` is what the app changed or added. The rest is as the starter gave it."""
    for folder, files in (("before", before), ("now", now), ("app", before | own)):
        (root / folder).mkdir()
        for name, text in files.items():
            path = root / folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    return merge(root / "before", root / "now", root / "app"), root / "app"


def test_a_changed_file_waits_for_the_part_that_it_now_needs(tmp_path: Path) -> None:
    main, client = f"{SRC}/main.ts", f"{SRC}/client.ts"
    done, app = _update(
        tmp_path,
        {main: "start();\n", client: "export const get = 1;\n"},
        {
            main: 'import { mayPass } from "./client";\nstart(mayPass);\n',
            client: "export const get = 2;\nexport const mayPass = 3;\n",
        },
        {client: "export const get = 9;\n"},
    )
    assert done == Update((), (client, main))
    assert (app / main).read_text("utf-8") == "start();\n"


def test_a_class_waits_for_a_method_that_the_app_does_not_have(tmp_path: Path) -> None:
    door, user = f"{JAVA}/auth/Door.java", f"{JAVA}/auth/User.java"
    given = "record User(UUID id, UUID companyId) {}\n"
    done, _ = _update(
        tmp_path,
        {door: "class Door { User user; }\n", user: given},
        {door: "class Door { User user; { user.companyId(); } }\n", user: given},
        {user: "record User(UUID id) {}\n"},
    )
    assert done == Update((), (door,))


def test_a_screen_waits_for_a_field_that_the_part_does_not_know(tmp_path: Path) -> None:
    page, step = f"{SRC}/Page.tsx", f"{SRC}/Step.tsx"
    use = 'import { Step } from "./Step";\n'
    done, _ = _update(
        tmp_path,
        {
            page: f"{use}export const Page = () => <Step />;\n",
            step: "export function Step() {}\n",
        },
        {
            page: f"{use}export const Page = () => <Step ended />;\n",
            step: "interface Props { ended?: boolean }\nexport function Step() {}\n",
        },
        {step: "export function Step() { return null; }\n"},
    )
    assert done == Update((), (page, step))


def test_a_part_stays_while_the_app_uses_what_the_fix_takes_away(
    tmp_path: Path,
) -> None:
    clock = f"{SRC}/clock.ts"
    done, _ = _update(
        tmp_path,
        {clock: "export const now = 1;\nexport const late = 2;\n"},
        {clock: "export const now = 1;\n"},
        {f"{SRC}/own.ts": 'import { late } from "./clock";\nshow(late);\n'},
    )
    assert done == Update((), (clock,))


def test_a_test_waits_with_the_page_that_it_looks_at(tmp_path: Path) -> None:
    page, test = f"{SRC}/Welcome.tsx", f"{SRC}/Welcome.test.tsx"
    use = 'import { Welcome } from "./Welcome";\n'
    done, _ = _update(
        tmp_path,
        {page: "export const Welcome = 1;\n", test: f"{use}old();\n"},
        {page: "export const Welcome = 2;\n", test: f"{use}fresh();\n"},
        {page: "export const Welcome = 3;\n"},
    )
    assert done == Update((), (test, page))


def test_a_server_test_waits_with_the_feature_beside_it(tmp_path: Path) -> None:
    team = f"{JAVA}/team/Team.java"
    test = "backend/src/test/java/com/wissen/product/team/AddTest.java"
    done, _ = _update(
        tmp_path,
        {team: "class Team {}\n", test: "class AddTest {}\n"},
        {team: "class Team { int a; }\n", test: 'class AddTest { "/api/team" }\n'},
        {team: "class Team { int own; }\n"},
    )
    assert done == Update((), (team, test))


def test_a_file_goes_only_when_nothing_was_held_back(tmp_path: Path) -> None:
    """What was in it may have moved to a file that the app can't take."""
    me, profile, users = (f"{JAVA}/{n}.java" for n in ("Me", "Profile", "Users"))
    before = {me: "class Me {}\n", users: "class Users {}\n"}
    now = {
        profile: "class Profile { Users u; { u.line(); } }\n",
        users: "class Users { String line() {} }\n",
    }
    (tmp_path / "own").mkdir()
    done, app = _update(
        tmp_path / "own", before, now, {users: "class Users { int own; }\n"}
    )
    assert done.changed == () and (app / me).is_file()
    (tmp_path / "same").mkdir()
    done, app = _update(tmp_path / "same", before, now, {})
    assert done.left == () and not (app / me).exists()


@pytest.mark.parametrize("own, held", [("V4__rooms", True), ("V3__rooms", False)])
def test_a_step_of_the_database_never_doubles_a_number(
    tmp_path: Path, own: str, held: bool
) -> None:
    step, sample = f"{STEPS}/V4__photos.sql", f"{SAMPLES}/V4.sql"
    photos = f"{JAVA}/Photos.java"
    done, _ = _update(
        tmp_path,
        {f"{STEPS}/V1__base.sql": "create table people (id uuid);\n"},
        {
            f"{STEPS}/V1__base.sql": "create table people (id uuid);\n",
            step: "create table photos (id uuid);\n",
            sample: "insert into photos values (1);\n",
            photos: 'class Photos { String q = "select id from photos"; }\n',
        },
        {f"{STEPS}/{own}.sql": "create table rooms (id uuid);\n"},
    )
    everything = tuple(sorted([step, sample, photos]))
    assert (done.left if held else done.changed) == everything
    assert (done.changed if held else done.left) == ()


def test_the_new_look_comes_whole_or_not_at_all(tmp_path: Path) -> None:
    app_file, field, look, parts = (
        f"{SRC}/{n}" for n in ("App.tsx", "Field.tsx", "index.css", "kit/kit.css")
    )
    before = {app_file: "old\n", field: "old\n", look: "input { color: red }\n"}
    now = {
        app_file: "new\n",
        field: 'const f = <p className="k-field" />;\n',
        look: '@import "./kit/kit.css";\n',
        parts: ".k-field { color: blue }\n",
    }
    (tmp_path / "own").mkdir()
    done, _ = _update(tmp_path / "own", before, now, {app_file: "own\n"})
    assert done == Update((parts,), (app_file, field, look))
    (tmp_path / "same").mkdir()
    done, _ = _update(tmp_path / "same", before, now, {})
    assert done.left == ()


def test_a_setting_of_the_servers_needs_its_declaration(tmp_path: Path) -> None:
    web, given = "infra/web.tf", "infra/variables.tf"
    done, _ = _update(
        tmp_path,
        {web: "a = 1\n", given: 'variable "a" {}\n'},
        {web: "a = var.zone\n", given: 'variable "a" {}\nvariable "zone" {}\n'},
        {given: 'variable "b" {}\n'},
    )
    assert done == Update((), (given, web))
