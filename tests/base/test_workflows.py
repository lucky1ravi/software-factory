"""The GitHub workflow files keep the rules that only they can keep."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml

from factory.cli import login_suffix
from factory.config import MODELS
from factory.pages import LOOK_MINUTES

REPO = Path(__file__).parents[2]
FOLDER = REPO / ".github" / "workflows"
FILES = sorted(FOLDER.glob("*.yml"))
CLAUDE = {"CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"}
SAYS = 'pytest() { printf "%s\\n" "$@"; }\n'


def load(name: str) -> dict[str, Any]:
    """One workflow file as data."""
    data: dict[str, Any] = yaml.safe_load((FOLDER / name).read_text(encoding="utf-8"))
    return data


def named_steps() -> Iterator[Any]:
    """Every step in every workflow, with a name for the test report."""
    for path in FILES:
        for job, spec in load(path.name)["jobs"].items():
            for number, step in enumerate(spec["steps"], 1):
                yield pytest.param(step, id=f"{path.stem}-{job}-{number}")


STEPS = list(named_steps())


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_no_workflow_names_a_folder_that_was_moved(path: Path) -> None:
    """Nothing else notices: a step fails late, and a check that waits never runs."""
    text = path.read_text(encoding="utf-8")
    works_in = re.findall(r"working-directory:\s*([^\s,}]+)", text)
    assert [one for one in works_in if not (REPO / one).is_dir()] == []
    # YAML reads the word "on" as true.
    events = dict[Any, Any](load(path.name))[True]
    waits = [event for event in events.values() if isinstance(event, dict)]
    waits_for = [one for event in waits for one in event.get("paths", [])]
    assert [one for one in waits_for if not any(REPO.glob(one))] == []


def test_every_test_runs_in_exactly_one_of_the_parts() -> None:
    """The step itself says so: here it only names what it would run."""
    job = load("tests.yml")["jobs"]["tests"]
    [step] = [step for step in job["steps"] if "pytest" in step.get("run", "")]
    runs: dict[Path, list[str]] = {}
    for part in job["strategy"]["matrix"]["part"]:
        asked = subprocess.run(
            [shutil.which("bash") or "bash", "-c", SAYS + step["run"]],
            env={**os.environ, **step["env"], "PART": str(part)},
            cwd=REPO,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        for name in [one for one in asked if one.endswith(".py")]:
            runs.setdefault(REPO / name, []).append(asked[asked.index("-k") + 1])
    assert set(runs) == set((REPO / "tests").rglob("test_*.py"))
    some = step["env"]["LONGEST"]
    assert runs.pop(REPO / "tests/base/test_browser.py") == [f"not ({some})", some]
    assert all(only == [""] for only in runs.values())


@pytest.mark.parametrize("step", STEPS)
def test_no_outside_text_reaches_a_shell(step: dict[str, Any]) -> None:
    """An issue's title in a shell line could run as a command."""
    assert "${{" not in step.get("run", "")


@pytest.mark.parametrize("step", STEPS)
def test_building_blocks_are_pinned_and_keep_no_login(step: dict[str, Any]) -> None:
    if "uses" not in step:
        return
    assert re.fullmatch(r"actions/[a-z-]+@[0-9a-f]{40}", step["uses"])
    if step["uses"].startswith("actions/checkout@"):
        assert step["with"]["persist-credentials"] is False


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_a_job_with_claude_can_not_write_to_github(path: Path) -> None:
    flow = load(path.name)
    for spec in flow["jobs"].values():
        names = {name for step in spec["steps"] for name in step.get("env", {})}
        assert not CLAUDE & {*flow.get("env", {}), *spec.get("env", {})}
        if CLAUDE & names:
            assert spec.get("permissions", flow["permissions"]) == {"contents": "read"}


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_every_job_has_a_time_limit(path: Path) -> None:
    assert all("timeout-minutes" in spec for spec in load(path.name)["jobs"].values())


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_whatever_changes_the_records_waits_its_turn(path: Path) -> None:
    turn = {"group": "factory-records", "queue": "max"}
    for spec in load(path.name)["jobs"].values():
        keeps = any("records.sh keep" in step.get("run", "") for step in spec["steps"])
        assert (spec.get("concurrency") == turn) == keeps


def test_the_machine_that_runs_the_changed_code_has_no_login() -> None:
    check = load("factory.yml")["jobs"]["check"]
    assert check["permissions"] == {"contents": "read"}
    # Not even as a value that some later step could pick up.
    assert "secrets." not in str(check)
    assert "github.token" not in str(check)


def test_only_machines_without_an_agent_can_open_the_apps() -> None:
    """The login for the apps never comes near an agent or its code."""
    for path in FILES:
        for name, spec in load(path.name)["jobs"].items():
            if "APPS_TOKEN" in str(spec):
                allowed = {
                    ("factory", "event"),
                    ("build-ahead", "event"),
                    ("factory", "save"),
                    ("watch", "look"),
                    ("app-tests", "look"),
                    ("starter-update", "update"),
                    ("apps-together", "together"),
                }
                assert (path.stem, name) in allowed
                assert not [login for login in CLAUDE if login in str(spec)]


def test_a_stop_cancels_the_builds_before_their_turn_too() -> None:
    script = (REPO / "scripts" / "cancel-steps.sh").read_text(encoding="utf-8")
    assert "factory.yml build-ahead.yml" in script


def test_an_early_build_runs_the_agent_like_any_other() -> None:
    here, there = (load(name)["jobs"] for name in ("factory.yml", "build-ahead.yml"))
    runs = [
        [step for step in jobs["agent"]["steps"] if step.get("id") == "work"]
        for jobs in (here, there)
    ]
    assert runs[0] == runs[1]
    assert there["agent"]["permissions"] == {"contents": "read"}


def test_the_machine_that_reads_apps_for_the_watch_cannot_write_here() -> None:
    look = load("watch.yml")["jobs"]["look"]
    assert look["permissions"] == {"contents": "read"}
    assert "secrets." not in str(load("watch.yml")["jobs"]["tell"])


def test_the_health_check_is_off_until_someone_turns_it_on() -> None:
    job = load("health.yml")["jobs"]["look"]
    assert "vars.WATCH_HEALTH == 'true'" in job["if"]
    assert "secrets." not in str(job)


def test_the_agents_machine_never_gets_the_hidden_tests() -> None:
    for name, spec in load("factory.yml")["jobs"].items():
        gets = {
            step["with"]["name"]
            for step in spec["steps"]
            if step.get("uses", "").startswith("actions/download-artifact@")
        }
        assert ("hidden" in gets) == (name == "check")


def test_a_page_from_an_agent_is_opened_without_any_login() -> None:
    steps = load("factory.yml")["jobs"]["agent"]["steps"]
    work = [step.get("run", "").split("factory ")[-1] for step in steps]
    looks = [at for at, text in enumerate(work) if text.startswith("look step")]
    again = work.index("work step --again")
    # The agent sees its page between the two looks, and only then gets its login back.
    assert looks[0] < again < looks[1]
    assert len(looks) == 2
    for at in looks:
        assert "env" not in steps[at]
        assert steps[at]["timeout-minutes"] == LOOK_MINUTES
    assert steps[again]["if"] == steps[looks[1]]["if"]


def test_an_agent_is_tested_on_sonnet_unless_someone_chooses_opus() -> None:
    # YAML reads the word "on" as true.
    start: Any = load("test-agent.yml")[True]  # type: ignore[index]
    model = start["workflow_dispatch"]["inputs"]["model"]
    assert model["default"] == "claude-sonnet-5-6"
    assert set(model["options"]) <= set(MODELS)


def test_only_machines_without_logins_have_the_browser_library() -> None:
    for name, spec in load("factory.yml")["jobs"].items():
        text = " ".join(step.get("run", "") for step in spec["steps"])
        assert ("requirements-browser.txt" in text) == (name in ("agent", "check"))


@pytest.mark.parametrize("state", ["OPEN", "MERGED"])
def test_only_the_tested_commit_is_merged(tmp_path: Path, state: str) -> None:
    asked = tmp_path / "asked.txt"
    gh = tmp_path / "gh"
    gh.write_text(f'#!/bin/sh\necho "$*" >> {asked}\necho {state}\n')
    gh.chmod(0o755)
    env = {"PATH": f"{tmp_path}:{os.environ['PATH']}", "GH_TOKEN": "x"}

    def merge(*words: str) -> int:
        command = [str(REPO / "scripts" / "app.sh"), "merge", "address", *words]
        return subprocess.run(command, env=env, capture_output=True).returncode

    assert merge("abc") == 0
    wish = "pr merge address --squash --match-head-commit abc"
    assert (wish in asked.read_text()) == (state == "OPEN")
    # Without a tested commit, only a merge that a person did already can count.
    assert (merge() == 0) == (state == "MERGED")


# A stand-in for GitHub: it answers with what `scripts/app.sh` asked `gh` to pick out.
FAKE_GH = """#!/bin/sh
case "$2" in
  */jobs) cat "$FAKE/jobs" ;;
  *) [ -f "$FAKE/runs" ] && cat "$FAKE/runs" || exit 1 ;;
esac
"""


@pytest.mark.parametrize(
    ("runs", "jobs", "word"),
    [
        ("1 completed success\n", "", "passed"),
        ("1 completed success\n2 completed skipped\n", "", "passed"),
        ("1 completed skipped\n", "", "none"),
        ("1 completed failure\n", "7\n", "failed"),
        ("1 completed success\n2 completed cancelled\n", "none\n", "failed"),
        ("1 completed failure\n", "0\n", "not-started"),
        ("1 completed startup_failure\n", "", "not-started"),
        ("1 in_progress null\n", "", "running"),
        ("1 in_progress null\n2 completed failure\n", "3\n", "failed"),
        ("", "", "none"),
        (None, "", "unreadable"),
    ],
)
def test_how_the_apps_own_tests_ended(
    tmp_path: Path, runs: str | None, jobs: str, word: str
) -> None:
    gh = tmp_path / "gh"
    gh.write_text(FAKE_GH)
    gh.chmod(0o755)
    if runs is not None:
        (tmp_path / "runs").write_text(runs)
    (tmp_path / "jobs").write_text(jobs)
    env = {
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "GH_TOKEN": "x",
        "FAKE": str(tmp_path),
        "TESTS_WAIT": "0",
        "TESTS_FIRST": "0",
        "TESTS_STEP": "0",
    }
    command = [str(REPO / "scripts" / "app.sh"), "tests", "o/app", "abc"]
    done = subprocess.run(command, env=env, capture_output=True, text=True)
    assert (done.returncode, done.stdout) == (0, f"{word}\n")


# A stand-in for GitHub and git: no repository yet, or one that a person made public.
FAKE_CREATE = """#!/bin/sh
echo "$*" >> "$FAKE/asked"
case "$*" in
  "api repos/o/app --silent") [ -f "$FAKE/there" ] || exit 1 ;;
  "api users/o --jq .type") echo User ;;
  "api repos/o/app --jq .private") cat "$FAKE/private" ;;
esac
"""


@pytest.mark.parametrize(
    ("asked", "there", "private", "ends", "made"),
    [
        (["public"], False, "false", 0, "private=false"),
        (["private"], False, "true", 0, "private=true"),
        # Nothing written means private: the careful answer.
        ([], False, "true", 0, "private=true"),
        # Somebody's public repository never gets a private app.
        (["private"], True, "false", 1, ""),
        (["public"], True, "true", 0, ""),
    ],
)
def test_a_new_apps_repository_is_seen_by_whom_was_chosen(
    tmp_path: Path,
    asked: list[str],
    there: bool,
    private: str,
    ends: int,
    made: str,
) -> None:
    for name in ("gh", "git"):
        (tmp_path / name).write_text(FAKE_CREATE)
        (tmp_path / name).chmod(0o755)
    if there:
        (tmp_path / "there").touch()
    (tmp_path / "private").write_text(f"{private}\n")
    env = {
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "GH_TOKEN": "x",
        "FAKE": str(tmp_path),
    }
    command = [str(REPO / "scripts" / "app.sh"), "create", "o/app", str(tmp_path)]
    done = subprocess.run([*command, *asked], env=env, capture_output=True)
    said = (tmp_path / "asked").read_text()
    assert done.returncode == ends, done.stderr
    assert (made in said) if made else ("--method POST" not in said)
    assert ("push" in said) == (ends == 0)


def test_nobody_waits_for_the_apps_tests_before_deciding() -> None:
    """The wait has a workflow of its own, so the run is not shown as at work."""
    assert "app.sh tests" not in str(load("factory.yml"))
    save = load("factory.yml")["jobs"]["save"]["steps"]
    starts = [s for s in save if "app-tests.yml" in s.get("run", "")]
    assert len(starts) == 1 and starts[0]["continue-on-error"] is True
    jobs = load("app-tests.yml")["jobs"]
    assert jobs["look"]["permissions"] == {"contents": "read"}
    assert "APPS_TOKEN" not in str(jobs["tell"])


def test_a_change_to_an_app_takes_that_apps_own_login_where_there_is_one() -> None:
    assert login_suffix("you/bench-tracker") == "BENCH_TRACKER"
    steps = [
        step["env"]["APPS_TOKEN"]
        for name, job in (("factory.yml", "event"), ("factory.yml", "save"))
        for step in load(name)["jobs"][job]["steps"]
        if "APPS_TOKEN" in step.get("env", {}) and "create" not in step.get("run", "")
    ]
    assert len(steps) == 3
    for login in steps:
        assert "secrets[format('APPS_TOKEN_{0}', steps." in login
        assert login.endswith("|| secrets.APPS_TOKEN }}")
