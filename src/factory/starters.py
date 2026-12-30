"""What each starter is, for people: read from the starter itself.

The words are in its ABOUT.yaml. A version is never written there: it is read from the
file that decides it, so the page can't fall behind.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import yaml

from factory.errors import ConfigError
from factory.new_app import KITS

ABOUT = "ABOUT.yaml"
# The order in which people meet them: the usual ones first.
ORDER = ("web", "page", "android", "any", "agent")


def read(home: Path) -> list[dict[str, Any]]:
    """All starters of this factory. One that this copy doesn't have is left out."""
    return [
        _one(home, name)
        for name in ORDER
        if (home / KITS[name].folder / ABOUT).is_file()
    ]


def files(home: Path) -> Iterator[Path]:
    """The files that `read` needs, for a copy of the factory without the starters."""
    for name in ORDER:
        folder = home / KITS[name].folder
        yield folder / ABOUT
        for tool in _about(folder)["stack"]:
            if "file" in tool:
                yield folder / tool["file"]


def _about(folder: Path) -> Mapping[str, Any]:
    about: Mapping[str, Any] = yaml.safe_load(
        (folder / ABOUT).read_text(encoding="utf-8")
    )
    return about


def _one(home: Path, name: str) -> dict[str, Any]:
    folder = home / KITS[name].folder
    about = _about(folder)
    return {
        "id": name,
        "folder": KITS[name].folder,
        "by_hand": False,
        **about,
        "stack": [
            {
                "part": tool["part"],
                "tool": tool["tool"],
                "does": tool["does"],
                "version": _version(folder, tool),
            }
            for tool in about["stack"]
        ],
    }


def _version(folder: Path, tool: Mapping[str, str]) -> str:
    if "file" not in tool:
        # Another tool brings it along, and decides its version.
        return f"With {tool['with']}" if "with" in tool else ""
    found = re.search(tool["find"], (folder / tool["file"]).read_text(encoding="utf-8"))
    if found is None:
        raise ConfigError(
            f"{folder.name}/{tool['file']} doesn't say the version of {tool['tool']} "
            f"in the way that {ABOUT} expects."
        )
    # Some files name the oldest version that works, such as ">= 1.9".
    oldest = re.fullmatch(r">=\s*(\S+)", found[1])
    return f"{oldest[1]} or newer" if oldest else found[1]
