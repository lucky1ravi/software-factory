"""The AI provider and the model of each agent, as a person chose them."""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import REPO

from factory import cli, providers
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
