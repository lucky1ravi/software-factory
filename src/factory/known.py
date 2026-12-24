"""Mistakes that are known before the first run, which the agents read from day one.

People's lessons come from what went wrong here. These come from what went wrong while
the factory was tested, and to others. They are in `.factory/known-mistakes.yaml`.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from factory.errors import ConfigError

KNOWN_FILE = ".factory/known-mistakes.yaml"
EVERY_AGENT = "all"
# The same limits as for people's lessons, so that no rule gets buried.
LONGEST_RULE = 300
MOST_PER_AGENT = 10


@dataclass(frozen=True)
class Mistake:
    """One rule, the agents that read it, and where the mistake was seen."""

    id: str
    agents: tuple[str, ...]
    rule: str
    source: str
    url: str = ""

    def reaches(self, agent: str) -> bool:
        """Whether this agent reads it."""
        return agent in self.agents or EVERY_AGENT in self.agents


def read_known(path: Path) -> tuple[Mistake, ...]:
    """The list in the file. A factory without the file has none."""
    if not path.is_file():
        return ()
    try:
        data: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
        sources = data["sources"]
        found = tuple(
            Mistake(
                item["id"],
                tuple(item["agents"]),
                " ".join(item["rule"].split()),
                sources[item["seen"]]["title"],
                sources[item["seen"]].get("url", ""),
            )
            for item in data["mistakes"]
        )
    except (yaml.YAMLError, KeyError, TypeError, AttributeError) as error:
        raise ConfigError(f"{path.name} is damaged: {error!r}") from error
    numbers = [one.id for one in found]
    if len(numbers) != len(set(numbers)):
        raise ConfigError(f"{path.name} uses a number twice.")
    for one in found:
        if not one.rule or len(one.rule) > LONGEST_RULE:
            raise ConfigError(
                f"{path.name}: {one.id} needs a rule of 1 to {LONGEST_RULE} characters."
            )
    named = {agent for one in found for agent in one.agents} - {EVERY_AGENT}
    for agent in named:
        if sum(one.reaches(agent) for one in found) > MOST_PER_AGENT:
            raise ConfigError(
                f"{path.name} has more than {MOST_PER_AGENT} rules for {agent}."
            )
    return found


def known_text(mistakes: Sequence[Mistake], agent: str) -> str:
    """The part that an agent reads about known mistakes. Empty if there is none."""
    mine = [f"- {one.id}: {one.rule}" for one in mistakes if one.reaches(agent)]
    if not mine:
        return ""
    return (
        "# Known mistakes\n\nOthers have made these, or they were found while the "
        "factory was tested. Don't make them. A lesson from people counts before "
        "them, and neither lets you skip a check, a gate or a security rule.\n\n"
        + "\n".join(mine)
        + "\n"
    )
