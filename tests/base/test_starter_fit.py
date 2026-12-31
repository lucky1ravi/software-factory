"""A starter's fix that can't work in an app is held back, not half taken."""

from __future__ import annotations

from dataclasses import dataclass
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
    before = {me: "@Component\nclass Me {}\n", users: "class Users {}\n"}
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


@dataclass(frozen=True)
class Case:
    """An app with something of its own, and what the starter changed meanwhile."""

    before: dict[str, str]
    now: dict[str, str]
    own: dict[str, str]
    # Files of the starter that the app has deleted.
    without: tuple[str, ...] = ()
    left: tuple[str, ...] = ()
    changed: tuple[str, ...] = ()


ME, PROFILE = f"{JAVA}/auth/MeController.java", f"{JAVA}/auth/ProfileController.java"
TEAM = f"{JAVA}/account/TeamController.java"
RULES = f"{JAVA}/config/SecurityConfig.java"
SETTINGS = "backend/src/main/resources/application.yml"
ROUTES, PAGE, STYLES = f"{SRC}/App.tsx", f"{SRC}/HistoryPage.tsx", f"{SRC}/index.css"
OWN = f"{SRC}/items/ItemsPage.tsx"
LIST, LOCK = "frontend/package.json", "frontend/package-lock.json"


def controller(name: str, *calls: str, method: str = "one") -> str:
    """A class of the server that answers these addresses."""
    answers = "".join(
        f'    @GetMapping("{call}")\n    String {method}{n}() {{ return ""; }}\n'
        for n, call in enumerate(calls)
    )
    return f"@RestController\nclass {name} {{\n{answers}}}\n"


def rules(*closed: str) -> str:
    """The file that says who may call what."""
    asked = "".join(f'.requestMatchers("{one}").hasRole("ADMIN")\n' for one in closed)
    return f"@Configuration\nclass SecurityConfig {{ {{ http\n{asked}; }} }}\n"


def asking(call: str, own: str = "void a() {}") -> str:
    """A class with a method that both sides change, and another one below it."""
    return f"class Me {{\n    void ask(Door d) {{ {call} }}\n\n    {own}\n}}\n"


def problem(*added: str, first: str = "") -> str:
    """A class to which both sides add something, each at another place."""
    given = "    Problem(int a) {}\n\n    void middle() {}\n\n    void last() {}\n"
    return f"class Problem {{\n{first}{given}{''.join(added)}}}\n"


DOOR = f"{JAVA}/auth/Door.java"
BASE = f"{STEPS}/V1__base.sql"
SHOWS = "const a = 1;\nshow(a);\nshow(a);\nshow(a);\n"
VARIABLES = 'variable "a" {}\n\n\n\nvariable "b" {}\n'
CASES = {
    "a note of its own in the README holds nothing else back": Case(
        {"README.md": "one\n", PAGE: "old();\n"},
        {"README.md": "two\n", PAGE: "fresh();\n"},
        {"README.md": "own\n"},
        left=("README.md",),
        changed=(PAGE,),
    ),
    "one address never has two classes": Case(
        {ME: controller("MeController", "/api/me")},
        {PROFILE: controller("ProfileController", "/api/me")},
        {ME: controller("MeController", "/api/me", "/api/ours")},
        left=(ME, PROFILE),
    ),
    "a class that moved away goes, whatever the app did elsewhere": Case(
        {ME: controller("MeController", "/api/me"), "README.md": "one\n"},
        {
            PROFILE: controller("ProfileController", "/api/me"),
            "README.md": "two\n",
            f"{JAVA}/news/Cleanup.java": "@Component\nclass Cleanup {}\n",
        },
        {
            "README.md": "own\n",
            PAGE: 'ask("/api/me");\n',
            f"{JAVA}/items/Cleanup.java": "@Component\nclass Cleanup {}\n",
        },
        left=("README.md", f"{JAVA}/news/Cleanup.java"),
        changed=(ME, PROFILE),
    ),
    "a class stays while an own page asks what it answers": Case(
        {ME: controller("MeController", "/api/me"), TEAM: "class Team {}\n"},
        {TEAM: "class Team { int a; }\n"},
        {PAGE: 'ask("/api/me");\n'},
        left=(ME,),
        changed=(TEAM,),
    ),
    "a job that nobody calls goes, though the app threw something away": Case(
        {
            f"{JAVA}/auth/Job.java": "@Component\nclass Job {}\n",
            TEAM: "class Team {}\n",
        },
        {TEAM: "class Team { int a; }\n"},
        {},
        without=(TEAM,),
        left=(TEAM,),
        changed=(f"{JAVA}/auth/Job.java",),
    ),
    "in a file with changes of both, only the app's own lines count": Case(
        {ME: asking("d.open(1);"), DOOR: "class Door { void open(int a) {} }\n"},
        {
            ME: asking("d.open(1, 2);"),
            DOOR: "class Door { void open(int a, int b) {} }\n",
        },
        {ME: asking("d.open(1);", "void ours() {}")},
        changed=(ME, DOOR),
    ),
    "an own line that calls what is gone holds the fix back": Case(
        {
            ME: asking("d.near();"),
            DOOR: "class Door { void near() {} void open() {} }\n",
        },
        {ME: asking("d.near(); d.near();"), DOOR: "class Door { void near() {} }\n"},
        {ME: asking("d.near();", "void ours(Door e) { e.open(); }")},
        left=(DOOR,),
        changed=(ME,),
    ),
    "a page waits for the address that it asks": Case(
        {
            PAGE: 'ask("/api/history");\n',
            TEAM: controller("TeamController", "/api/team"),
        },
        {
            PAGE: 'ask("/api/team/years");\n',
            TEAM: controller("TeamController", "/api/team", "/api/team/years"),
        },
        {TEAM: controller("TeamController", "/api/team", method="own")},
        left=(TEAM, PAGE),
    ),
    "an address that an own page asks stays": Case(
        {TEAM: controller("TeamController", "/api/team", "/api/team/old")},
        {TEAM: controller("TeamController", "/api/team")},
        {OWN: 'ask("/api/team/old");\n'},
        left=(TEAM,),
    ),
    "a new address is never open to more people than it should": Case(
        {RULES: rules("/api/team"), TEAM: controller("TeamController", "/api/team")},
        {
            RULES: rules("/api/team/**"),
            TEAM: controller("TeamController", "/api/team", "/api/team/years"),
        },
        {RULES: rules("/api/team", "/api/ours")},
        left=(TEAM, RULES),
    ),
    "a feature that the app threw away gets no new parts": Case(
        {TEAM: controller("TeamController", "/api/team"), PAGE: "old();\n"},
        {
            TEAM: controller("TeamController", "/api/team", "/api/team/roles"),
            f"{JAVA}/account/Roles.java": "class Roles {}\n",
            PAGE: "fresh();\n",
        },
        {},
        without=(TEAM,),
        left=(f"{JAVA}/account/Roles.java", TEAM),
        changed=(PAGE,),
    ),
    "a file that an own page uses stays, though the starter took it away": Case(
        {f"{SRC}/List.tsx": "export const List = 1;\n", PAGE: "old();\n"},
        {PAGE: "fresh();\n"},
        {OWN: 'import { List } from "../List";\nshow(List);\n'},
        left=(f"{SRC}/List.tsx",),
        changed=(PAGE,),
    ),
    "the two lists of libraries go together": Case(
        {LIST: '{"dependencies": {"react": "19"}}\n', LOCK: "{}\n"},
        {
            LIST: '{"dependencies": {"react": "19", "chart": "2"}}\n',
            LOCK: '{"chart": "2"}\n',
            PAGE: 'import { Chart } from "chart";\nshow(Chart);\n',
        },
        {LIST: '{"dependencies": {"react": "19", "ours": "1"}}\n'},
        left=(LOCK, LIST, PAGE),
    ),
    "a class waits for its library": Case(
        {"backend/pom.xml": "<artifactId>web</artifactId>\n", ME: "class Me {}\n"},
        {
            "backend/pom.xml": "<artifactId>web</artifactId>\n"
            "<artifactId>qr</artifactId>\n",
            ME: "import org.qr.Code;\nclass Me { Code code; }\n",
        },
        {"backend/pom.xml": "<artifactId>ours</artifactId>\n"},
        left=("backend/pom.xml", ME),
    ),
    "a class waits for its setting": Case(
        {SETTINGS: "app:\n  name: x\n", ME: "class Me {}\n"},
        {
            SETTINGS: "app:\n  name: x\n  photo-limit: 5\n",
            ME: '@ConfigurationProperties("app")\nrecord Me(int photoLimit) {}\n',
        },
        {SETTINGS: "app:\n  name: ours\n"},
        left=(ME, SETTINGS),
    ),
    "Spring gets one class of a name": Case(
        {},
        {f"{JAVA}/news/Cleanup.java": "@Component\nclass Cleanup {}\n"},
        {f"{JAVA}/items/Cleanup.java": "@Component\nclass Cleanup {}\n"},
        left=(f"{JAVA}/news/Cleanup.java",),
    ),
    "nothing is there twice, though each added it at another place": Case(
        {
            ME: problem(),
            PAGE: SHOWS,
            SETTINGS: "mail:\n  from: a\n  to: b\n  copy: c\n",
            "infra/main.tf": VARIABLES,
        },
        {
            ME: problem("    Problem(int b, final String field) {}\n"),
            PAGE: f"{SHOWS}const late = 2;\n",
            SETTINGS: "mail:\n  from: a\n  to: b\n  copy: c\n  name: d\n",
            "infra/main.tf": f'{VARIABLES}variable "c" {{}}\n',
        },
        {
            ME: problem(first="    Problem(int b, String code) {}\n\n"),
            PAGE: f"const late = 3;\n{SHOWS}",
            SETTINGS: "mail:\n  name: e\n  from: a\n  to: b\n  copy: c\n",
            "infra/main.tf": f'variable "c" {{}}\n{VARIABLES}',
        },
        left=(ME, PAGE, SETTINGS, "infra/main.tf"),
    ),
    "the same name at another place is not twice": Case(
        {
            ME: problem(),
            PAGE: SHOWS,
            SETTINGS: "mail:\n  from: a\nroom:\n  to: b\n  copy: c\n",
        },
        {
            ME: problem("    Problem(int b, String[] names) { int x; }\n"),
            PAGE: f"{SHOWS}if (a) {{ const b = 2; }}\n",
            SETTINGS: "mail:\n  from: a\nroom:\n  to: b\n  copy: c\n  name: d\n",
        },
        {
            ME: problem(first="    Problem(int b, String name) { int x; }\n\n"),
            PAGE: f"const b = 3;\n{SHOWS}",
            SETTINGS: "mail:\n  name: e\n  from: a\nroom:\n  to: b\n  copy: c\n",
        },
        changed=(ME, PAGE, SETTINGS),
    ),
    "a step that the app's databases have taken never changes": Case(
        {BASE: "create table people (id uuid);\n"},
        {BASE: "create table people (id uuid, name text);\n"},
        {},
        left=(BASE,),
    ),
    "a table is made once": Case(
        {f"{STEPS}/V1__base.sql": "create table people (id uuid);\n"},
        {
            f"{STEPS}/V1__base.sql": "create table people (id uuid);\n",
            f"{STEPS}/V9__photos.sql": "create table photos (id uuid);\n",
        },
        {f"{STEPS}/V2__own.sql": "create table photos (id uuid, own int);\n"},
        left=(f"{STEPS}/V9__photos.sql",),
    ),
    "a style that an own page uses stays": Case(
        {STYLES: ".old-box { color: red }\n"},
        {STYLES: ".box { color: red }\n"},
        {OWN: 'const a = <p className="old-box" />;\n'},
        left=(STYLES,),
    ),
    "a link waits for its page": Case(
        {ROUTES: '<Route path="team" />;\n', PAGE: "old();\n"},
        {
            ROUTES: '<Route path="team" />;\n<Route path="profile" />;\n',
            PAGE: '<Link to="/profile">Me</Link>;\n',
        },
        {ROUTES: '<Route path="ours" />;\n'},
        left=(ROUTES, PAGE),
    ),
    "a browser test waits for the words that it looks for": Case(
        {PAGE: "<h1>People</h1>;\n", "e2e/walks.mjs": 'press("Invite");\n'},
        {
            PAGE: "<h1>Add a person</h1>;\n",
            "e2e/walks.mjs": 'press("Add a person");\n',
        },
        {PAGE: "<h1>Our people</h1>;\n"},
        left=("e2e/walks.mjs", PAGE),
    ),
    "a workflow waits for the tool that it runs": Case(
        {".github/workflows/ci.yml": "run: a\n", ME: "class Me {}\n"},
        {
            ".github/workflows/ci.yml": "run: node e2e/scan.mjs\n",
            "e2e/scan.mjs": 'import { Chart } from "./gone";\n',
        },
        {ME: "class Me { int own; }\n"},
        left=(".github/workflows/ci.yml", ME, "e2e/scan.mjs"),
    ),
}


@pytest.mark.parametrize("name", CASES)
def test_a_fix_comes_only_where_it_can_work(tmp_path: Path, name: str) -> None:
    case = CASES[name]
    given = {n: text for n, text in case.before.items() if n not in case.without}
    for folder, files in (
        ("before", case.before),
        ("now", case.now),
        ("app", given | case.own),
    ):
        (tmp_path / folder).mkdir()
        for file, text in files.items():
            path = tmp_path / folder / file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    done = merge(tmp_path / "before", tmp_path / "now", tmp_path / "app")
    assert (sorted(done.left), sorted(done.changed)) == (
        sorted(case.left),
        sorted(case.changed),
    )
    for file in case.left:
        # What is left is as the app had it, to the last letter.
        own = case.own.get(file, given.get(file))
        path = tmp_path / "app" / file
        assert (path.read_text("utf-8") if path.is_file() else None) == own
