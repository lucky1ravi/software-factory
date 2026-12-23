"""Fixed rules about an agent's changes. Breaking one stops the run."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from pathlib import Path

from factory.code import CodeOrder, has_links
from factory.stepfolder import matches

# Only forms that nothing else has, because a false alarm stops the run.
SECRETS = {
    "a private key": r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----",
    "an AWS key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "a GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36,}|\bgithub_pat_[A-Za-z0-9_]{50,}",
    "a Claude login": r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    "a Slack address or token": (
        r"\bxox[abeprs]-[A-Za-z0-9-]{10,}|hooks\.slack\.com/services/T\w+/B\w+/\w{10,}"
    ),
    "a Google key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "a Stripe key": r"\b[rs]k_live_[0-9A-Za-z]{20,}",
}


def secrets_in(texts: Mapping[str, str]) -> list[str]:
    """What looks like a password or key, by file. The key itself is never shown."""
    return [
        f"{kind} in {name}"
        for name, text in texts.items()
        for kind, form in SECRETS.items()
        if re.search(form, text)
    ]


def forbidden(changed: Mapping[str, str], order: CodeOrder) -> list[str]:
    """Changed files that the agent must leave alone, and every link.

    Git's own files are never allowed. They could hide a change from the next check.
    """
    return [
        name
        for name, part in changed.items()
        if has_links(part)
        or Path(name).name.startswith(".git")
        or matches(name, order.locked)
        or not matches(name, order.may_change)
    ]


def added(changed: Mapping[str, str]) -> dict[str, str]:
    """Only the new lines of a patch, by file."""
    return {name: "\n".join(_new_lines(part)) for name, part in changed.items()}


def _new_lines(part: str) -> Iterable[str]:
    return (
        line[1:]
        for line in part.splitlines()
        if line.startswith("+") and not line.startswith("+++ ")
    )
