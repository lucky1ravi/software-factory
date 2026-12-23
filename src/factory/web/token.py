"""Find the GitHub token, or keep the one that a person typed into the app.

The token is kept in your computer's own password store (on Windows, the Credential
Manager). It is never written into a file of this repository.
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess

import keyring
from keyring.errors import KeyringError

VARIABLE = "FACTORY_APP_TOKEN"
SERVICE = "software-factory-app"
log = logging.getLogger(__name__)


def find(repo: str) -> str | None:
    """A token from the environment, the password store or the GitHub tool."""
    token = os.environ.get(VARIABLE)
    if token:
        return token.strip()
    try:
        stored = keyring.get_password(SERVICE, repo)
    except KeyringError as error:
        log.warning("This computer's password store can't be read: %s", error)
        stored = None
    return stored or _from_gh()


def keep(repo: str, token: str) -> None:
    """Remember a token for the next start."""
    try:
        keyring.set_password(SERVICE, repo, token)
    except KeyringError as error:
        log.warning("The token is kept only until the app stops: %s", error)


def _from_gh() -> str | None:
    gh = shutil.which("gh")
    if gh is None:
        return None
    done = subprocess.run(
        [gh, "auth", "token"], capture_output=True, text=True, timeout=10, check=False
    )
    return done.stdout.strip() or None if done.returncode == 0 else None
