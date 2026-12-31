"""The factory's own settings, from the copy of the repository that the app runs in."""

from __future__ import annotations

from pathlib import Path

from factory.config import load_apps, load_factory, load_workflow
from factory.starters import read as read_starters
from factory.web.service import Settings
from factory.web.version import version

HOME = Path(__file__).resolve().parents[3]


def settings(home: Path) -> Settings:
    """The agents, gates and apps, from this copy of the repository."""
    factory = load_factory(home)
    folder = home / ".factory"
    return Settings(
        factory,
        load_workflow(factory, folder / "workflow.yaml"),
        load_apps(factory, folder / "apps.yaml"),
        version(home),
        tuple(read_starters(home)),
    )
