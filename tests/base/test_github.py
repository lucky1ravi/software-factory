"""The same run, spread over the four machines that GitHub Actions uses."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import FORM, PULL, RAVI, REPO, STAND_IN, TESTED, Bench, write_apps
from test_operate_maintain import ANSWER, SIGNALS

from factory import cli
from factory.agent_tests import instructions_changed, load_cases
from factory.claude import ClaudeCode
from factory.code import Code
from factory.config import load_factory
from factory.github import GoOn, NewRequest, PersonCommand, read_event

ISSUE = {
    "number": 7,
    "title": "Hide the empty plan label!",
    "body": "In the side menu",
    "html_url": "https://github.example/7",
}


def labeled(label: str = "factory") -> dict[str, Any]:
    """The event for a label on an issue."""
    return {"label": {"name": label}, "issue": ISSUE, "sender": {"login": RAVI}}


def comment(body: str, by: str = RAVI, kind: str = "User") -> dict[str, Any]:
    """The event for a comment on an issue."""
    user = {"login": by, "type": kind}
    return {"issue": ISSUE, "comment": {"body": body, "user": user}}


def test_a_labelled_issue_becomes_a_request() -> None:
    arrival = read_event("issues", labeled())
    assert isinstance(arrival, NewRequest)
    assert arrival.run_id == "0007-hide-the-empty-plan-label"
    assert arrival.text == "# Hide the empty plan label!\n\nIn the side menu\n"


@pytest.mark.parametrize(
    ("name", "payload"),
    [
        ("issues", labeled("bug")),
        ("issue_comment", comment("Nice work")),
        ("issue_comment", comment("/approve gate-1", kind="Bot")),
        ("push", {}),
    ],
)
def test_everything_else_is_left_alone(name: str, payload: dict[str, Any]) -> None:
    assert read_event(name, payload) is None


def test_commands_and_next_steps_find_their_issue() -> None:
    arrival = read_event("issue_comment", comment("/approve gate-1"))
    assert isinstance(arrival, PersonCommand)
    assert (arrival.issue, arrival.command.name) == (7, "approve")
    assert GoOn("0007-hide-the-empty-plan-label").issue == 7


class Machines:
    """Runs each command the way a fresh machine would, passing only files."""

    def __init__(self, bench: Bench, folder: Path) -> None:
        self.bench, self.folder = bench, folder

    def factory(self, *words: str) -> int:
        """One `factory` command."""
        home = self.bench.home
        settings, records = home / ".factory", home / ".factory" / "runs"
        places = ("--home", home, "--settings", settings, "--records", records)
        return cli.main([*map(str, places), *words])

    def event(self, name: str, payload: dict[str, Any]) -> dict[str, str]:
        """The first machine: handle the event and prepare the step."""
        shutil.rmtree(self.folder, ignore_errors=True)
        self.folder.mkdir()
        (self.folder / "event.json").write_text(json.dumps(payload))
        assert self.factory("event", name, *self._paths("event.json")) == 0
        told = self.outputs()
        if told.get("merge"):
            # The commit that was tested travels with the address.
            assert (told["merge"], told["commit"]) == (f"{PULL}1", TESTED)
            Code(self.bench.app, self.folder / "git").apply(self.patch)
            out = ("--out", str(self.folder / "step"), *self._paths("event.json")[3:])
            assert self.factory("merged", told["run"], "success", *out) == 0
            told = self.outputs()
        if told.get("repo"):
            shutil.copytree(self.bench.app, self.folder / "code")
            self.lay_out()
        return told

    def lay_out(self) -> None:
        """Prepare the app's code, if this machine could get it."""
        places = (self.folder / "step", self.folder / "code")
        assert self.factory("lay-out", *map(str, places)) == 0

    def work_and_save(self, run: str) -> dict[str, str]:
        """The agent's machine, the one that tests, and the one that saves."""
        step = str(self.folder / "step")
        assert self.factory("work", step) == 0
        assert self.factory("try-out", step) == 0
        (self.folder / "outputs").unlink()
        places = [f"--{name}={self.folder / name}" for name in ("pull", "tickets")]
        assert self.factory("save", run, *self._paths("step"), *places) == 0
        told = self.outputs()
        if told.get("repo"):
            shutil.copy(self.folder / "pull" / "change.patch", self.patch)
            address = self.folder / "address.txt"
            address.write_text(f"{PULL}1 {TESTED}\n")
            message = str(self.folder / "message.md")
            words = ("proposed", run, str(address), "--message", message)
            assert self.factory(*words) == 0
        return told

    @property
    def patch(self) -> Path:
        """The open pull request."""
        return self.folder.with_name("open.patch")

    def outputs(self) -> dict[str, str]:
        """What the machine told the next one. Later lines win, as on GitHub."""
        lines = (self.folder / "outputs").read_text().splitlines()
        return dict(line.split("=", 1) for line in lines)

    def message(self) -> str:
        """What gets posted on the issue."""
        return (self.folder / "message.md").read_text(encoding="utf-8")

    def _paths(self, first: str) -> list[str]:
        paths = [str(self.folder / first)]
        if first == "event.json":
            paths += ["--out", str(self.folder / "step")]
        message, outputs = self.folder / "message.md", self.folder / "outputs"
        return [*paths, "--message", str(message), "--outputs", str(outputs)]


@pytest.fixture
def machines(bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Machines:
    """The three machines, with the stand-in in place of Claude Code."""
    stand_in = (sys.executable, str(STAND_IN), str(bench.scenario))
    monkeypatch.setattr(
        "factory.providers.ClaudeCode",
        lambda home, env: ClaudeCode(home, env, stand_in),
    )
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "stand-in")
    write_apps(bench.home)
    return Machines(bench, tmp_path / "machine")


def test_a_run_from_issue_to_first_gate(machines: Machines) -> None:
    machines.bench.play({}, type="small_fix")
    told = machines.event("issues", labeled())
    run = told["run"]
    assert (told["has_step"], told["issue"], told["minutes"]) == ("true", "7", "360")
    assert "The run has started" in machines.message()
    while machines.work_and_save(run)["more"] == "true":
        told = machines.event("workflow_dispatch", {"inputs": {"run": run}})
        assert told["has_step"] == "true"
        assert machines.message() == ""
    assert "/approve gate-3" in machines.message()
    assert f"{PULL}1" in machines.message()
    told = machines.event("issue_comment", comment("/approve gate-3"))
    assert told["has_step"] == "true"
    assert "approved Gate 3" in machines.message()
    assert "The change is in the app" in machines.message()
    assert (machines.bench.app / "src" / "all.txt").is_file()


def test_signals_become_a_run_and_then_tickets(machines: Machines) -> None:
    signals = machines.bench.home / "signals.yaml"
    signals.write_text(yaml.safe_dump(SIGNALS))
    severity = REPO / ".factory" / "severity.md"
    shutil.copy(severity, machines.bench.home / ".factory")
    machines.bench.play({"operate-maintain": [{"answer": ANSWER}]})
    machines.folder.mkdir()
    outputs = ("--outputs", str(machines.folder / "outputs"))
    words = ("operate", "12", str(signals), "--app", "PropertyOS", "--by", RAVI)
    assert machines.factory(*words, *outputs) == 0
    run = machines.outputs()["run"]
    assert run.startswith("0012-operate-")
    machines.event("workflow_dispatch", {"inputs": {"run": run}})
    told = machines.work_and_save(run)
    assert (told["tickets"], told["more"]) == ("1", "false")
    title = (machines.folder / "tickets" / "1.txt").read_text()
    assert title == "PropertyOS, S1: Nobody can log in"


def test_a_run_waits_when_the_code_cannot_be_read(machines: Machines) -> None:
    machines.bench.play({}, type="small_fix")
    run = machines.event("issues", labeled())["run"]
    machines.work_and_save(run)
    machines.event("workflow_dispatch", {"inputs": {"run": run}})
    # The first machine got no code, so it has no archive and no folder either.
    (machines.folder / "step" / "code.tgz").unlink()
    shutil.rmtree(machines.folder / "code")
    machines.lay_out()
    assert machines.work_and_save(run)["more"] == "false"
    assert "APPS_TOKEN" in machines.message()
    assert [seen["agent"] for seen in machines.bench.seen()] == ["intake-router"]


def test_a_refusal_is_posted_and_does_not_fail_the_job(machines: Machines) -> None:
    machines.event("issues", labeled())
    told = machines.event("issue_comment", comment("/stop", by="somebody"))
    assert told["has_step"] == "false"
    assert "Only an approver" in machines.message()


def test_stopping_cancels_and_resuming_wakes_the_others(machines: Machines) -> None:
    machines.event("issues", labeled())
    assert machines.event("issue_comment", comment("/stop"))["cancel"] == "7"
    machines.bench.start("0008-other")
    assert machines.event("issue_comment", comment("/stop all"))["cancel"] == "all"
    told = machines.event("issue_comment", comment("/resume all"))
    assert told["wake"] == "0008-other"


def test_the_reminders_wake_a_run_that_waited_for_the_plan(machines: Machines) -> None:
    report = {"is_error": True, "api_error_status": 429, "result": "Limit reached"}
    machines.bench.play({"intake-router": [{"report": report}]})
    run = machines.event("issues", labeled())["run"]
    assert machines.work_and_save(run)["more"] == "false"
    out, outputs = machines.folder / "reminders", machines.folder / "wake"
    assert machines.factory("remind", "--out", str(out), "--outputs", str(outputs)) == 0
    assert outputs.read_text() == f"wake={run}\n"
    assert not list(out.iterdir())
    told = machines.event("workflow_dispatch", {"inputs": {"run": run}})
    assert told["has_step"] == "true"


def test_an_issue_gets_only_one_run(machines: Machines) -> None:
    machines.event("issues", labeled())
    machines.event("issues", labeled())
    assert "already has a run" in machines.message()


def test_talk_on_an_issue_changes_nothing(machines: Machines) -> None:
    told = machines.event("issue_comment", comment("Thanks!"))
    assert told == {"has_step": "false", "issue": ""}


def test_an_agent_test_without_a_login_ends_at_once(
    machines: Machines,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN")
    home = machines.bench.home
    shutil.copytree(REPO / "tests" / "intake-router", home / "tests" / "intake-router")
    with caplog.at_level("ERROR"):
        assert machines.factory("test", "intake-router") == 1
    assert "Claude access isn't set up yet" in caplog.text


def test_an_agent_test_run_uses_the_stand_in(machines: Machines) -> None:
    home = machines.bench.home
    shutil.copytree(REPO / "tests" / "intake-router", home / "tests" / "intake-router")
    machines.bench.play({}, **FORM)
    kept = machines.folder.with_name("answers.json")
    words = ("test", "intake-router", "--keep", str(kept), "--max-usd")
    assert machines.factory(*words, "1") == 1
    assert not kept.exists()
    assert machines.factory(*words, "5") == 1
    assert len(json.loads(kept.read_text())) == 30


@pytest.mark.parametrize(
    ("agent", "simple"),
    [("intake-router", True), ("product-analyst", False), ("verifier", False)],
)
def test_only_a_plain_form_is_compared_without_a_run(agent: str, simple: bool) -> None:
    factory = load_factory(REPO)
    assert cli.is_only_a_form(factory, load_cases(factory, agent)) is simple


def test_an_agent_that_writes_is_tested_on_the_bench(
    machines: Machines, caplog: pytest.LogCaptureFixture
) -> None:
    home, name = machines.bench.home, "product-analyst"
    shutil.copytree(REPO / "tests" / name, home / "tests" / name)
    kept = machines.folder.with_name("answers.json")
    words = ("test", name, "--only", "phone-demo", "--keep", str(kept))
    with caplog.at_level("INFO"):
        assert machines.factory(*words) == 0
    assert "phone-demo: 9 of 9" in caplog.text
    assert "a part of the test" in caplog.text
    # The same answers can be scored again without any new session.
    words = ("test", name, "--only", "phone-demo", "--answers", str(kept))
    assert machines.factory(*words) == 0


@pytest.mark.parametrize(
    ("chosen", "model"),
    [
        ([], "claude-sonnet-5-6"),
        (["--model", "claude-opus-5-6"], "claude-opus-5-6"),
    ],
)
def test_an_agent_test_says_which_models_worked(
    machines: Machines,
    caplog: pytest.LogCaptureFixture,
    chosen: list[str],
    model: str,
) -> None:
    home = machines.bench.home
    shutil.copytree(REPO / "tests" / "product-analyst", home / "tests/product-analyst")
    # Here the agent uses Opus in real runs, whatever the real roster says.
    roster = home / "roster.yaml"
    text = roster.read_text(encoding="utf-8")
    roster.write_text(text.replace("claude-sonnet-5-6", "claude-opus-5-6"))
    with caplog.at_level("INFO"):
        words = ("test", "product-analyst", "--only", "ratings", *chosen)
        assert machines.factory(*words) == 0
    options = machines.bench.last_seen("product-analyst")["options"]
    assert options[options.index("--model") + 1] == model
    # The grader uses Sonnet, whatever the agent uses.
    used = sorted({"claude-sonnet-5-6", model})
    assert f"models that worked: {', '.join(used)}\n" in caplog.text


def test_a_test_run_several_times_counts_how_often_all_pass(
    machines: Machines, caplog: pytest.LogCaptureFixture
) -> None:
    home = machines.bench.home
    shutil.copytree(REPO / "tests" / "intake-router", home / "tests" / "intake-router")
    machines.bench.play({}, **FORM)
    words = ("test", "intake-router", "--times", "2", "--max-usd", "5")
    with caplog.at_level("INFO"):
        assert machines.factory(*words) == 1
    assert "All pass marks in 0 of 2 runs." in caplog.text


def test_only_agents_with_changed_instructions_and_tests_are_listed() -> None:
    changed = [
        "skills/builder/SKILL.md",
        "skills/builder/more.md",
        "skills/nobody/SKILL.md",
        "agents/verifier.md",
        "skills/verifier",
    ]
    assert instructions_changed(load_factory(REPO), changed) == ["builder"]


def test_changed_agents_are_tested_only_when_switched_on() -> None:
    text = (REPO / ".github/workflows/test-changed.yml").read_text(encoding="utf-8")
    jobs = yaml.safe_load(text)["jobs"]
    assert jobs["test"]["if"] == "vars.TEST_CHANGED_AGENTS == 'true'"
    assert jobs["test"]["permissions"] == {"contents": "read"}
