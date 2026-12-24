"""What the security checks found in a change, in words for its maker and for people."""

from __future__ import annotations

from collections.abc import Iterator

from factory.checks import CodeFacts

# How the check starts when a test fails that the Builder never sees.
HIDDEN_FAILS = "A hidden test for "
# More than this doesn't help anyone. The first ones often cause the others.
MOST_FAILURES = 10
MOST_NOTES = 5


def unsafe(code: CodeFacts) -> Iterator[str]:
    """What the change made less safe. It has to be put right before anyone approves."""
    if code.scans is None:
        return
    serious = [found for found in code.scans.new if found.serious]
    for found in serious[:MOST_FAILURES]:
        yield (
            f"A security check fails. {found.said}. Change the code or the package. "
            "A comment that hides it has no effect."
        )
    left = len(serious) - MOST_FAILURES
    if left > 0:
        yield f"{left} more security checks fail."


def security_notes(code: CodeFacts) -> Iterator[str]:
    if code.scans is None:
        return
    minor = [found for found in code.scans.new if not found.serious]
    for found in minor[:MOST_NOTES]:
        yield f"Security, please look: {found.said}"
    for package in code.scans.added_packages[:MOST_NOTES]:
        licence = package.licence or "licence unknown"
        named = f"{package.name} {package.version} ({licence})"
        yield f"This change adds a package: {named}."
    old = sum(found.serious for found in code.scans.old)
    if old:
        yield (
            f"The app had {old} serious security findings before this change. "
            "They are listed in 09-security-scan.md."
        )
