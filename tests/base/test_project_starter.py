"""An app that no starter kit fits gets its first project from agent 16.

A person merges it before anything is built on it. Until then, none of it runs on the
machine that holds the Claude login.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import pytest
from conftest import REPO, RUN, Bench

from factory import cli
from factory.agent_tests import load_cases
from factory.checks import AgentChecks, CheckInput, CodeFacts, load_checks
from factory.code import Code, TestResult, TestRun, new_file
from factory.config import load_factory, load_workflow
from factory.stepfolder import CHECKED, StepFolder
from factory.written_tests import Bench as Trials

PLACEHOLDER = "#!/usr/bin/env bash\n# Nothing yet.\n"
ANY_PARTS = {
    "source": ("src/**",),
    "unit_tests": ("tests/unit/**",),
    "acceptance": ("tests/acceptance/**",),
    "project": ("**",),
}
ANY_COMMANDS = {
    "set_up": "bash scripts/set-up.sh",
    "test": "bash scripts/test.sh",
    "acceptance": "bash scripts/acceptance.sh",
}
STARTER = "project-starter"


@pytest.fixture
def empty(bench: Bench, tmp_path: Path) -> Bench:
    """PropertyOS as a new app of any kind: three scripts that do nothing."""
    repo = tmp_path / "empty-app"
    (repo / "scripts").mkdir(parents=True)
    for name in ("set-up", "test", "acceptance"):
        (repo / "scripts" / f"{name}.sh").write_text(PLACEHOLDER)
    (repo / "README.md").write_text("# PropertyOS\n")
    (repo / ".gitignore").write_text("results/\n__pycache__/\n")
    bench.app = repo
    app = bench.apps[0]
    assert app.code
    code = replace(app.code, parts=ANY_PARTS, commands=ANY_COMMANDS)
    bench.apps = (replace(app, code=code), *bench.apps[1:])
    bench.reload()
    return bench


def play(bench: Bench, run: str = RUN, **moves: Any) -> None:
    """A small fix on the app, with what the first project's script writes to."""
    log = str(bench.scenario.with_suffix(".setup"))
    starter = {"log": log, **moves.pop("starter", {})}
    bench.play({STARTER: [starter, starter, starter], **moves}, type="small_fix")
    bench.start(run)


def set_ups(bench: Bench) -> list[str]:
    """Where the first project's set-up script ran, and which source it saw."""
    path = bench.scenario.with_suffix(".setup")
    return path.read_text().splitlines() if path.is_file() else []


def on_the_agents_machine(bench: Bench) -> list[str]:
    return [line for line in set_ups(bench) if line.startswith(f"{bench.step}/")]


def names(bench: Bench, run: str = RUN) -> list[str]:
    return [step.name for step in bench.state(run).route]


def test_the_first_project_comes_before_the_tests(empty: Bench) -> None:
    play(empty)
    state = empty.go()
    assert state.waiting and (state.waiting.kind, state.waiting.what) == (
        "gate",
        "gate-0",
    )
    assert names(empty)[1:4] == [STARTER, "gate-0", "test-designer"]
    pull = empty.pulls[-1]
    assert pull.title.startswith("First project: ")
    assert "scripts/set-up.sh" in pull.patch
    assert "`/approve gate-0` merges it" in pull.body
    # It was set up once, on the machine without any login, and never beside the agent.
    assert set_ups(empty) and not on_the_agents_machine(empty)


def test_after_the_merge_the_work_goes_on_as_in_any_app(empty: Bench) -> None:
    play(empty)
    empty.go()
    empty.approve("gate-0")
    assert (empty.app / "scripts" / "test.sh").read_text().count("run_tests") == 1
    state = empty.go()
    assert state.waiting and state.waiting.what == "gate-3"
    assert names(empty).count(STARTER) == 1
    # Now it is merged code, so it may be set up beside an agent. The Builder's change,
    # which the Verifier gets too, is never there at that moment.
    assert on_the_agents_machine(empty)
    assert not [line for line in on_the_agents_machine(empty) if "all.txt" in line]


def test_the_next_request_on_the_app_has_no_first_project(empty: Bench) -> None:
    play(empty)
    empty.go()
    empty.approve("gate-0")
    empty.go()
    empty.start("0043-more")
    empty.go("0043-more")
    assert STARTER not in names(empty, "0043-more")


@pytest.mark.parametrize(
    ("starter", "said"),
    [
        ({"set_up": "echo no package of that name; exit 1"}, "can't be set up"),
        ({"acceptance": "true"}, "`bash scripts/acceptance.sh` has to run at least"),
    ],
)
def test_a_first_project_that_does_not_work_comes_back(
    empty: Bench, starter: dict[str, str], said: str
) -> None:
    play(empty, starter=starter)
    empty.one_step()
    empty.one_step()
    attempt = empty.state().attempts[-1]
    assert (attempt.agent, attempt.outcome) == (STARTER, "failed")
    assert said in " ".join(attempt.problems)
    # The second try starts from the first one's files, and runs none of them here.
    empty.one_step()
    assert not on_the_agents_machine(empty)


@pytest.mark.parametrize(
    "name", [".github/workflows/steal.yml", "CLAUDE.md", ".claude/settings.json"]
)
def test_the_first_project_cannot_steer_github_or_an_ai(
    empty: Bench, name: str
) -> None:
    play(empty, starter={"also_writes": [f"app/{name}"]})
    state = empty.go()
    assert state.status == "stopped" and not empty.pulls
    attempt = state.attempts[-1]
    assert attempt.agent == STARTER
    assert "changed files it may not change" in attempt.problems[0]


def test_an_app_from_a_starter_kit_gets_no_first_project(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    assert STARTER not in names(bench)


def test_the_scripts_are_locked_for_every_agent_after_the_merge(empty: Bench) -> None:
    play(empty, builder=[{"also_writes": ["app/scripts/test.sh"]}])
    empty.go()
    empty.approve("gate-0")
    state = empty.go()
    assert state.status == "stopped"
    assert "scripts/test.sh" in state.attempts[-1].problems[0]


def test_its_test_cases_can_be_played_from_an_empty_app(
    bench: Bench, tmp_path: Path
) -> None:
    """With the stand-in: this proves the way to the cases, not the agent."""
    for name in ("starters/any", "tests/project-starter"):
        shutil.copytree(REPO / name, bench.home / name)
    for name in ("packs", "rules"):
        shutil.copytree(REPO / ".factory" / name, bench.home / ".factory" / name)
    shutil.copy(REPO / ".factory" / "apps.yaml", bench.home / ".factory")
    bench.reload()
    # The kit wants the reports under reports/, not where the tiny app puts them.
    bench.play({STARTER: [{"reports": "reports"}]})
    factory = load_factory(bench.home)
    workflow = load_workflow(factory, bench.home / ".factory" / "workflow.yaml")
    wanted = load_cases(factory, STARTER).only("service-without-screens")
    cases, apps, shop = cli.open_empty_app(bench.home, wanted, bench.apps)
    assert cli.writes_first_project(factory, wanted)
    out = tmp_path / "out"
    played = Trials(factory, workflow, apps, bench.claude, out, shop)
    entry = played.play(cases, cases.cases[0], 10)
    assert (entry["status"], entry["note"]) == ("done", "")
    assert "09-change.patch" not in entry["files"]
    assert "16-change.patch" in entry["files"]


CHECKS = cast(AgentChecks, load_checks(load_factory(REPO), STARTER))
GOOD = TestRun(0, (TestResult("start.opens", "passed"),), "")
SCRIPTS = ("scripts/set-up.sh", "scripts/test.sh", "scripts/acceptance.sh")
PARTS = ("What it is", "How it is laid out", "Packages")
WORDS = "".join(
    f"## {name}\nA word.\n\n" for name in (*PARTS, "What to look at before you merge")
)


def checked(tmp_path: Path, runs: tuple[TestRun, ...], words: str = WORDS) -> str:
    """What the fixed checks say about a project with all three scripts written."""
    (tmp_path / "07-first-project.md").write_text(words)
    code = CodeFacts({script: "+x" for script in SCRIPTS}, runs)
    given = CheckInput({"status": "done"}, tmp_path, (), False, code=code)
    return " ".join(
        finding.text for finding in CHECKS.check(given) if finding.kind == "fix"
    )


def test_a_project_whose_commands_work_passes(tmp_path: Path) -> None:
    assert checked(tmp_path, (GOOD, GOOD)) == ""


def test_the_person_who_merges_it_needs_the_whole_note(tmp_path: Path) -> None:
    said = checked(tmp_path, (GOOD, GOOD), "## What it is\nA service.\n")
    assert '"## What to look at before you merge"' in said
    assert '"## What it is"' not in said


def test_a_failing_test_is_named(tmp_path: Path) -> None:
    failed = TestRun(1, (TestResult("start.opens", "failed", "no page"),), "")
    assert "start.opens fails: no page" in checked(tmp_path, (GOOD, failed))


def test_scripts_that_were_not_written_are_named(tmp_path: Path) -> None:
    (tmp_path / "07-first-project.md").write_text(WORDS)
    code = CodeFacts({"src/a.py": "+x"}, (GOOD, GOOD))
    given = CheckInput({"status": "done"}, tmp_path, (), False, code=code)
    said = [finding.text for finding in CHECKS.check(given)]
    assert "app/scripts/set-up.sh is still the empty one." in said[0]


LOCK = json.dumps(
    {
        "lockfileVersion": 3,
        "packages": {
            "": {},
            "node_modules/a": {
                "resolved": "https://registry.npmjs.org/a/-/a-1.0.0.tgz"
            },
        },
    },
    indent=2,
)


def test_the_first_project_keeps_the_lock_files(
    empty: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = {
        "package-lock.json": LOCK,
        "../outside/package-lock.json": LOCK,
        "web/package-lock.json": LOCK.replace("registry.npmjs.org", "evil.example"),
    }
    kept = StepFolder.locks

    def locks(folder: StepFolder) -> dict[str, str]:
        order = folder.order().code
        if order and order.fresh:
            data = folder.path / CHECKED
            text = json.loads(data.read_text(encoding="utf-8"))
            data.write_text(json.dumps({**text, "locks": found}), encoding="utf-8")
        return kept(folder)

    monkeypatch.setattr(StepFolder, "locks", locks)
    play(empty)
    empty.go()

    patch = empty.pulls[-1].patch
    assert "+++ b/package-lock.json" in patch
    assert "outside" not in patch and "evil.example" not in patch
    empty.approve("gate-0")
    assert (empty.app / "package-lock.json").read_text() == LOCK


def test_a_lock_file_is_added_the_way_it_was_made(tmp_path: Path) -> None:
    for number, text in enumerate(("{}\n", "{\n}", "a\n\nb\n")):
        app = tmp_path / str(number) / "app"
        app.mkdir(parents=True)
        patch = tmp_path / f"{number}.patch"
        patch.write_text(new_file("package-lock.json", text), encoding="utf-8")

        Code(app, tmp_path / str(number) / "history").apply(patch)

        assert (app / "package-lock.json").read_text(encoding="utf-8") == text


def test_the_files_that_put_it_online_are_the_factorys(tmp_path: Path) -> None:
    (tmp_path / "07-first-project.md").write_text(WORDS)
    code = CodeFacts({name: "+x" for name in (*SCRIPTS, "infra/app.tf")}, (GOOD, GOOD))
    given = CheckInput({"status": "done"}, tmp_path, (), False, code=code)
    said = [finding.text for finding in CHECKS.check(given) if finding.kind == "fix"]
    assert said == ["app/infra/app.tf is the factory's. Put it back as it was."]
