"""Read the factory's settings files into checked, typed objects."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml
from jsonschema import Draft202012Validator

from factory.errors import ConfigError
from factory.known import KNOWN_FILE, Mistake, read_known
from factory.routes import RouteStep, names_in, parse_step
from factory.standard import IN_A_RUN, read_standard

Size = Literal["S", "M", "L"]
# From the cheapest to the dearest.
MODELS = ("claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6")


@dataclass(frozen=True)
class RunLimit:
    """The most money and working time that one run may use."""

    usd: float
    hours: float


@dataclass(frozen=True)
class Limits:
    """Every number that can stop a run."""

    day_usd: float
    warn_at: float
    tries: int
    same_failure: int
    runs: Mapping[str, RunLimit]
    # How many tasks of a run may be built at the same time. 1 builds one by one.
    builds_at_once: int = 1


@dataclass(frozen=True)
class Gate:
    """A point where a person decides."""

    title: str
    sends_back_to: str


@dataclass(frozen=True)
class Reminders:
    """How long a decision may wait before someone hears about it."""

    approver_after_hours: float
    backup_after_hours: float


@dataclass(frozen=True)
class Workflow:
    """The steps, limits, gates and people of one repository.

    Every run gets a copy of the `shared` files.
    """

    timezone: ZoneInfo
    shared: tuple[Path, ...]
    approvers: tuple[str, ...]
    backup: tuple[str, ...]
    limits: Limits
    reminders: Reminders
    gates: Mapping[str, Gate]
    routes: Mapping[str, tuple[RouteStep, ...]]
    # Who may approve one gate only, beside the approvers.
    gate_approvers: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    # The gates where a risky run needs two different people, and what makes it risky.
    two_person_gates: tuple[str, ...] = ()
    two_person_touches: tuple[str, ...] = ()
    # A product with more requirements than this is cut into milestones.
    milestones_above: int = 20
    # How many milestones, by the number of requirements: (up to, least, most). The
    # last entry has no upper end.
    milestone_sizes: tuple[tuple[int | None, int, int], ...] = ()
    # How many milestones of one product are built at the same time.
    milestones_at_once: int = 1
    # A milestone's gate asks a person only when something is new or changed.
    milestones_ask_what_is_new: bool = True

    def milestones_for(self, requirements: int) -> tuple[int, int] | None:
        """The least and the most milestones for a product of this size."""
        for up_to, least, most in self.milestone_sizes:
            if up_to is None or requirements <= up_to:
                return least, most
        return None

    def may_approve(self, gate: str) -> tuple[str, ...]:
        """Everyone who may approve this gate, each once."""
        people = (*self.approvers, *self.backup, *self.gate_approvers.get(gate, ()))
        return tuple({name.casefold(): name for name in people}.values())


@dataclass(frozen=True)
class CodeUse:
    """What an agent does with an app's code.

    `changes` names the part of the app that it may change. `run` is the command that
    decides afterwards, on another machine, and `times` how often it runs. `reviews` is
    set when the agent gets the code only while it reviews this agent's work. `plans`
    names the part that somebody else changes and this agent plans for. `optional`
    is for an agent that reads the code when there is some, and works without it too.
    """

    changes: str = "nothing"
    run: str | None = None
    times: int = 1
    reviews: str | None = None
    plans: str | None = None
    optional: bool = False


@dataclass(frozen=True)
class AgentSpec:
    """What one agent runs on, what it gets and what it hands over."""

    name: str
    number: int
    title: str
    model: str
    # What a try counts as while its real cost isn't known. It stops no agent.
    usd: Mapping[str, float]
    tools: tuple[str, ...]
    needs: tuple[str, ...]
    also: tuple[str, ...]
    hands_over: tuple[str, ...]
    form: str | None = None
    code: CodeUse | None = None
    # Whether it's started once more to improve what a browser has shown of its page.
    looks_again: bool = False


@dataclass(frozen=True)
class AppCode:
    """Where an app's code is, how to test it, and which parts agents may change.

    `parts` has the paths of each part, by name. Only the commands under `commands` run
    outside the agents' closed box: `set_up` gets the packages, and the others test.
    `plan` is the file that the command of this name writes, for the servers.
    `screens` is the folder of the built web page, which the `build` command makes. With
    both, the factory takes pictures of each change to the app.
    """

    branch: str
    parts: Mapping[str, tuple[str, ...]]
    commands: Mapping[str, str]
    results: str
    coverage: str | None = None
    plan: str | None = None
    java: int | None = None
    environment: Mapping[str, str] = field(default_factory=dict)
    cache: tuple[str, ...] = ()
    screens: str | None = None


@dataclass(frozen=True)
class App:
    """An app that requests can be about."""

    name: str
    about: str
    repo: str | None = None
    client: str | None = None
    consent: str | None = None
    map: Path | None = None
    brand: Path | None = None
    # One file per language or layer. Agents read them as one.
    rules: tuple[Path, ...] = ()
    # Duties of this kind of app, such as for personal data: .factory/packs/<name>.md.
    packs: tuple[Path, ...] = ()
    # "always": every change gets the security review, whatever the request says.
    security_review: str | None = None
    # Where the running app says that it is well. Empty while nothing runs.
    health: str = ""
    code: AppCode | None = None
    # The starter kit that the app was made from, so that it can take later fixes.
    starter: str | None = None

    @property
    def guides(self) -> dict[str, str]:
        """What agents read about this app, by the name that a run gives it."""
        files = {
            "code-map.md": (self.map,) if self.map else (),
            "brand.md": (self.brand,) if self.brand else (),
            "coding-rules.md": self.rules,
            "industry.md": self.packs,
        }
        return {
            name: "\n".join(path.read_text(encoding="utf-8") for path in paths)
            for name, paths in files.items()
            if paths
        }


@dataclass(frozen=True)
class Factory:
    """The factory repository: its agents, forms, limits and checks."""

    home: Path
    agents: Mapping[str, AgentSpec]
    # Mistakes that agents are told about before their work.
    known: tuple[Mistake, ...] = ()
    # Models a person chose on the Settings screen, by agent.
    chosen: Mapping[str, str] = field(default_factory=dict)

    def is_built(self, agent: str) -> bool:
        """An agent counts as built once its worker file exists."""
        return (self.home / "agents" / f"{agent}.md").is_file()

    def model_for(self, agent: str) -> str:
        """The model a person chose for this agent, or else the usual one."""
        return self.chosen.get(agent, self.agents[agent].model)

    def at_most(self, model: str) -> Factory:
        """The same factory, with no agent on a dearer model than this one."""
        agents = {
            name: replace(spec, model=min(spec.model, model, key=MODELS.index))
            for name, spec in self.agents.items()
        }
        chosen = {
            name: min(picked, model, key=MODELS.index)
            for name, picked in self.chosen.items()
        }
        return replace(self, agents=agents, chosen=chosen)

    def form(self, name: str) -> dict[str, Any]:
        """Load one of the forms that agents' answers must match."""
        return read_json(self.home / "schemas" / f"{name}.schema.json")


def read_json(path: Path) -> dict[str, Any]:
    """Read a JSON object, or say which file is wrong."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ConfigError(f"Can't read {path}: {error}") from error
    if not isinstance(data, dict):
        raise ConfigError(f"{path} must hold one object")
    return data


def read_yaml(path: Path) -> Any:
    """Read a YAML file, or say which file is wrong."""
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise ConfigError(f"Can't read {path}: {error}") from error


def form_problems(form: Mapping[str, Any], data: Any) -> list[str]:
    """List every place where the data doesn't match the form."""
    errors = Draft202012Validator(form).iter_errors(data)
    return [
        f"{'.'.join(map(str, error.absolute_path)) or 'answer'}: {error.message}"
        for error in sorted(errors, key=lambda error: list(map(str, error.path)))
    ]


def _checked(home: Path, form: str, path: Path) -> Any:
    data = read_yaml(path)
    schema = read_json(home / "schemas" / "settings" / f"{form}.schema.json")
    problems = form_problems(schema, data)
    if problems:
        raise ConfigError(f"{path.name} is wrong. {'; '.join(problems[:5])}")
    return data


def load_factory(home: Path) -> Factory:
    """Load the roster of agents from the factory repository."""
    raw = _checked(home, "roster", home / "roster.yaml")
    agents = {name: _agent(name, entry) for name, entry in raw.items()}
    unknown = {spec.model for spec in agents.values()} - set(MODELS)
    if unknown:
        raise ConfigError(f"roster.yaml names unknown models: {sorted(unknown)}")
    chosen = _chosen_models(home, agents)
    return Factory(home, agents, known=read_known(home / KNOWN_FILE), chosen=chosen)


def _chosen_models(home: Path, agents: Mapping[str, AgentSpec]) -> dict[str, str]:
    """The models chosen on the Settings screen, for agents that there are."""
    path = home / ".factory" / "providers.yaml"
    if not path.is_file():
        return {}
    listed = (read_yaml(path) or {}).get("models") or {}
    unknown = sorted(set(listed.values()) - set(MODELS))
    if unknown:
        raise ConfigError(f"providers.yaml names unknown models: {unknown}")
    return {name: model for name, model in listed.items() if name in agents}


def _agent(name: str, entry: Mapping[str, Any]) -> AgentSpec:
    fields: dict[str, Any] = {
        key: tuple(value) if isinstance(value, list) else value
        for key, value in entry.items()
    }
    if "code" in fields:
        fields["code"] = CodeUse(**fields["code"])
    return AgentSpec(name=name, **fields)


def load_workflow(factory: Factory, path: Path) -> Workflow:
    """Load workflow.yaml, and check that its names exist."""
    raw = _checked(factory.home, "workflow", path)
    limits = raw["limits"]
    workflow = Workflow(
        timezone=_timezone(raw["timezone"]),
        shared=tuple(path.parent / name for name in raw["shared"]),
        approvers=tuple(raw["approvers"]),
        backup=tuple(raw["backup"]),
        limits=Limits(
            day_usd=limits["day_usd"],
            warn_at=limits["warn_at"],
            tries=limits["tries"],
            same_failure=limits["same_failure"],
            runs={size: RunLimit(**limit) for size, limit in limits["runs"].items()},
            builds_at_once=limits.get("builds_at_once", 1),
        ),
        reminders=Reminders(**raw["reminders"]),
        gates={name: Gate(**gate) for name, gate in raw["gates"].items()},
        routes={
            name: tuple(parse_step(step) for step in steps)
            for name, steps in raw["routes"].items()
        },
        gate_approvers={
            gate: tuple(names)
            for gate, names in (raw.get("gate_approvers") or {}).items()
        },
        two_person_gates=tuple((raw.get("two_people") or {}).get("gates", ())),
        two_person_touches=tuple((raw.get("two_people") or {}).get("touches", ())),
        milestones_above=raw.get("milestones_above", 20),
        milestone_sizes=tuple(
            (one.get("up_to"), one["least"], one["most"])
            for one in raw.get("milestone_sizes", ())
        ),
        milestones_at_once=raw.get("milestones_at_once", 1),
        milestones_ask_what_is_new=raw.get("milestones_ask_what_is_new", True),
    )
    _check_names(factory, workflow)
    for file in workflow.shared:
        if not file.is_file():
            raise ConfigError(f"{path.name} shares {file.name}, but it's missing")
        # A list that can't be read is found here, before a run pays for it.
        if file.name == IN_A_RUN and not read_standard(file).points:
            raise ConfigError(f"{file.name} has no points.")
    return workflow


def _timezone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise ConfigError(f"Unknown timezone: {name}") from error


def _check_names(factory: Factory, workflow: Workflow) -> None:
    named = {*workflow.gate_approvers, *workflow.two_person_gates}
    if named - workflow.gates.keys():
        raise ConfigError(f"workflow.yaml names unknown gates: {sorted(named)}")
    for gate in workflow.two_person_gates:
        if len(workflow.may_approve(gate)) < 2:
            raise ConfigError(
                f"{gate} asks for two people, but only one person may approve it."
            )
    steps = [step for route in workflow.routes.values() for step in route]
    agents = names_in(steps, "agent")
    agents |= {gate.sends_back_to for gate in workflow.gates.values()}
    unknown = agents - factory.agents.keys()
    unknown |= names_in(steps, "gate") - workflow.gates.keys()
    if unknown:
        raise ConfigError(f"workflow.yaml names unknown steps: {sorted(unknown)}")


def load_apps(factory: Factory, path: Path) -> tuple[App, ...]:
    """Load the list of apps that requests can be about."""
    raw = _checked(factory.home, "apps", path)
    return tuple(app_from(entry, path.parent) for entry in raw["apps"])


def app_from(entry: Mapping[str, Any], settings: Path) -> App:
    """One app from its entry, with its guides found under `settings`."""
    fields = dict(entry)
    for name in ("map", "brand"):
        if name in fields:
            fields[name] = _guide(settings, entry, name, fields[name])
    fields["rules"] = tuple(
        _guide(settings, entry, "rules", path) for path in fields.get("rules", ())
    )
    fields["packs"] = tuple(
        _guide(settings, entry, "pack", f"packs/{name}.md")
        for name in fields.get("packs", ())
    )
    if "code" in fields:
        fields["code"] = _app_code(fields["code"])
    return App(**fields)


def _guide(settings: Path, entry: Mapping[str, Any], name: str, path: str) -> Path:
    found = settings / path
    if not found.is_file():
        raise ConfigError(f"The {name} of {entry['name']} is missing: {path}")
    return found


def _app_code(entry: Mapping[str, Any]) -> AppCode:
    parts = {name: tuple(paths) for name, paths in entry["parts"].items()}
    cache = tuple(entry.get("cache", ()))
    return AppCode(**{**entry, "parts": parts, "cache": cache})
