"""The AI providers the factory can use, each behind one connector.

A connector says which logins and settings a provider needs, which models it offers,
and runs an agent with it. The rest of the factory only asks for the runner of the
active one. Anthropic and Amazon Bedrock run Claude Code. GitHub Copilot runs its own
command-line tool, and only for agents that run no commands.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import yaml

from factory import copilot
from factory.claude import Access, ClaudeCode, Question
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
class Setting:
    """One thing about a provider that isn't secret. It is kept in the settings file."""

    name: str
    label: str
    help: str
    default: str
    # What a value may look like.
    pattern: str
    # Where only these may be picked: each as (value, what it is called).
    options: tuple[tuple[str, str], ...] = ()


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
    runner: Callable[[Path, Mapping[str, str], Mapping[str, str]], Runner]
    about: str = ""
    settings: tuple[Setting, ...] = ()


MODELS = (
    Model("claude-haiku-5-5", "Claude Haiku 5.5 (cheapest)"),
    Model("claude-sonnet-5-6", "Claude Sonnet 5.6 (balanced)"),
    Model("claude-opus-5-6", "Claude Opus 5.6 (strongest)"),
)
# The environment variable that holds a Bedrock API key.
BEDROCK_KEY = "AWS_BEARER_TOKEN_BEDROCK"
NO_BEDROCK_LOGIN = (
    "Amazon Bedrock isn't set up yet. Save a Bedrock API key on the AI providers "
    "screen."
)
BEDROCK_REFUSED = (
    "Amazon Bedrock refused the request. The API key may be wrong or expired, or your "
    "AWS account may not have access to this model."
)
# Claude Code's name for each size of model.
SIZES = {
    "claude-haiku-5-5": "HAIKU",
    "claude-sonnet-5-6": "SONNET",
    "claude-opus-5-6": "OPUS",
}
MODEL_ID = r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,199}"


def _anthropic(
    home: Path, environment: Mapping[str, str], _settings: Mapping[str, str]
) -> Runner:
    return ClaudeCode(home, environment)


def bedrock_access(settings: Mapping[str, str]) -> Access:
    """How Claude Code reaches Claude on Bedrock, with these settings."""
    models = {model.id: settings[model.id] for model in MODELS}
    pinned = {f"ANTHROPIC_DEFAULT_{SIZES[k]}_MODEL": v for k, v in models.items()}
    return Access(
        logins=(BEDROCK_KEY,),
        variables={
            "CLAUDE_CODE_USE_BEDROCK": "1",
            "AWS_REGION": settings["region"],
            **pinned,
        },
        models=models,
        no_login=NO_BEDROCK_LOGIN,
        refused=BEDROCK_REFUSED,
        refused_on=(401, 403),
    )


def _bedrock(
    home: Path, environment: Mapping[str, str], settings: Mapping[str, str]
) -> Runner:
    return ClaudeCode(home, environment, access=bedrock_access(settings))


# The setting of Copilot that names who runs the agents that run commands.
COMMANDS_BY = "commands"
NO_COMMANDS = (
    "This agent runs commands, which GitHub Copilot can't do here yet. On the AI "
    "providers screen, choose who runs such agents, or switch provider."
)


class _CopilotRunner:
    """Copilot, except for agents that run commands: those go where a person chose."""

    def __init__(
        self, own: copilot.Copilot, commands: Callable[[], Runner] | None
    ) -> None:
        self.own = own
        self.commands = commands

    def run(self, folder: StepFolder) -> AgentResult:
        if "Bash" not in folder.order().tools:
            return self.own.run(folder)
        if not self.commands:
            return AgentResult(ok=False, problem=NO_COMMANDS, worth_a_retry=False)
        return self.commands().run(folder)

    def ask(self, question: Question) -> AgentResult:
        return self.own.ask(question)


def _copilot(
    home: Path, environment: Mapping[str, str], settings: Mapping[str, str]
) -> Runner:
    models = {model.id: settings[model.id] for model in MODELS}
    other = settings[COMMANDS_BY]
    commands = None
    if other:
        choice = read(home)
        one = PROVIDERS[other]
        commands = lambda: one.runner(home, environment, choice.of(other))  # noqa: E731
    return _CopilotRunner(copilot.Copilot(home, environment, models), commands)


ANTHROPIC = Provider(
    id=DEFAULT,
    name="Anthropic (Claude)",
    about="Claude, straight from Anthropic, on a Claude plan or an API key.",
    logins=(
        Login(
            "CLAUDE_CODE_OAUTH_TOKEN",
            "Claude plan token",
            "Your Claude subscription. Make one with: claude setup-token",
        ),
        Login(
            "ANTHROPIC_API_KEY",
            "API key",
            "Pay for what you use. Made in the Claude Console.",
        ),
    ),
    models=MODELS,
    runner=_anthropic,
)
BEDROCK = Provider(
    id="bedrock",
    name="Amazon Bedrock",
    about="Claude in your own AWS account, paid on your AWS bill.",
    logins=(
        Login(
            BEDROCK_KEY,
            "Bedrock API key",
            "Made in the Amazon Bedrock console, under API keys.",
        ),
    ),
    settings=(
        Setting(
            "region",
            "AWS region",
            "Where your requests are sent, such as us-east-1 or ap-south-1.",
            "us-east-1",
            r"[a-z]{2}(-gov)?-[a-z]+-[0-9]",
        ),
        *(
            Setting(
                model.id,
                f"Bedrock ID of {model.name.split(' (')[0]}",
                "The inference profile ID, or its ARN.",
                f"global.anthropic.{model.id}",
                MODEL_ID,
            )
            for model in MODELS
        ),
    ),
    models=MODELS,
    runner=_bedrock,
)
TIERS = ("cheapest", "balanced", "strongest")
COPILOT = Provider(
    id="copilot",
    name="GitHub Copilot",
    about="The models of your Copilot plan, for the agents that run no commands.",
    logins=(
        Login(
            copilot.TOKEN,
            "Copilot token",
            "A fine-grained GitHub token with the Copilot Requests permission.",
        ),
    ),
    settings=(
        *(
            Setting(
                model.id,
                f"Copilot model for the {tier} choice",
                "A model ID from your plan, or auto. Copilot Free allows only auto.",
                "auto",
                MODEL_ID,
            )
            for model, tier in zip(MODELS, TIERS, strict=True)
        ),
        Setting(
            COMMANDS_BY,
            "Agents that run commands",
            "Builder, Test Designer and Project Starter. Their work goes to it.",
            "",
            "(anthropic|bedrock)?",
            (
                ("", "Stop and say so"),
                ("anthropic", "Use Anthropic"),
                ("bedrock", "Use Amazon Bedrock"),
            ),
        ),
    ),
    models=tuple(
        Model(model.id, f"Copilot, {tier} choice")
        for model, tier in zip(MODELS, TIERS, strict=True)
    ),
    runner=_copilot,
)
PROVIDERS = {one.id: one for one in (ANTHROPIC, BEDROCK, COPILOT)}


@dataclass(frozen=True)
class Choice:
    """What a person chose: the provider, models and the providers' settings."""

    active: str = DEFAULT
    # Models of agents, where not the usual one.
    models: Mapping[str, str] = field(default_factory=dict)
    # Settings of providers, where not the default, by provider.
    settings: Mapping[str, Mapping[str, str]] = field(default_factory=dict)

    def of(self, provider: str) -> dict[str, str]:
        """Every setting of this provider, chosen or default."""
        own = self.settings.get(provider, {})
        return {
            s.name: own.get(s.name, s.default) for s in PROVIDERS[provider].settings
        }


def parse(text: str) -> Choice:
    """Read the settings file. A choice the factory doesn't know is an error."""
    try:
        data: Any = yaml.safe_load(text) or {}
        active = str(data.get("active", DEFAULT))
        models = {str(k): str(v) for k, v in (data.get("models") or {}).items()}
        settings = {
            str(provider): {str(k): str(v) for k, v in values.items()}
            for provider, values in (data.get("settings") or {}).items()
        }
    except (yaml.YAMLError, AttributeError) as error:
        raise ConfigError(f"{SETTINGS} can't be read: {error}") from error
    problem = problem_with(active, models) or next(
        filter(None, (problem_with_settings(*item) for item in settings.items())), ""
    )
    if problem:
        raise ConfigError(f"{SETTINGS}: {problem}")
    return Choice(active, models, settings)


def problem_with(active: str, models: Mapping[str, str]) -> str:
    provider = PROVIDERS.get(active)
    if not provider:
        return f"There is no provider {active!r}."
    known = {model.id for model in provider.models}
    unknown = sorted(set(models.values()) - known)
    return f"{provider.name} has no model {unknown[0]!r}." if unknown else ""


def problem_with_settings(provider: str, values: Mapping[str, str]) -> str:
    one = PROVIDERS.get(provider)
    if not one:
        return f"There is no provider {provider!r}."
    known = {setting.name: setting for setting in one.settings}
    for name, value in values.items():
        if name not in known:
            return f"{one.name} has no setting {name!r}."
        if not re.fullmatch(known[name].pattern, value):
            return f"{known[name].label} can't be {value!r}."
    return ""


def read(home: Path) -> Choice:
    path = home / SETTINGS
    return parse(path.read_text("utf-8")) if path.is_file() else Choice()


def written(choice: Choice) -> str:
    """The settings file for this choice."""
    data: dict[str, Any] = {"active": choice.active, "models": dict(choice.models)}
    if choice.settings:
        data["settings"] = {k: dict(v) for k, v in choice.settings.items()}
    return (
        "# The AI provider, its settings, and the model of each agent that isn't\n"
        "# the usual one. Written by the AI providers screen of the app.\n"
        + yaml.safe_dump(data, sort_keys=True)
    )


def ready(
    home: Path, environment: Mapping[str, str], provider: str = ""
) -> tuple[Provider, Runner]:
    """A provider and its connector, ready to work. The chosen one, if none is named."""
    choice = read(home)
    name = provider or choice.active
    if name not in PROVIDERS:
        raise ConfigError(f"There is no provider {name!r}.")
    one = PROVIDERS[name]
    return one, one.runner(home, environment, choice.of(name))


def runner(home: Path, environment: Mapping[str, str]) -> Runner:
    """The connector of the provider that is chosen, ready to work."""
    return ready(home, environment)[1]
