"""Which build of the factory the app is running."""

from __future__ import annotations

import shutil
import subprocess
from datetime import date
from pathlib import Path

# The publish script writes this into the package, which has no git history.
VERSION_FILE = "VERSION"


def version(home: Path) -> str:
    """The commit and its date, such as `ddba71b, 24 Dec 2026`."""
    written = home / VERSION_FILE
    if written.is_file():
        return written.read_text(encoding="utf-8").strip()
    return from_git(home)


def from_git(home: Path) -> str:
    """The same, read from the copy of the repository."""
    git = shutil.which("git")
    if git is None:
        return "unknown"
    command = [git, "-C", str(home), "log", "-1", "--format=%h %cs"]
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return "unknown"
    commit, day = done.stdout.split()
    return f"{commit}, {date.fromisoformat(day):%d %b %Y}"
