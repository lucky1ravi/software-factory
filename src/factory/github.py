"""Read the GitHub events that start a run or carry a person's command."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from factory.commands import Command, read_command
from factory.errors import RecordError

LABEL = "factory"


@dataclass(frozen=True)
class NewRequest:
    """An issue that got the factory label."""

    issue: int
    title: str
    body: str
    by: str
    link: str

    @property
    def run_id(self) -> str:
        """The issue's number first, so that comments find their run."""
        words = re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")[:48]
        return f"{prefix(self.issue)}{words or 'request'}".strip("-")

    @property
    def plan_first(self) -> bool:
        """Whether the person asked for a plan of a large product first."""
        return "### Plan first\n\nyes" in self.body.replace("\r\n", "\n")

    @property
    def app(self) -> str | None:
        """The app that the form names, if it names one."""
        body = self.body.replace("\r\n", "\n")
        found = re.search(r"### Which app is it about\?\n\n(.+)", body)
        name = found[1].strip() if found else ""
        return None if name in ("", "_No response_") else name

    @property
    def text(self) -> str:
        """The request exactly as it was written."""
        return f"# {self.title}\n\n{self.body}\n"


@dataclass(frozen=True)
class PersonCommand:
    """A command that a person wrote on a run's issue."""

    issue: int
    by: str
    command: Command


@dataclass(frozen=True)
class GoOn:
    """The previous step asked for the next one."""

    run_id: str

    @property
    def issue(self) -> int:
        """The issue number at the start of the run's name."""
        number = self.run_id.split("-", 1)[0]
        if not number.isdigit():
            raise RecordError(f"{self.run_id} doesn't belong to an issue")
        return int(number)


Arrival = NewRequest | PersonCommand | GoOn


def prefix(issue: int) -> str:
    """How the names of all runs for one issue start."""
    return f"{issue:04d}-"


def read_event(name: str, event: Mapping[str, Any]) -> Arrival | None:
    """Turn an event into something to do, or None when it isn't for the factory."""
    try:
        match name:
            case "issues" if event["label"]["name"] == LABEL:
                issue = event["issue"]
                return NewRequest(
                    issue["number"],
                    issue["title"],
                    issue["body"] or "",
                    event["sender"]["login"],
                    issue["html_url"],
                )
            case "issue_comment":
                return _comment(event)
            case "workflow_dispatch":
                return GoOn(event["inputs"]["run"])
    except (KeyError, TypeError) as error:
        raise RecordError(f"This GitHub event isn't complete: {error}") from error
    return None


def _comment(event: Mapping[str, Any]) -> PersonCommand | None:
    author, issue = event["comment"]["user"], event["issue"]
    # A program can't approve anything, and pull requests have no run.
    if author["type"] == "Bot" or "pull_request" in issue:
        return None
    command = read_command(event["comment"]["body"] or "")
    if command is None:
        return None
    return PersonCommand(issue["number"], author["login"], command)
