"""The AI provider and the model of each agent, as a person chose them."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from conftest import REPO

from factory import cli, providers
from factory.claude import Question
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


def test_every_provider_has_a_guide_and_the_usual_models() -> None:
    factory = load_factory(REPO)
    usual = {spec.model for spec in factory.agents.values()}
    for one in providers.PROVIDERS.values():
        assert (REPO / "docs" / "providers" / f"{one.id}.md").is_file()
        assert usual <= {model.id for model in one.models}


@pytest.mark.parametrize(("ok", "status"), [(True, 0), (False, 1)])
def test_the_connection_test_says_whether_the_login_works(
    monkeypatch: pytest.MonkeyPatch, ok: bool, status: int
) -> None:
    class Stand:
        def __init__(self, *_: object) -> None:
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


def test_every_picture_that_a_guide_names_is_there() -> None:
    guides = REPO / "docs" / "providers"
    named = [
        picture
        for guide in guides.glob("*.md")
        for picture in re.findall(r"!\[[^\]]+\]\(([^)]+)\)", guide.read_text("utf-8"))
    ]
    assert named
    assert all((guides / picture).is_file() for picture in named)
