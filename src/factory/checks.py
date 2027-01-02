"""Checks made by code after an agent hands over its work."""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Protocol, cast

from factory.code import TestRun, lines_with
from factory.config import App, Factory
from factory.documents import said
from factory.errors import ConfigError
from factory.infrastructure import ServerPlan
from factory.scan import Scans


@dataclass(frozen=True)
class Finding:
    """What a check found.

    The agent can `fix` it, a person has to be `ask`ed, or it's a `note`: a rule that
    the agent chose itself, for a person to check. A note is gone once that person has
    approved. What is `left` is a fault that stays in, or a thing that nobody checked,
    so it stays on the run's list to the end.
    """

    kind: Literal["fix", "ask", "note", "left"]
    text: str


@dataclass(frozen=True)
class CodeFacts:
    """What an agent changed in the app's code, and what the tests say about it.

    `changed` has the part of the patch for each file, `before` the tests without the
    change, and `hidden` the names of the tests that the Builder never sees.
    `parts` says which files belong to which part of the app. `app` is the code itself,
    for an agent that reads it or corrects its documents, and `new_tests` names the test
    files of this run.
    `servers` is what the change would do to the servers.
    """

    changed: Mapping[str, str]
    runs: tuple[TestRun, ...]
    before: TestRun | None = None
    hidden: frozenset[str] = frozenset()
    parts: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    app: Path | None = None
    new_tests: tuple[str, ...] = ()
    # What this run adds to each of those files. Older lines in a file that was there
    # before may name the checks of an earlier change, under the same numbers.
    test_additions: Mapping[str, str] = field(default_factory=dict)
    servers: ServerPlan | None = None
    # What the security checks found, before and after the change.
    scans: Scans | None = None

    def added_lines(self, name: str) -> int:
        """How many lines of a file are new."""
        return len(lines_with("+", self.changed[name]))

    def removed_lines(self, name: str) -> int:
        """How many lines of a file are gone. A changed line counts here too."""
        return len(lines_with("-", self.changed[name]))

    def has(self, name: str, words: str) -> bool:
        """Whether a file of the app has these words. No name leads out of the app."""
        if self.app is None or not words.strip():
            return False
        path = (self.app / name.removeprefix("app/")).resolve()
        if not (path.is_relative_to(self.app.resolve()) and path.is_file()):
            return False
        return said(words, path.read_text(encoding="utf-8", errors="replace"))


@dataclass(frozen=True)
class CheckInput:
    """What an agent's own checks can look at."""

    answer: Mapping[str, Any]
    files: Path
    apps: tuple[App, ...]
    person_answered: bool
    reviews: str | None = None
    task: str | None = None
    code: CodeFacts | None = None
    # The apps of a run that changes several. Empty for one app.
    run_apps: tuple[str, ...] = ()
    # What this step of this agent has put to a person already.
    asked: tuple[str, ...] = ()
    # The walks through the changed app's screens that worked in a browser.
    walked: tuple[str, ...] = ()
    # Whether this agent had a hand-over sent back at this step already.
    failed_before: bool = False
    # Whether this agent's work has passed in this run, so a gate has shown it.
    passed_before: bool = False
    # The run's files as they were before this step, if the run has a folder.
    earlier: Path | None = None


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
