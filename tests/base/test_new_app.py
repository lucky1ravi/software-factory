"""A new product from the starter kit: the copy, and what the factory learns."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
from conftest import RAVI, REPO, RUN, Bench

from factory import creating
from factory.cli import main
from factory.config import load_apps, load_factory, load_workflow
from factory.errors import ConfigError
from factory.new_app import KITS, TAKEN, new_app
from factory.pending import code_order
from factory.routes import conditions, for_form
from factory.stepfolder import matches

REPOSITORY = "lucky1ravi/hiring-tracker"


@pytest.fixture
def home(tmp_path: Path) -> Path:
    """A copy of what the factory needs to start a product."""
    home = tmp_path / "factory"
    for name in (".factory", "schemas", "starters/web", "starters/agent"):
        shutil.copytree(
            REPO / name,
            home / name,
            ignore=shutil.ignore_patterns("node_modules", "target", "dist", "reports"),
        )
    shutil.copy(REPO / "roster.yaml", home / "roster.yaml")
    return home


def make(home: Path, target: Path, name: str = "Hiring Tracker") -> None:
    new_app(home, name, REPOSITORY, "Positions: who's waiting on whom", target)


def test_the_copy_carries_the_products_name_and_no_leftovers(
    home: Path, tmp_path: Path
) -> None:
    (home / "starters/web" / ".env").write_text("SECRET=1\n")
    make(home, tmp_path / "new")
    new = tmp_path / "new"
    assert "<title>Hiring Tracker</title>" in (new / "frontend/index.html").read_text()
    settings = (new / "backend/src/main/resources/application.yml").read_text()
    assert "    name: Hiring Tracker\n" in settings
    assert (new / "README.md").read_text().startswith("# Hiring Tracker\n")
    assert (new / ".github/workflows/ci.yml").is_file()
    # Without a history nobody can say which starter this was, so there is no note.
    for name in (".env", "MAP.md", "BRAND.md", TAKEN):
        assert not (new / name).exists()


def test_the_aws_setup_is_named_after_the_product_and_carries_no_secrets(
    home: Path, tmp_path: Path
) -> None:
    infra = home / "starters/web" / "infra"
    (infra / "staging.tfvars").write_text('alarm_email = "me@example.com"\n')
    (infra / "terraform.tfstate").write_text("{}")
    make(home, tmp_path / "new", "Hiring And Bench Tracker")
    new = tmp_path / "new" / "infra"
    # Cut to what AWS allows, without a hyphen at the end.
    assert 'default     = "hiring-and-bench-trac"' in (new / "variables.tf").read_text()
    assert (
        'product           = "hiring-and-bench-trac"'
        in (new / "example.tfvars").read_text()
    )
    assert not (new / "staging.tfvars").exists()
    assert not (new / "terraform.tfstate").exists()


def test_the_factory_can_work_on_the_new_app(home: Path, tmp_path: Path) -> None:
    make(home, tmp_path / "new")
    factory = load_factory(home)
    apps = load_apps(factory, home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Hiring Tracker")
    assert app.repo == REPOSITORY
    assert app.about == "Positions: who's waiting on whom"
    assert "Hiring Tracker is new" in app.guides["code-map.md"]
    assert "React" in app.guides["coding-rules.md"]
    assert "**P1 " in app.guides["industry.md"]
    assert "**H1 " not in app.guides["industry.md"]
    order = code_order(factory.agents["builder"], app)
    screen = "frontend/src/features/x/X.tsx"
    assert matches(screen, order.may_change)
    for guarded in (
        "backend/src/test/java/com/wissen/product/acceptance/ATest.java",
        "frontend/src/acceptance/a.test.tsx",
    ):
        assert matches(guarded, order.locked)
    for never in (
        "backend/pom.xml",
        "frontend/package.json",
        ".github/workflows/ci.yml",
    ):
        assert not matches(never, order.may_change)


@pytest.mark.parametrize(
    ("name", "problem"),
    [("x", "3 to 40"), ("../up", "3 to 40"), ("Smart Queue", "already")],
)
def test_bad_names_are_refused(
    home: Path, tmp_path: Path, name: str, problem: str
) -> None:
    with pytest.raises(ConfigError, match=problem):
        make(home, tmp_path / "new", name)
    assert not (tmp_path / "new").exists()


def test_nothing_is_written_over(home: Path, tmp_path: Path) -> None:
    (tmp_path / "new").mkdir()
    (tmp_path / "new" / "mine.txt").write_text("keep")
    with pytest.raises(ConfigError, match="isn't empty"):
        make(home, tmp_path / "new")
    make(home, tmp_path / "other")
    with pytest.raises(ConfigError, match="already"):
        make(home, tmp_path / "third")


def test_the_command_makes_the_copy(home: Path, tmp_path: Path) -> None:
    words = ["--home", str(home), "new-app", "--name", "Desk", "--repo", "a/desk"]
    assert main([*words, "--about", "Desks", "--to", str(tmp_path / "desk")]) == 0
    assert (tmp_path / "desk" / "compose.yaml").is_file()


def test_a_product_can_take_the_duties_of_its_field(home: Path, tmp_path: Path) -> None:
    new_app(
        home,
        "Hiring Tracker",
        REPOSITORY,
        "Positions",
        tmp_path / "new",
        ["hiring", "personal-data"],
    )
    apps = load_apps(load_factory(home), home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Hiring Tracker")
    assert [path.stem for path in app.packs] == ["personal-data", "hiring"]
    assert "**H1 " in app.guides["industry.md"]


def test_an_unknown_pack_is_refused_before_anything_is_written(
    home: Path, tmp_path: Path
) -> None:
    with pytest.raises(ConfigError, match="There is no pack named banking"):
        new_app(home, "Bank", REPOSITORY, "Money", tmp_path / "new", ["banking"])
    assert not (tmp_path / "new").exists()


def test_an_agent_is_made_from_the_agent_kit(home: Path, tmp_path: Path) -> None:
    (home / "starters/agent" / "record.jsonl").write_text("{}\n")
    new = tmp_path / "new"
    new_app(home, "Policy Helper", "a/policy", "Policies", new, kind="agent")
    assert (new / "README.md").read_text().startswith("# Policy Helper\n")
    assert (new / "agent" / "loop.py").is_file()
    assert (new / ".github/workflows/scores.yml").is_file()
    assert not (new / "record.jsonl").exists()
    assert not (new / "MAP.md").exists()
    apps = load_apps(load_factory(home), home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Policy Helper")
    assert app.security_review == "always"
    assert app.brand is None
    assert [path.stem for path in app.packs] == ["ai-agent", "personal-data"]
    assert "**A2 " in app.guides["industry.md"]


def test_the_builder_of_an_agent_cannot_move_its_limits(
    home: Path, tmp_path: Path
) -> None:
    new_app(home, "Helper", "a/b", "Help", tmp_path / "new", kind="agent")
    apps = load_apps(load_factory(home), home / ".factory" / "apps.yaml")
    code = next(app for app in apps if app.name == "Helper").code
    assert code is not None
    writable = [part for patterns in code.parts.values() for part in patterns]
    for kept in ("limits.yaml", "evals/thresholds.yaml", "requirements.txt"):
        assert not matches(kept, writable), kept
    assert matches("agent/loop.py", code.parts["source"])


def test_an_unknown_kit_is_refused(home: Path, tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="There is no kit named phone"):
        new_app(home, "Helper", "a/b", "Help", tmp_path / "new", kind="phone")


@pytest.mark.parametrize("route", ["change", "small_fix"])
def test_every_change_to_an_agent_gets_the_security_review(route: str) -> None:
    workflow = load_factory(REPO)
    steps = load_workflow(workflow, REPO / ".factory" / "workflow.yaml").routes[route]
    form: dict[str, list[str]] = {"changes": [], "touches": []}

    def reviews(always: bool) -> int:
        kept = for_form(steps, conditions(form, always))
        flat = [one for step in kept for one in (step.steps or (step,))]
        return sum(
            one.name == "security-reviewer" and one.reviews == "builder" for one in flat
        )

    assert (reviews(always=False), reviews(always=True)) == (0, 1)


def test_every_agent_that_gets_the_duties_is_told_what_they_are() -> None:
    factory = load_factory(REPO)
    for name, agent in factory.agents.items():
        given = "industry.md" in (*agent.needs, *agent.also)
        skill = REPO / "skills" / name / "SKILL.md"
        told = skill.is_file() and "`industry.md`" in skill.read_text(encoding="utf-8")
        assert given == told or name == "handover-learning", name


def test_a_product_can_be_one_page(home: Path, tmp_path: Path) -> None:
    shutil.copytree(
        REPO / "starters/page",
        home / "starters/page",
        ignore=shutil.ignore_patterns("node_modules", "dist", "reports"),
    )
    new = tmp_path / "new"
    new_app(home, "Trial Sums", "a/loans", "Loans", new, kind="page")
    assert "<title>Trial Sums</title>" in (new / "frontend/index.html").read_text(
        encoding="utf-8"
    )
    assert (new / ".github/workflows/release.yml").is_file()
    assert (new / "frontend/src/acceptance/.gitkeep").is_file()
    assert not (new / "frontend/node_modules").exists()
    factory = load_factory(home)
    apps = load_apps(factory, home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Trial Sums")
    assert "No server and no database" in app.guides["code-map.md"]
    order = code_order(factory.agents["builder"], app)
    assert matches("frontend/src/features/x/X.tsx", order.may_change)
    assert matches("frontend/src/acceptance/a.test.tsx", order.locked)
    assert not matches("frontend/package.json", order.may_change)


def test_a_product_can_be_of_any_kind(home: Path, tmp_path: Path) -> None:
    shutil.copytree(REPO / "starters/any", home / "starters/any")
    new = tmp_path / "new"
    new_app(home, "Night Loader", "a/loader", "Loads files", new, kind="any")
    assert (new / "README.md").read_text(encoding="utf-8").startswith("# Night Loader")
    assert (new / "scripts" / "test.sh").is_file()
    assert (new / ".github/workflows/ci.yml").is_file()
    assert not (new / "FACTORY.yaml").exists()
    # What puts it online carries its name, and is locked against the first project.
    assert 'default     = "night-loader"' in (new / "infra/variables.tf").read_text(
        encoding="utf-8"
    )
    factory = load_factory(home)
    apps = load_apps(factory, home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Night Loader")
    # The agent of the first project may write almost anything, but not what would
    # steer GitHub or an AI.
    order = code_order(factory.agents["project-starter"], app)
    assert order.fresh and order.merged_set_up
    assert matches("scripts/set-up.sh", order.may_change)
    assert matches(".github/workflows/x.yml", order.locked)
    assert matches("sub/CLAUDE.md", order.locked)
    # The Builder of the same app writes source and unit tests, never the scripts.
    later = code_order(factory.agents["builder"], app)
    assert not later.fresh and later.merged_set_up
    assert matches("src/a/B.java", later.may_change)
    assert not matches("scripts/set-up.sh", later.may_change)
    assert not matches("pom.xml", later.may_change)


def test_the_scripts_of_the_empty_kit_do_nothing_until_an_agent_writes_them() -> None:
    for name in ("set-up", "test", "acceptance"):
        script = REPO / "starters/any" / "scripts" / f"{name}.sh"
        lines = script.read_text(encoding="utf-8").splitlines()
        runs = [line for line in lines if line and not line.startswith("#")]
        assert runs == ["set -euo pipefail"], name


def test_a_product_can_be_an_android_app(home: Path, tmp_path: Path) -> None:
    shutil.copytree(
        REPO / "starters/android",
        home / "starters/android",
        ignore=shutil.ignore_patterns("build", ".gradle", ".kotlin"),
    )
    new = tmp_path / "new"
    new_app(home, "Trial Sums", "a/loans", "Loans", new, kind="android")
    strings = new / "app/src/main/res/values/strings.xml"
    assert '<string name="app_name">Trial Sums</string>' in strings.read_text(
        encoding="utf-8"
    )
    for name in ("gradlew", "gradle/wrapper/gradle-wrapper.jar"):
        assert (new / name).is_file()
    assert (new / "app/src/test/java/acceptance/.gitkeep").is_file()
    factory = load_factory(home)
    apps = load_apps(factory, home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Trial Sums")
    assert "Kotlin for Android" in app.guides["coding-rules.md"]
    order = code_order(factory.agents["builder"], app)
    source = "app/src/main/java/com/example/product/tasks/Task.kt"
    assert matches(source, order.may_change)
    assert matches("app/src/test/java/acceptance/AddTaskTest.kt", order.locked)
    assert not matches("app/build.gradle.kts", order.may_change)
    assert (order.java, order.results) == (21, "app/build/test-results/**/*.xml")


def test_the_kit_and_the_screen_offer_the_same_kinds() -> None:
    screen = (REPO / "web/src/components/AppKind.tsx").read_text(encoding="utf-8")
    assert set(re.findall(r'\bid: "([a-z]+)"', screen)) == set(creating.KINDS)
    assert set(creating.KINDS) <= set(KITS)


@pytest.mark.parametrize(
    ("kind", "given"), [("One web page, no server", True), ("", False)]
)
def test_the_design_is_told_what_a_new_app_starts_as(
    bench: Bench, kind: str, given: bool
) -> None:
    shutil.copytree(
        REPO / "starters/page",
        bench.home / "starters/page",
        ignore=shutil.ignore_patterns("node_modules", "dist", "reports"),
    )
    request = "A bill splitter."
    if kind:
        request += (
            f"\n\n### New app name\n\nBill Splitter\n\n### New app kind\n\n{kind}\n"
        )
    bench.play({}, type="new_product", app=None, size="M")
    bench.engine.start(RUN, request, RAVI, "a test")
    bench.one_step()

    told = bench.records.folder(RUN) / "starter.md"
    assert told.is_file() == given
    if given:
        assert told.read_text("utf-8").startswith("# Bill Splitter today")


def test_setting_up_names_no_test_that_a_task_could_remove() -> None:
    """Setup once ran one test by name, and broke when a task removed that sign-in."""
    for file in (
        REPO / "starters/web" / "FACTORY.yaml",
        REPO / ".factory" / "apps.yaml",
    ):
        text = file.read_text(encoding="utf-8")
        assert "-Dtest=TotpTest" not in text, file
        assert '"-Dtest=*Test#noSuchMethod"' in text, file
