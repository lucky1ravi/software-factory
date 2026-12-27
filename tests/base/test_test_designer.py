"""Agent 7: the checks on its tests and tables, and the bench with a real app."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
import yaml
from conftest import REPO, TINY_APP, Bench, write_apps

from factory import cli
from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, load_checks
from factory.code import TestResult, TestRun
from factory.config import load_factory, load_workflow
from factory.errors import ConfigError
from factory.known_apps import load_known_app
from factory.written_tests import Bench as Player
from factory.written_tests import WrittenReport, score_written

FACTORY = load_factory(REPO)
AGENT_7 = "test-designer"
PLAN, HELD_OUT = "07-test-plan.md", "07-held-out.md"
FOLDER = "tests/acceptance"
# A test that is too weak: it passes with every change.
WEAK = """diff --git a/tests/acceptance/menu.test b/tests/acceptance/menu.test
new file mode 100644
--- /dev/null
+++ b/tests/acceptance/menu.test
@@ -0,0 +1 @@
+req_1_b_keeps_the_menu: menu
"""
CHANGED = {f"{FOLDER}/{name}": "" for name in ("list.test", "heldout/more.test")}
LIST, MENU, MORE = (
    TestResult("list: req_1_a_shows_the_list", "failed", "list is missing"),
    TestResult("list: req_1_b_keeps_the_menu", "passed"),
    TestResult("more: req_1_a_shows_another_list", "failed", "list is missing"),
)


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The two documents for three tests, which pass every check."""
    monkeypatch.chdir(tmp_path)
    shutil.copytree(TINY_APP, tmp_path / "app")
    lines = "req_1_a_shows_the_list: list\nreq_1_b_keeps_the_menu: menu\n"
    more = {"heldout/more.test": "req_1_a_shows_another_list: list\n"}
    stand_in.test_design({"list.test": lines}, more)
    return tmp_path


def run_of(*tests: TestResult) -> TestRun:
    """What the second machine reports."""
    return TestRun(1, tests, "the log")


def problems(
    folder: Path,
    *runs: TestRun,
    changed: dict[str, str] | None = None,
    status: str = "done",
) -> str:
    """What the checks say. Without runs, the tests did as the tables say."""
    checks = load_checks(FACTORY, AGENT_7)
    assert checks is not None
    facts = CodeFacts(
        CHANGED if changed is None else changed,
        runs or (run_of(LIST, MENU, MORE),) * 3,
    )
    given = CheckInput({"status": status}, folder, (), False, code=facts)
    return "\n".join(finding.text for finding in checks.check(given))


def test_good_tests_pass(folder: Path) -> None:
    assert problems(folder) == ""


@pytest.mark.parametrize(
    ("line", "named"),
    [
        ('Files.readString(Path.of("..", "compose.yaml"))', "compose.yaml"),
        ("readFileSync('../README.md')", "README.md"),
        ('open(".env.example")', ".env.example"),
        ('expect(screen.getByText("Read the README.md first"))', ""),
    ],
)
def test_no_test_may_need_a_file_the_builder_cannot_change(
    folder: Path, line: str, named: str
) -> None:
    name = next(iter(CHANGED))
    said = problems(folder, changed={**CHANGED, name: f"\n@@ -0,0 +1 @@\n+{line}\n"})
    assert (f"{name} reads {named}," in said) if named else said == ""


def test_a_question_needs_no_tests(folder: Path) -> None:
    (folder / PLAN).unlink()
    assert problems(folder, status="needs_answer") == ""


@pytest.mark.parametrize(
    ("name", "old", "new", "problem"),
    [
        (PLAN, "## Not tested\nNone", "", 'needs text under "## Not tested"'),
        (PLAN, "| fails: not", "| later: not", '"Today" must start with'),
        (PLAN, "| fails: not", "| passes: not", 'should be "passes" today, but it'),
        (PLAN, "| passes: stays", "| fails: stays", 'should be "fails" today, but it'),
        (PLAN, "list.req_1_a", "list.req_1_a_x", "in a table, but no such test ran"),
        (PLAN, "| REQ-1.a | `list", "| REQ-1.b | `list", "must start with that check"),
        (PLAN, "- REQ-1.b: Given", "- REQ-1.c: Given", "REQ-1.c has no test"),
        (PLAN, "- REQ-1.b: Given", "- REQ-1.c: Given", "but there is no such check"),
        (PLAN, "### REQ-1: Show", "Show", 'needs requirements such as "### REQ-1'),
        (PLAN, "\nNone\n", "\nSee more.test\n", "mentions more.test"),
        (HELD_OUT, "`more.req", "`less.req", "isn't in 07-test-plan.md or"),
    ],
)
def test_each_rule_for_the_documents(
    folder: Path, name: str, old: str, new: str, problem: str
) -> None:
    text = (folder / name).read_text(encoding="utf-8")
    assert old in text
    (folder / name).write_text(text.replace(old, new), encoding="utf-8")
    assert problem in problems(folder)


def test_a_check_without_a_test_needs_a_reason(folder: Path) -> None:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8")
    text = text.replace("- REQ-1.b: Given", "- REQ-1.c: Paper.\n- REQ-1.b: Given")
    plan.write_text(text, encoding="utf-8")
    assert "REQ-1.c has no test" in problems(folder)
    plan.write_text(text.replace("\nNone\n", "\n- REQ-1.c: look at it.\n"))
    assert problems(folder) == ""


def test_the_requirements_count_if_there_are_any(folder: Path) -> None:
    prd = stand_in.PRD.format(words="x", suggested="")
    (folder / "02-prd.md").write_text(prd.replace("REQ-1.b", "REQ-1.d"))
    assert "REQ-1.d has no test" in problems(folder)


def test_the_results_must_be_steady(folder: Path) -> None:
    lucky = TestResult(LIST.name, "passed")
    runs = [run_of(LIST, MENU, MORE), run_of(lucky, MENU, MORE)]
    assert "different results on the same code" in problems(folder, *runs)
    skipped = TestResult(MENU.name, "skipped")
    assert "was skipped" in problems(folder, run_of(LIST, skipped, MORE))


def test_tests_from_earlier_changes_need_no_row(folder: Path) -> None:
    # The app keeps the acceptance tests of merged changes, and they run again.
    old = TestResult("first: req_9_a_was_here_before", "passed")
    off = TestResult("first: req_9_b_switched_off", "skipped")
    assert problems(folder, run_of(LIST, MENU, MORE, old, off)) == ""


def test_tests_that_never_ran_are_no_tests(folder: Path) -> None:
    assert "It says: the log" in problems(folder, run_of())
    assert "There are no tests yet" in problems(folder, changed={})


def test_tests_that_all_pass_show_nothing(folder: Path) -> None:
    passed = [TestResult(test.name, "passed") for test in (LIST, MENU, MORE)]
    assert "so they don't show what is wrong" in problems(folder, run_of(*passed))


def test_one_test_with_several_values_is_one_row(folder: Path) -> None:
    rounds = [
        TestResult(f"{LIST.name}(int)[1]", "passed"),
        TestResult(f"{LIST.name}(int)[2]", "failed", "2 is wrong"),
    ]
    assert problems(folder, run_of(*rounds, MENU, MORE)) == ""


def test_one_of_five_tests_is_held_back(folder: Path) -> None:
    names = [f"req_1_a_{letter}" for letter in "vwxyz"]
    stand_in.test_design({"list.test": "".join(f"{n}: list\n" for n in names)}, {})
    run = run_of(*(TestResult(f"list: {name}", "failed") for name in names))
    plan = (folder / PLAN).read_text(encoding="utf-8")
    (folder / PLAN).write_text(plan.replace("- REQ-1.b", "- Later"), encoding="utf-8")
    one = {f"{FOLDER}/list.test": ""}
    assert "Hold back 1 of the 5 tests" in problems(folder, run, changed=one)
    twin = {**one, f"{FOLDER}/heldout/list.test": ""}
    assert "Two files are called list.test" in problems(folder, run, changed=twin)


def test_it_corrects_its_own_tests(bench: Bench) -> None:
    wrong = {"tests": {"list.test": "req_1_a_keeps_the_menu: menu\n"}, "held_out": {}}
    bench.play({AGENT_7: [wrong, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    outcomes = [a.outcome for a in state.attempts if a.agent == AGENT_7]
    assert outcomes == ["failed", "passed"]
    second = bench.last_seen(AGENT_7)
    assert "app/tests/acceptance/list.test" in second["files"]
    assert "don't show what is wrong" in second["prompt"]


# The bench with a real app


@pytest.fixture
def known(bench: Bench, tmp_path: Path) -> Bench:
    """The tiny app as a known app, with one bug: its list is gone."""
    app = tmp_path / "public"
    shutil.copytree(TINY_APP, app)
    (app / "src" / "more.txt").write_text("list empty\n")

    def git(*words: str) -> str:
        settings = ("-c", "user.name=x", "-c", "user.email=x@x")
        done = subprocess.run(
            ["git", *settings, *words], cwd=app, check=True, capture_output=True
        )
        return done.stdout.decode()

    git("init", "--quiet")
    git("add", ".")
    git("commit", "--quiet", "-m", "It works")
    version = git("rev-parse", "HEAD").strip()
    (app / "src" / "more.txt").unlink()
    (app / "tests" / "menu.test").write_text("")
    folder = bench.home / "tests" / "apps" / "PropertyOS"
    folder.mkdir(parents=True)
    (folder / "no-list.patch").write_text(git("diff"))
    (folder / "proof.test").write_text("the_list_is_back: list\n")
    raw = {
        "repo": str(app),
        "version": version,
        "proof": "proof.test",
        "proof_goes_to": "tests/proof.test",
        "reports": {"no-list": "# The list is gone\n\nIt was there yesterday.\n"},
    }
    (folder.parent / "PropertyOS.yaml").write_text(yaml.safe_dump(raw))
    write_apps(bench.home)
    return bench


def score(bench: Bench, agent: str, *moves: dict[str, Any]) -> WrittenReport:
    """Play the case of the tiny app with one agent."""
    bench.play({agent: list(moves)})
    folder = bench.home / "tests" / agent
    folder.mkdir()
    files = {PLAN: "# Plan\n"}
    if agent == "builder":
        files["07-acceptance.patch"] = WEAK
    case = {"id": "one", "bug": "no-list", "files": files}
    marks = {"known": 1, "wrong": 0}
    cases = {"ready_when": marks, "app": "PropertyOS", "cases": [case]}
    (folder / "cases.yaml").write_text(yaml.safe_dump(cases))
    factory = bench.engine.factory
    loaded = load_cases(factory, agent)
    workflow = load_workflow(factory, bench.home / ".factory" / "workflow.yaml")
    # On GitHub, the folder is given as a relative path.
    out = Path(os.path.relpath(bench.home.with_name("out")))
    shop = cli.open_workshop(factory, loaded, bench.apps, out)
    player = Player(factory, workflow, bench.apps, bench.claude, out, shop)
    return score_written(loaded, json.loads(json.dumps(player.play_all(loaded, 9))))


def test_new_tests_must_pass_in_the_app_that_works(known: Bench) -> None:
    report = score(known, AGENT_7)
    assert report.ready, report.text()
    seen = known.last_seen(AGENT_7)
    assert {"00-request.md", "01-intake.yaml", "code-map.md"} <= set(seen["files"])
    assert "app/src/more.txt" not in seen["files"]


def test_tests_for_the_wrong_thing_do_not_count(known: Bench) -> None:
    tests = {"tests": {"list.test": "req_1_a_x: blue\nreq_1_b_y: empty\n"}}
    report = score(known, AGENT_7, tests)
    assert not report.ready
    assert "blue is missing" in report.text()


@pytest.mark.parametrize(("words", "good"), [("list", True), ("something", False)])
def test_a_change_is_judged_by_tests_that_nobody_saw(
    known: Bench, words: str, good: bool
) -> None:
    report = score(known, "builder", {"words": words})
    assert report.ready == good
    assert ("the_list_is_back" in report.text()) != good
    assert "app/tests/proof.test" not in known.last_seen("builder")["files"]


def test_a_wording_that_no_report_gives_decides_nothing(known: Bench) -> None:
    settings = known.home / "tests" / "apps" / "PropertyOS.yaml"
    raw = yaml.safe_load(settings.read_text())
    settings.write_text(
        yaml.safe_dump({**raw, "undecided": ["proof: the_list_is_back"]})
    )
    assert score(known, "builder", {"words": "something"}).ready


def test_every_known_bug_has_a_report_and_a_patch(known: Bench) -> None:
    app = load_known_app(FACTORY, "smart-queue")
    assert len(app.reports) == 10
    proof = app.proof.read_text(encoding="utf-8")
    assert proof.count("@Test") == len(app.reports)
    for bug in app.reports:
        assert app.files(bug)["00-request.md"].startswith("# ")
        assert "diff --git a/backend/src/main/" in app.patch(bug).read_text()
    (known.home / "tests" / "apps" / "PropertyOS" / "no-list.patch").unlink()
    with pytest.raises(ConfigError, match="no patch"):
        load_known_app(known.engine.factory, "PropertyOS")


def test_the_two_sets_have_every_bug_once() -> None:
    sets = [load_cases(FACTORY, AGENT_7, name) for name in ("cases", "held-back")]
    bugs = [case.bug for cases in sets for case in cases.cases]
    assert sorted(filter(None, bugs)) == sorted(
        load_known_app(FACTORY, "smart-queue").reports
    )


def test_a_design_for_agent_7_is_complete_and_gives_it_more_money(known: Bench) -> None:
    cases = load_cases(FACTORY, AGENT_7, "designs")
    files = cases.cases[0].files
    assert {"02-prd.md", "05-architecture.md", "05-data-model.md"} <= files.keys()
    folder = known.home / "tests" / AGENT_7
    folder.mkdir()
    case = {"id": "big", "files": {name: files[name] for name in sorted(files)}}
    marks = {"known": 0, "wrong": 0}
    raw = {"ready_when": marks, "app": "PropertyOS", "cases": [case]}
    (folder / "cases.yaml").write_text(yaml.safe_dump(raw))
    factory = known.engine.factory
    loaded = load_cases(factory, AGENT_7)
    workflow = load_workflow(factory, known.home / ".factory" / "workflow.yaml")
    out = known.home.with_name("out")
    shop = cli.open_workshop(factory, loaded, known.apps, out)
    known.play({})
    player = Player(factory, workflow, known.apps, known.claude, out, shop)
    entry = player.play_all(loaded, 9)["big"]
    assert entry["attempts"][0]["limit_usd"] == factory.agents[AGENT_7].usd["M"]


@pytest.mark.parametrize("front", ["`list.test` `", "`list: ", "list.test: "])
def test_a_table_may_put_the_file_in_front_of_the_title(
    folder: Path, front: str
) -> None:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8")
    changed = text.replace("`list.req_1_a", f"{front}req_1_a")
    plan.write_text(changed, encoding="utf-8")
    assert problems(folder) == ""


def test_a_table_may_name_the_test_file_with_its_folders(folder: Path) -> None:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8")
    assert "`list.req_1_a" in text
    with_folders = text.replace("`list.req_1_a", "`src/acceptance/list.req_1_a")
    plan.write_text(with_folders, encoding="utf-8")
    assert problems(folder) == ""


def test_a_table_may_give_a_java_class_with_its_package(folder: Path) -> None:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8")
    plan.write_text(
        text.replace("`list.req_1_a", "`acceptance.list.req_1_a"), encoding="utf-8"
    )
    assert problems(folder) == ""


@pytest.mark.parametrize("front", ["list.test ", "list.test: "])
def test_a_table_may_leave_out_the_blocks_around_a_screen_test(
    folder: Path, front: str
) -> None:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8")
    title = "req_1_a shows the list (all of it)"
    assert "`list.req_1_a_shows_the_list`" in text
    text = text.replace("`list.req_1_a_shows_the_list`", f"`{front}{title}`")
    plan.write_text(text, encoding="utf-8")
    run = run_of(TestResult(f"list: home page > {title}", "failed", "gone"), MENU, MORE)

    assert problems(folder, run, run, run) == ""
