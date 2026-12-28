"""The AI provider and the model of each agent, as a person chose them."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from conftest import REPO

from factory import cli, copilot, providers
from factory.claude import ClaudeCode, Question
from factory.config import load_factory
from factory.errors import ConfigError
from factory.stepfolder import AgentResult


def test_without_a_file_claude_is_used(tmp_path: Path) -> None:
    assert providers.read(tmp_path).active == "anthropic"


def test_what_is_written_reads_back() -> None:
    choice = providers.Choice("anthropic", {"builder": "claude-opus-5-6"})
    assert providers.parse(providers.written(choice)) == choice


@pytest.mark.parametrize(
    "text", ["active: nobody\n", "models: { builder: gpt-9 }\n", "[1]\n"]
)
def test_a_choice_that_the_factory_does_not_know_is_refused(text: str) -> None:
    with pytest.raises(ConfigError):
        providers.parse(text)


def test_every_provider_offers_the_usual_models() -> None:
    factory = load_factory(REPO)
    usual = {spec.model for spec in factory.agents.values()}
    for one in providers.PROVIDERS.values():
        assert usual <= {model.id for model in one.models}


@pytest.mark.parametrize(("ok", "status"), [(True, 0), (False, 1)])
def test_the_connection_test_says_whether_the_login_works(
    monkeypatch: pytest.MonkeyPatch, ok: bool, status: int
) -> None:
    class Stand:
        def __init__(self, *_: object, **__: object) -> None:
            pass

        def ask(self, question: Question) -> AgentResult:
            assert question.model == "claude-haiku-5-5"
            return AgentResult(ok, problem="" if ok else "Refused.")

    monkeypatch.setattr("factory.providers.ClaudeCode", Stand)
    assert cli.main(["--home", str(REPO), "provider-test"]) == status


def test_a_chosen_model_is_the_one_an_agent_gets() -> None:
    factory = load_factory(REPO)
    changed = factory.__class__(
        factory.home, factory.agents, chosen={"builder": "claude-opus-5-6"}
    )
    assert changed.model_for("builder") == "claude-opus-5-6"
    assert changed.model_for("verifier") == factory.agents["verifier"].model
    assert changed.at_most("claude-haiku-5-5").model_for("builder") == (
        "claude-haiku-5-5"
    )


def test_bedrock_gets_its_own_login_and_no_other(tmp_path: Path) -> None:
    choice = providers.Choice("bedrock", settings={"bedrock": {"region": "ap-south-1"}})
    assert providers.parse(providers.written(choice)) == choice
    access = providers.bedrock_access(choice.of("bedrock"))
    environment = {
        "PATH": "p",
        "ANTHROPIC_API_KEY": "a",
        "CLAUDE_CODE_OAUTH_TOKEN": "t",
        "AWS_BEARER_TOKEN_BEDROCK": "b",
    }
    given = ClaudeCode(tmp_path, environment, access=access)._session_environment()
    assert given["AWS_BEARER_TOKEN_BEDROCK"] == "b"
    assert given["CLAUDE_CODE_USE_BEDROCK"] == "1"
    assert given["AWS_REGION"] == "ap-south-1"
    assert "ANTHROPIC_API_KEY" not in given
    assert "CLAUDE_CODE_OAUTH_TOKEN" not in given
    usual = ClaudeCode(tmp_path, environment)._session_environment()
    assert "AWS_BEARER_TOKEN_BEDROCK" not in usual
    model = access.models["claude-opus-5-6"]
    assert model == "global.anthropic.claude-opus-5-6"


@pytest.mark.parametrize(
    "text",
    [
        "settings: { bedrock: { region: 'x; rm' } }\n",
        "settings: { bedrock: { key: secret } }\n",
        "settings: { nobody: {} }\n",
    ],
)
def test_a_setting_that_the_factory_does_not_know_is_refused(text: str) -> None:
    with pytest.raises(ConfigError):
        providers.parse(text)


FORM = {
    "type": "object",
    "required": ["summary"],
    "properties": {"summary": {"type": "string"}},
}


def test_copilots_form_is_read_from_the_end_of_its_answer() -> None:
    text = 'I wrote {"summary": 1} first.\n{"summary": "Done."}\n'
    assert copilot.read_answer(0, text, "", FORM).answer == {"summary": "Done."}
    assert not copilot.read_answer(0, "Done.", "", FORM).ok
    failed = copilot.read_answer(1, "", "Bad token", FORM)
    assert failed.problem == "Copilot stopped: Bad token"


def test_changes_that_are_not_allowed_are_undone(tmp_path: Path) -> None:
    before, work = tmp_path / "before", tmp_path / "work"
    for folder in (before, work):
        folder.mkdir()
        (folder / "00-request.md").write_text("ask", encoding="utf-8")
        (folder / "apps.yaml").write_text("apps", encoding="utf-8")
    (work / "02-brief.md").write_text("mine", encoding="utf-8")
    (work / "00-request.md").write_text("changed", encoding="utf-8")
    (work / "apps.yaml").unlink()
    (work / "extra.sh").write_text("x", encoding="utf-8")
    undone = copilot.keep_allowed(work, before, ["02-brief.md"])
    assert undone == ["00-request.md", "apps.yaml", "extra.sh"]
    assert (work / "00-request.md").read_text("utf-8") == "ask"
    assert (work / "apps.yaml").is_file() and not (work / "extra.sh").exists()
    assert (work / "02-brief.md").read_text("utf-8") == "mine"


def test_copilot_gets_its_own_login_and_no_tools_to_run_commands(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, Any] = {}

    def run(command: list[str], **how: Any) -> Any:
        seen.update(how, command=command)
        return SimpleNamespace(returncode=0, stdout='{"summary": "ok"}', stderr="")

    monkeypatch.setattr("factory.copilot.subprocess.run", run)
    environment = {"PATH": "p", "COPILOT_GITHUB_TOKEN": "c", "ANTHROPIC_API_KEY": "a"}
    own = copilot.Copilot(REPO, environment, {"claude-haiku-5-5": "auto"})
    assert own.ask(Question("claude-haiku-5-5", "Say ok.", FORM, usd=0.2)).ok
    assert seen["env"]["COPILOT_GITHUB_TOKEN"] == "c"
    assert "ANTHROPIC_API_KEY" not in seen["env"]
    command = seen["command"]
    assert "--available-tools=view" in command
    assert "--max-ai-credits=30" in command
    assert command[command.index("--model") + 1] == "auto"


def test_an_agent_that_runs_commands_stops_unless_someone_else_is_chosen(
    tmp_path: Path,
) -> None:
    folder = SimpleNamespace(order=lambda: SimpleNamespace(tools=("Read", "Bash")))
    runner = providers.COPILOT.runner(tmp_path, {}, providers.Choice().of("copilot"))
    result = runner.run(folder)  # type: ignore[arg-type]
    assert not result.ok and result.problem == providers.NO_COMMANDS
