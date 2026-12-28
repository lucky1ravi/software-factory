"""The AI providers the factory can use, each behind one connector.

A connector says which logins a provider needs, which models it offers, and runs an
agent with it. The rest of the factory only asks for the runner of the active one.
Today there is one connector: Claude Code with Anthropic.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import yaml

from factory.claude import ClaudeCode, Question
from factory.errors import ConfigError
from factory.stepfolder import AgentResult, StepFolder

SETTINGS = ".factory/providers.yaml"
DEFAULT = "anthropic"


class Runner(Protocol):
    """What the factory needs from a provider while it works."""

    def run(self, folder: StepFolder) -> AgentResult:
        """Run the agent of a prepared step."""

    def ask(self, question: Question) -> AgentResult:
        """Get one filled-in form from a model that sees only the question."""


@dataclass(frozen=True)
class Login:
    """One secret that a provider takes. It is kept as a GitHub secret."""

    name: str
    label: str
    help: str


@dataclass(frozen=True)
class Model:
    id: str
    name: str


@dataclass(frozen=True)
class Provider:
    id: str
    name: str
    # Any one of these is enough to sign in.
    logins: tuple[Login, ...]
    # Cheapest first.
    models: tuple[Model, ...]
    runner: Callable[[Path, Mapping[str, str]], Runner]


ANTHROPIC = Provider(
    id=DEFAULT,
    name="Anthropic (Claude)",
    logins=(
        Login(
            "CLAUDE_CODE_OAUTH_TOKEN",
            "Claude plan token",
            "Uses your Claude subscription. Run `claude setup-token` to make one.",
        ),
        Login(
            "ANTHROPIC_API_KEY",
            "API key",
            "Pay for what you use. Made in the Claude Console.",
        ),
    ),
    models=(
        Model("claude-haiku-5-5", "Claude Haiku 5.5 (cheapest)"),
        Model("claude-sonnet-5-6", "Claude Sonnet 5.6 (balanced)"),
        Model("claude-opus-5-6", "Claude Opus 5.6 (strongest)"),
    ),
    runner=lambda home, environment: ClaudeCode(home, environment),  # noqa: PLW0108
)
PROVIDERS = {one.id: one for one in (ANTHROPIC,)}


@dataclass(frozen=True)
class Choice:
    """What a person chose: the provider, and a model where not the usual one."""

    active: str = DEFAULT
    models: Mapping[str, str] | None = None


def parse(text: str) -> Choice:
    """Read the settings file. A choice the factory doesn't know is an error."""
    try:
        data: Any = yaml.safe_load(text) or {}
        active = str(data.get("active", DEFAULT))
        models = {str(k): str(v) for k, v in (data.get("models") or {}).items()}
    except (yaml.YAMLError, AttributeError) as error:
        raise ConfigError(f"{SETTINGS} can't be read: {error}") from error
    problem = problem_with(active, models)
    if problem:
        raise ConfigError(f"{SETTINGS}: {problem}")
    return Choice(active, models)


def problem_with(active: str, models: Mapping[str, str]) -> str:
    provider = PROVIDERS.get(active)
    if not provider:
        return f"There is no provider {active!r}."
    known = {model.id for model in provider.models}
    unknown = sorted(set(models.values()) - known)
    return f"{provider.name} has no model {unknown[0]!r}." if unknown else ""


def read(home: Path) -> Choice:
    path = home / SETTINGS
    return parse(path.read_text("utf-8")) if path.is_file() else Choice()


def written(choice: Choice) -> str:
    """The settings file for this choice."""
    data = {"active": choice.active, "models": dict(choice.models or {})}
    return (
        "# The AI provider, and the model of each agent that isn't the usual one.\n"
        "# Written by the Settings screen of the app.\n"
        + yaml.safe_dump(data, sort_keys=True)
    )


def runner(home: Path, environment: Mapping[str, str]) -> Runner:
    """The connector of the provider that is chosen, ready to work."""
    return PROVIDERS[read(home).active].runner(home, environment)
