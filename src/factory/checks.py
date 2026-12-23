"""Checks made by code after an agent hands over its work."""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Protocol, cast

from factory.code import TestRun
from factory.config import App, Factory
from factory.errors import ConfigError


@dataclass(frozen=True)
class Finding:
    """What a check found.

    The agent can `fix` it, a person has to be `ask`ed, or it's a `note`: a rule that
    the agent chose itself, for a person to check.
    """

    kind: Literal["fix", "ask", "note"]
    text: str


@dataclass(frozen=True)
class CodeFacts:
    """What an agent changed in the app's code, and what the tests say about it.

    `changed` has the part of the patch for each file, `before` the tests without the
    change, and `hidden` the names of the tests that the Builder never sees.
    """

    changed: Mapping[str, str]
    runs: tuple[TestRun, ...]
    before: TestRun | None = None
    hidden: frozenset[str] = frozenset()


@dataclass(frozen=True)
class CheckInput:
    """What an agent's own checks can look at."""

    answer: Mapping[str, Any]
    files: Path
    apps: tuple[App, ...]
    person_answered: bool
    reviews: str | None = None
    code: CodeFacts | None = None


class AgentChecks(Protocol):
    """What checks/<agent>.py offers."""

    def check(self, given: CheckInput) -> list[Finding]:
        """Find problems in a real hand-over."""

    def score(
        self, right: Mapping[str, Any], answer: Mapping[str, Any]
    ) -> dict[str, bool]:
        """Compare an answer to a test case with the right one."""


def load_checks(factory: Factory, agent: str) -> AgentChecks | None:
    """Load checks/<agent>.py, with underscores in place of hyphens."""
    path = factory.home / "checks" / f"{agent.replace('-', '_')}.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(f"checks_of_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ConfigError(f"Can't load {path}")
    module = importlib.util.module_from_spec(spec)
    # Dataclasses look up their module by its name, so it must be listed first.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return cast(AgentChecks, module)
