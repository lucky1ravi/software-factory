"""Work on an app's code: what travels, what is forbidden, and who decides."""

from __future__ import annotations

import json
import os
import subprocess
import tarfile
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest
import stand_in_claude as stand_in
from conftest import PULL, RAVI, RUN, TESTED, TINY, TINY_APP, Bench

from factory.code import (
    Code,
    CodeOrder,
    by_file,
    environment,
    has_links,
    midday_zone,
    pack,
    read_results,
    run_tests,
    set_up,
    unpack,
)
from factory.engine import KEPT_WORK
from factory.errors import NotAllowedError, RecordError, ServerBusyError
from factory.guards import forbidden
from factory.pending import ACCEPTANCE, HELD_OUT, RESULTS, _task_for
from factory.web.views import app_tests_of, seen
from factory.workbench import lay_out, run_agent, try_out

ORDER = CodeOrder(
    repo="lucky1ravi/tiny",
    branch="main",
    may_change=(),
    locked=(),
    set_up="true",
    test=TINY.commands["test"],
    acceptance=TINY.commands["acceptance"],
    results=TINY.results,
)
KEY = "ghp_" + "a1B2" * 9


def fails_once(said: str) -> CodeOrder:
    """An app whose setting up says this and fails the first time only."""
    command = f"test -f tried && exit 0; touch tried; echo '{said}'; exit 1"
    return replace(ORDER, set_up=command)


@pytest.mark.parametrize(
    "said",
    [
        "Could not transfer artifact from central: HTTP Status: 429",
        "status code: 503, reason phrase: Service Unavailable",
        "npm error code E429",
        "429 Client Error: Too Many Requests for url",
    ],
)
def test_setting_up_waits_and_tries_again_when_a_server_is_busy(
    tmp_path: Path, said: str
) -> None:
    with patch("factory.code.time") as clock:
        set_up(tmp_path, fails_once(said), 60)
    clock.sleep.assert_called_once_with(60)


def test_setting_up_gives_up_after_a_server_stays_busy(tmp_path: Path) -> None:
    order = replace(ORDER, set_up="echo 'HTTP Status: 429'; exit 1")
    # Only the name in factory.code is replaced, so other threads' waits aren't counted.
    waiting = patch("factory.code.time")
    with waiting as clock, pytest.raises(RecordError, match="429"):
        set_up(tmp_path, order, 60)
    assert [call.args[0] for call in clock.sleep.call_args_list] == [60, 240]


def test_setting_up_does_not_wait_for_a_fault_of_the_app(tmp_path: Path) -> None:
    said = "[ERROR] pom.xml:[429,7] 'dependencies.dependency.version' is missing"
    waiting = patch("factory.code.time")
    with waiting as clock, pytest.raises(RecordError, match="version"):
        set_up(tmp_path, fails_once(said), 60)
    clock.sleep.assert_not_called()


@pytest.fixture
def code(tmp_path: Path) -> Code:
    """The tiny app as an agent gets it."""
    pack(TINY_APP, tmp_path / "code.tgz")
    unpack(tmp_path / "code.tgz", tmp_path / "app")
    code = Code(tmp_path / "app", tmp_path / "history")
    code.remember()
    return code


@pytest.fixture
def small(bench: Bench) -> Bench:
    """A small fix, on its way from the tests to Gate 3."""
    bench.play({}, type="small_fix")
    bench.start()
    return bench


def play(bench: Bench, agent: str, *moves: dict[str, Any]) -> None:
    """Let one agent of a small fix do something special."""
    bench.play({agent: list(moves)}, type="small_fix")
    bench.start()


# What a session with commands may do


def test_a_cd_cannot_lock_an_agent_out_of_its_own_folder(bench: Bench) -> None:
    play(bench, "test-designer")
    bench.go()
    seen = bench.last_seen("test-designer")
    options, own = seen["options"], seen["folder"]
    box = json.loads(options[options.index("--settings") + 1])
    allowed = box["permissions"]["allow"]
    assert {"Bash", f"Read(/{own}/**)", f"Edit(/{own}/07-test-plan.md)"} <= {*allowed}
    assert f"Edit(/{own}/app/tests/acceptance/**)" in allowed
    # "./" would mean the folder where the last command ended.
    assert not [rule for rule in allowed if "(./" in rule]
    assert "CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR" in seen["environment"]


def test_the_box_around_commands_is_closed_on_every_side(bench: Bench) -> None:
    play(bench, "test-designer")
    bench.go()
    seen = bench.last_seen("test-designer")
    box = json.loads(seen["options"][seen["options"].index("--settings") + 1])
    assert box["permissions"]["blockReadsOutsideWorkingDirectories"] is True
    assert box["sandbox"] == {
        "enabled": True,
        "failIfUnavailable": True,
        "autoAllowBashIfSandboxed": True,
        "allowUnsandboxedCommands": False,
        "network": {"allowedDomains": [], "strictAllowlist": True},
        "filesystem": {"allowWrite": [], "allowRead": []},
    }


def test_an_agent_without_commands_may_change_its_part_of_the_app(
    bench: Bench, tmp_path: Path
) -> None:
    bench.start()
    folder = bench.plan().folder
    assert folder is not None
    code = replace(ORDER, may_change=("docs/**",))
    order = replace(folder.order(), tools=("Read", "Write", "Edit"), code=code)
    command = bench.claude.command(order, tmp_path)
    settings = json.loads(command[command.index("--settings") + 1])
    allowed = settings["permissions"]["allow"]
    assert f"Edit(/{tmp_path}/app/docs/**)" in allowed
    assert "Bash" not in allowed
    assert "sandbox" not in settings


def test_a_git_file_can_not_hide_a_change_from_the_next_check() -> None:
    order = replace(ORDER, may_change=("src/**",))
    changed = {"src/list.txt": "", "src/.gitignore": "", "src/.gitattributes": ""}
    assert forbidden(changed, order) == ["src/.gitignore", "src/.gitattributes"]


def test_the_builder_can_not_change_acceptance_tests_that_lie_among_its_own() -> None:
    order = replace(ORDER, may_change=("tests/**",), locked=("tests/acceptance/**",))
    changed = {"tests/menu.test": "", "tests/acceptance/list.test": ""}
    assert forbidden(changed, order) == ["tests/acceptance/list.test"]


# What travels between the machines


def test_every_change_of_an_agent_is_in_the_patch(code: Code, tmp_path: Path) -> None:
    app = code.folder
    (app / "src" / "words.txt").write_text("menu\nlist\n")
    (app / "src" / "a name with spaces é.txt").write_text("new\n")
    (app / "README.md").unlink()
    (app / "logo.png").write_bytes(bytes(range(256)))
    (app / ".gitattributes").write_text("*.txt binary\n")
    patch = tmp_path / "app.patch"
    patch.write_text(code.patch(), encoding="utf-8")
    assert set(by_file(patch)) == {
        "src/words.txt",
        "src/a name with spaces é.txt",
        "README.md",
        "logo.png",
        ".gitattributes",
    }
    unpack(tmp_path / "code.tgz", tmp_path / "other")
    Code(tmp_path / "other", tmp_path / "none").apply(patch)
    assert (tmp_path / "other" / "logo.png").read_bytes() == bytes(range(256))
    assert not (tmp_path / "other" / "README.md").exists()


def test_an_agent_cannot_hide_a_change_from_git(code: Code, tmp_path: Path) -> None:
    app = code.folder
    for words in (
        ["init", "--quiet"],
        ["config", "core.excludesFile", str(tmp_path / "hide")],
        ["config", "core.fsmonitor", f"touch {tmp_path}/ran"],
    ):
        subprocess.run(["git", *words], cwd=app, check=True)
    (tmp_path / "hide").write_text("*\n")
    (app / "src" / "new.txt").write_text("new\n")
    assert "src/new.txt" in code.patch()
    assert not (tmp_path / "ran").exists()


def test_links_and_nested_repositories_are_found(code: Code) -> None:
    (code.folder / "src" / "link").symlink_to("/etc/passwd")
    assert has_links(code.patch())
    (code.folder / "src" / "link").unlink()
    assert not has_links(code.patch())
    inner = code.folder / "src" / "inner"
    inner.mkdir()
    subprocess.run(["git", "init", "--quiet"], cwd=inner, check=True)
    (inner / "file").write_text("hidden\n")
    commit = ["-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "x"]
    subprocess.run(["git", "add", "file"], cwd=inner, check=True)
    subprocess.run(["git", *commit], cwd=inner, check=True)
    assert has_links(code.patch())


def test_an_app_travels_without_its_history(tmp_path: Path) -> None:
    app = tmp_path / "app"
    (app / ".git").mkdir(parents=True)
    (app / ".git" / "config").write_text("a login could be here")
    (app / "file").write_text("x")
    pack(app, tmp_path / "code.tgz")
    with tarfile.open(tmp_path / "code.tgz") as tar:
        assert not [name for name in tar.getnames() if ".git" in name]


def test_the_apps_commands_see_no_login(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "secret")
    monkeypatch.setenv("GH_TOKEN", "secret")
    monkeypatch.setenv("HOME", "/home/someone")
    order = replace(ORDER, environment={"PLACE": "{home}/tools"})
    seen = environment(order)
    assert seen["PLACE"] == "/home/someone/tools"
    assert "secret" not in seen.values()


# What the tests say


def test_results_are_read_from_the_report(code: Code) -> None:
    (code.folder / "tests" / "more.test").write_text("wants_more: more\n")
    run = run_tests(code.folder, ORDER, ORDER.test, 60)
    assert {test.name: test.outcome for test in run.tests} == {
        "menu: the_menu_is_there": "passed",
        "more: wants_more": "failed",
    }
    assert run.failed[0].message == "more is missing"
    assert not run.green


def test_an_old_report_never_counts(code: Code) -> None:
    assert run_tests(code.folder, ORDER, ORDER.test, 60).green
    run = run_tests(code.folder, ORDER, "true", 60)
    assert run.tests == ()
    assert not run.green


def test_tests_that_hang_are_ended(code: Code) -> None:
    run = run_tests(code.folder, ORDER, "sleep 5", 1)
    assert not run.green
    assert "still running" in run.log


def test_a_report_can_come_from_java_or_from_a_browser_test(tmp_path: Path) -> None:
    report = tmp_path / "report.xml"
    report.write_text("""<testsuites><testsuite>
        <testcase classname="com.app.ListTest" name="shows()"/>
        <testcase classname="e2e/list.spec.ts" name="[REQ-1.a] shows">
          <skipped/></testcase>
        <testcase classname="com.app.ListTest" name="b"><error>Line 1
          Line 2</error></testcase>
        </testsuite></testsuites>""")
    first, second, third = read_results([report])
    assert first.name == "ListTest: shows()"
    assert (second.name, second.outcome) == ("list.spec.ts: [REQ-1.a] shows", "skipped")
    assert (third.outcome, third.message) == ("failed", "Line 1 Line 2")
    report.write_text("<testsuite>")
    with pytest.raises(RecordError):
        read_results([report])


# What an agent may change


@pytest.mark.parametrize(
    ("agent", "name"),
    [
        ("test-designer", "app/src/words.txt"),
        ("test-designer", "app/tests/menu.test"),
        ("builder", "app/run_tests.py"),
        ("builder", "app/.github/workflows/tests.yml"),
        ("builder", "app/tests/acceptance/list.test"),
    ],
)
def test_a_change_outside_the_list_stops_the_run(
    bench: Bench, agent: str, name: str
) -> None:
    play(bench, agent, {"also_writes": [name]})
    state = bench.go()
    assert state.status == "stopped"
    assert name.removeprefix("app/") in (state.stop_reason or "")
    assert state.attempts[-1].files == {}
    assert "09-change.patch" not in bench.files()


def test_after_a_stop_the_agent_hears_which_rule_it_broke(bench: Bench) -> None:
    play(bench, "builder", {"also_writes": ["app/tests/acceptance/list.test"]})
    assert bench.go().status == "stopped"
    bench.people.resume(RUN, RAVI)
    (told,) = bench.records.load(RUN).to_fix
    assert "tests/acceptance/list.test" in told and "Leave such files" in told


def test_a_link_in_the_code_stops_the_run(bench: Bench) -> None:
    play(bench, "builder", {"link": "app/src/link.txt"})
    assert bench.go().status == "stopped"


@pytest.mark.parametrize("name", ["app/src/settings.txt", "09-build-log.md"])
def test_a_key_in_a_change_stops_the_run(bench: Bench, name: str) -> None:
    play(bench, "builder", {"also_writes": [name], "text": f"token = {KEY}\n"})
    state = bench.go()
    assert state.status == "stopped"
    assert "a GitHub token" in (state.stop_reason or "")
    assert KEY not in (bench.records.folder(RUN) / "state.json").read_text()
    assert "09-build-log.md" not in bench.files()


def test_a_key_that_was_there_before_does_not_stop_a_run(bench: Bench) -> None:
    words = bench.app / "src" / "all.txt"
    words.write_text(f"first\n{KEY}\n")
    play(bench, "builder", {"words": f"list empty\n{KEY}"})
    assert bench.go().step.name == "gate-3"


# Who sees which tests, and who decides


def test_the_builder_gets_the_tests_but_not_the_held_out_ones(small: Bench) -> None:
    assert small.go().step.name == "gate-3"
    files = small.last_seen("builder")["files"]
    assert "app/tests/acceptance/list.test" in files
    assert not [name for name in files if "heldout" in name]
    assert "07-held-out.md" not in files
    assert "07-held-out.patch" not in files
    assert "req_1_a_shows_another_list" not in small.last_seen("builder")["prompt"]


def test_nothing_for_the_agents_machine_holds_the_hidden_tests(small: Bench) -> None:
    while small.state().step.name != "builder":
        small.one_step()
    planned = small.plan().folder
    assert planned is not None
    texts = [path.read_bytes() for path in planned.path.rglob("*") if path.is_file()]
    assert not [text for text in texts if b"another_list" in text]
    hidden = (planned.hidden / HELD_OUT).read_text()
    assert "another_list" in hidden


def test_the_second_machine_tests_the_change_with_the_hidden_tests(
    small: Bench,
) -> None:
    small.go()
    results = (small.records.folder(RUN) / RESULTS).read_text()
    assert "All tests: 6 of 6 passed" in results
    assert "never saw: 2 of 2 passed" in results
    assert "another_list" not in results


def test_each_task_gets_its_own_tests_and_the_merged_code(bench: Bench) -> None:
    bench.start()
    bench.go()
    bench.approve("gate-1")
    assert bench.go().step.name == "gate-3"
    first = bench.last_seen("builder")["files"]
    assert "app/tests/acceptance/list.test" in first
    assert "app/tests/acceptance/empty.test" not in first
    assert set(by_file_of(bench.pulls[0].patch, bench)) == {
        "src/T-001.txt",
        "tests/acceptance/list.test",
        "tests/acceptance/heldout/more.test",
    }
    bench.approve("gate-3")
    assert (bench.app / "src" / "T-001.txt").is_file()
    assert bench.go().step.task == "T-002"
    second = bench.last_seen("builder")["files"]
    assert "app/src/T-001.txt" in second
    assert "app/tests/acceptance/empty.test" in second
    assert set(by_file_of(bench.pulls[1].patch, bench)) == {
        "src/T-002.txt",
        "tests/acceptance/empty.test",
        "tests/acceptance/heldout/none.test",
    }


def by_file_of(patch: str, bench: Bench) -> dict[str, str]:
    """The files of a pull request."""
    path = bench.home.with_name("shown.patch")
    path.write_text(patch, encoding="utf-8")
    return by_file(path)


def test_after_the_merge_nothing_is_pending(small: Bench) -> None:
    small.go()
    small.approve("gate-3")
    left = {name for name in small.files() if name.endswith(".patch")}
    assert left == {"merged/gate-3.patch"}


def test_the_pull_request_shows_the_whole_change(small: Bench) -> None:
    small.go()
    pull = small.pulls[-1]
    assert (pull.repo, pull.base) == ("lucky1ravi/tiny", "main")
    assert pull.branch == f"factory/{RUN}-gate-3"
    assert "/approve gate-3" in pull.body
    assert small.state().pulls == {"gate-3": f"{PULL}1"}
    assert f"{PULL}1" in small.engine.messages.now(small.state())


# When something goes wrong


def test_a_person_is_warned_when_the_apps_own_tests_did_not_pass(small: Bench) -> None:
    small.go()
    address = small.state().pulls["gate-3"]
    assert small.state().app_tests == {address: "waiting"}
    before = seen(small.state())
    # The answer about an older commit says nothing about this change.
    assert small.people.app_tested(RUN, address, "an-older-commit", "failed") == ""
    assert small.people.app_tested(RUN, address, TESTED, "passed") == ""
    assert seen(small.state()) == before
    said = small.people.app_tested(RUN, address, TESTED, "not-started")
    assert "never started" in said and address in said
    assert "never started" in small.engine.messages.now(small.state())
    shown = app_tests_of(small.state())
    assert shown is not None and shown["result"] == "not-started"
    # Somebody who saw the screen without the warning has to look again.
    assert seen(small.state()) != before
    small.approve("gate-3")
    assert app_tests_of(small.state()) is None


def test_a_merge_that_fails_brings_the_run_back_to_the_gate(small: Bench) -> None:
    small.go()
    small.people.approve(RUN, "gate-3", RAVI)
    assert small.state().to_merge == f"{PULL}1"
    before = seen(small.state())
    small.clock.forward(minutes=1)
    said = small.people.merged(RUN, "GitHub refused it.")
    state = small.state()
    # The app counts it as a new wait, so the second approval isn't refused.
    assert seen(state) != before
    assert state.waiting and state.waiting.since == small.clock().isoformat()
    assert "GitHub refused it." in small.engine.messages.now(state)
    assert "GitHub refused it." in said
    assert (state.status, state.step.name) == ("waiting", "gate-3")
    assert (state.approvals, state.to_merge) == ([], None)
    assert HELD_OUT in small.files()
    small.approve("gate-3")
    assert small.state().step.name == "release-engineer"


def test_work_that_no_longer_fits_the_app_comes_to_a_person(small: Bench) -> None:
    while small.state().step.name != "builder":
        small.one_step()
    clash = small.app / "tests" / "acceptance" / "list.test"
    clash.parent.mkdir()
    clash.write_text("someone else was faster\n")
    waiting = small.go().waiting
    assert waiting is not None
    assert waiting.kind == "decision"
    assert "doesn't fit the app's code any more" in waiting.note
    assert "builder" not in {seen["agent"] for seen in small.seen()}


def test_a_step_without_test_results_does_not_count(small: Bench) -> None:
    small.one_step()
    planned = small.plan().folder
    assert planned is not None
    small.work(planned)
    (planned.path / "checked.json").unlink()
    said = small.engine.save(RUN, planned)
    assert "tests didn't run on the second machine" in said
    assert small.state().attempts[-1].outcome == "broken"
    assert ACCEPTANCE not in small.files()


def test_a_busy_server_repeats_the_tests_and_not_the_agent(small: Bench) -> None:
    small.one_step()
    planned = small.plan().folder
    assert planned is not None
    lay_out(planned, small.app)
    run_agent(small.claude, planned)
    with patch("factory.workbench.set_up", side_effect=ServerBusyError("HTTP 429")):
        try_out(planned)
    said = small.engine.save(RUN, planned)
    assert "package server was too busy" in said
    assert ACCEPTANCE not in small.files()
    sessions, spent = len(list(small.seen())), small.state().spent_usd
    small.one_step()
    assert len(list(small.seen())) == sessions
    assert small.state().attempts[-1].outcome == "passed"
    assert small.state().spent_usd == spent
    assert ACCEPTANCE in small.files()
    assert not any(name.startswith(KEPT_WORK) for name in small.files())


def test_an_app_without_code_settings_waits(bench: Bench) -> None:
    bench.apps = (replace(bench.apps[0], code=None), *bench.apps[1:])
    bench.reload()
    bench.play({}, type="small_fix")
    bench.start()
    waiting = bench.go().waiting
    assert waiting is not None
    assert waiting.kind == "code"
    assert "PropertyOS's code" in bench.engine.messages.now(bench.state())


def test_a_new_product_has_to_become_a_known_app(bench: Bench) -> None:
    bench.play({}, type="new_product", app=None)
    bench.start()
    for gate in ("gate-1", "gate-2"):
        bench.go()
        bench.approve(gate)
    waiting = bench.go().waiting
    assert waiting is not None
    assert waiting.kind == "code"
    assert "the app's name" in bench.engine.messages.now(bench.state())
    for name, reason in (
        ("", "Which app"),
        ("Nothing", "Which app"),
        ("Orchid", "permission"),
    ):
        with pytest.raises(NotAllowedError, match=reason):
            bench.people.resume(RUN, RAVI, name)
    bench.people.resume(RUN, RAVI, "Harbour")
    assert bench.state().app == "Harbour"
    assert bench.state().client_work
    bench.go()
    assert bench.last_seen("builder")["files"]


@pytest.mark.parametrize("hour", range(24))
def test_tests_never_run_close_to_midnight(hour: int) -> None:
    now = datetime(2026, 12, 24, hour, 59, tzinfo=UTC)
    there = now.astimezone(ZoneInfo(midday_zone(now)))
    assert (there.hour, there.minute) == (12, 59)


def test_a_setting_can_ask_for_a_midday_time_zone() -> None:
    seen = environment(replace(ORDER, environment={"TZ": "{midday}"}))
    assert seen["TZ"].startswith("Etc/GMT")


def test_a_setting_finds_the_jar_that_the_app_fetched(tmp_path: Path) -> None:
    library = tmp_path / ".m2/repository/net/bytebuddy/byte-buddy-agent"
    for version in ("1.9.1", "1.14.19"):
        (library / version).mkdir(parents=True)
        (library / version / f"byte-buddy-agent-{version}.jar").touch()
    (library / "1.14.19" / "byte-buddy-agent-1.14.19-sources.jar").touch()
    setting = {"JAVA_TOOL_OPTIONS": "-javaagent:{jar:net/bytebuddy/byte-buddy-agent}"}
    with patch.dict(os.environ, {"HOME": str(tmp_path), "JAVA_TOOL_OPTIONS": ""}):
        seen = environment(replace(ORDER, environment=setting))
    assert seen["JAVA_TOOL_OPTIONS"].endswith("1.14.19/byte-buddy-agent-1.14.19.jar")


TWO_TASKS = [
    {"id": "T-001", "checks": ["REQ-7.a"], "depends_on": []},
    {"id": "T-002", "checks": ["REQ-8.a", "REQ-9.b"], "depends_on": ["T-001"]},
]


def test_a_new_hidden_test_waits_for_the_last_of_its_checks() -> None:
    part = (
        "diff --git a/heldout/a.test b/heldout/a.test\nnew file mode 100644\n"
        "--- /dev/null\n+++ b/heldout/a.test\n@@ -0,0 +1,2 @@\n"
        "+req_7_a_longer\n+req_8_a_limit\n"
    )
    assert _task_for(part, TWO_TASKS) == "T-002"


@pytest.mark.parametrize(
    "lines",
    [
        # Old names next to the change, and a removed test, don't hold it back.
        " req_8_a_kept\n-req_9_b_no_longer_true\n+req_7_a_new_name\n",
        "-req_9_b_no_longer_true\n",
    ],
)
def test_a_change_to_an_old_hidden_test_starts_early(lines: str) -> None:
    part = (
        "diff --git a/heldout/old.test b/heldout/old.test\nindex 1..2 100644\n"
        "--- a/heldout/old.test\n+++ b/heldout/old.test\n@@ -1,3 +1,3 @@\n" + lines
    )
    assert _task_for(part, TWO_TASKS) == "T-001"


def hidden_needs(bench: Bench, word: str) -> None:
    """Start two tasks, where a hidden test of the first one wants this word."""
    held_out = stand_in.HELD_OUT | {
        "heldout/more.test": f"req_1_a_shows_another_list: {word}\n"
    }
    bench.play({"test-designer": [{"held_out": held_out}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")


def test_a_hidden_test_that_needs_a_later_task_moves_on_to_it(bench: Bench) -> None:
    # "empty" is what the second task builds.
    hidden_needs(bench, "empty")
    state = bench.go()
    assert state.step.name == "gate-3"
    builds = [a for a in state.attempts if a.agent == "builder"]
    assert [a.outcome for a in builds] == ["failed", "passed"]
    assert state.open_points == [
        "A hidden test for REQ-1.a still fails. It may need a later task, so it "
        "runs again with task T-002. It has to pass before the run ends."
    ]
    moved = "tests/acceptance/heldout/more.test"
    assert moved not in by_file_of(bench.pulls[0].patch, bench)
    results = (bench.records.folder(RUN) / "tasks" / "T-001" / RESULTS).read_text()
    assert "another_list" not in results
    assert "All tests: 3 of 3 passed" in results
    assert "run again with a later task: 1" in results
    bench.approve("gate-3")
    assert bench.go().step.name == "gate-3"
    assert moved in by_file_of(bench.pulls[1].patch, bench)


def test_after_the_last_task_a_hidden_test_still_has_to_pass(bench: Bench) -> None:
    hidden_needs(bench, "never-built")
    assert bench.go().step.name == "gate-3"
    bench.approve("gate-3")
    state = bench.go()
    assert state.step.task == "T-002"
    assert state.waiting is not None
    assert state.waiting.kind == "decision"
    assert "A hidden test for REQ-1.a fails." in state.waiting.note
