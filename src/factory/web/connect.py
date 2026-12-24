"""Add an app that exists already to the factory's settings.

The app writes the change on a branch of its own. A person merges it, so nothing
changes for any run until somebody has read it.
"""

from __future__ import annotations

import textwrap
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from factory.config import form_problems, read_json
from factory.new_app import NAME, REPO
from factory.web.decide import DecisionError

APPS_PATH = ".factory/apps.yaml"
# Coding rules that every app gets, whatever it is written in.
SHARED_RULES = "every-language"


@dataclass(frozen=True)
class Connection:
    """What a person says about an app that they want to connect."""

    name: str
    repo: str
    about: str
    today: str
    personal_data: bool = False
    rules: Sequence[str] = ()
    health: str = ""
    client: str = ""
    consent: str = ""

    @property
    def slug(self) -> str:
        return self.name.strip().lower().replace(" ", "-")


def rule_choices(home: Path) -> list[str]:
    """The languages that the factory has coding rules for."""
    found = (home / ".factory" / "rules").glob("*.md")
    return sorted(path.stem for path in found if path.stem != SHARED_RULES)


def changes(home: Path, listed: str, app: Connection) -> Mapping[str, bytes]:
    """The files to change, from the list of apps as it is now."""
    entry = _entry(home, app)
    apps = yaml.safe_load(listed)["apps"]
    for other in apps:
        if app.slug == other["name"].lower().replace(" ", "-"):
            raise DecisionError(f"There is an app named {other['name']} already.")
        if entry["repo"].lower() == other.get("repo", "").lower():
            raise DecisionError(f"{other['name']} uses that repository already.")
    block = yaml.safe_dump([entry], sort_keys=False, allow_unicode=True, width=1000)
    text = f"{listed.rstrip()}\n{textwrap.indent(block, '  ')}"
    schema = read_json(home / "schemas" / "settings" / "apps.schema.json")
    made = yaml.safe_load(text)
    if form_problems(schema, made) or made["apps"][-1] != entry:
        raise DecisionError("The list of apps couldn't take this. Check the fields.")
    today = app.today.strip().replace("\r\n", "\n")
    return {
        APPS_PATH: text.encode(),
        f".factory/{entry['map']}": f"# {entry['name']} today\n\n{today}\n".encode(),
    }


def _entry(home: Path, app: Connection) -> dict[str, Any]:
    name, repo = app.name.strip(), app.repo.strip()
    about = " ".join(app.about.split())
    if not NAME.fullmatch(name):
        raise DecisionError("A name has 3 to 40 letters, numbers, spaces or hyphens.")
    if not REPO.fullmatch(repo):
        raise DecisionError("Write the repository as owner/name.")
    if not about or not app.today.strip():
        raise DecisionError("Say what the app is for, and what it does today.")
    if unknown := set(app.rules) - set(rule_choices(home)):
        raise DecisionError(f"There are no coding rules for {min(unknown)}.")
    health = app.health.strip()
    if health and not health.startswith("https://"):
        raise DecisionError("The health address starts with https://.")
    client, consent = app.client.strip(), app.consent.strip()
    if consent and not client:
        raise DecisionError("Name the client that gave this permission.")
    entry: dict[str, Any] = {"name": name, "repo": repo, "about": about}
    entry["map"] = f"maps/{app.slug}.md"
    if app.rules:
        chosen = (SHARED_RULES, *sorted(set(app.rules)))
        entry["rules"] = [f"rules/{rule}.md" for rule in chosen]
    if app.personal_data:
        entry["packs"] = ["personal-data"]
    for field, value in (("health", health), ("client", client), ("consent", consent)):
        if value:
            entry[field] = value
    return entry
