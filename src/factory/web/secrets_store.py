"""Save a provider's login as a GitHub secret, from this computer.

GitHub's own command line does it: it encrypts the value before it leaves, and the
value goes to it as input, never as part of a command. Nothing keeps or shows it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Protocol

from factory.web.decide import DecisionError

SECONDS = 60


class Secrets(Protocol):
    def names(self) -> set[str]:
        """The secrets that are there. Their values can't be read."""

    def save(self, name: str, value: str) -> None:
        """Set one secret."""


class GhSecrets:
    """GitHub's secrets of one repository, through the `gh` command."""

    def __init__(self, repo: str, program: str) -> None:
        self.repo = repo
        self.program = program

    def names(self) -> set[str]:
        found = self._run(["list", "--json", "name"])
        return {str(one["name"]) for one in json.loads(found or "[]")}

    def save(self, name: str, value: str) -> None:
        self._run(["set", name], value)

    def _run(self, words: list[str], text: str | None = None) -> str:
        command = [self.program, "secret", *words, "--repo", self.repo]
        try:
            done = subprocess.run(
                command,
                input=text,
                capture_output=True,
                text=True,
                timeout=SECONDS,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise DecisionError("GitHub's command `gh` didn't answer.") from error
        if done.returncode:
            raise DecisionError(
                "GitHub refused. Run `gh auth login` with an account that may "
                "change this repository's secrets."
            )
        return done.stdout


def find(repo: str) -> GhSecrets | None:
    """The store for this repository, if this computer can reach one."""
    program = shutil.which("gh")
    return GhSecrets(repo, program) if program and repo else None
