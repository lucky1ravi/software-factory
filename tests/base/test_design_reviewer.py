"""Agent 17's fixed checks: every page has a mark, and a weak one goes back."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from factory.checks import CheckInput, load_checks
from factory.config import load_factory

REPO = Path(__file__).parents[2]
FACTORY = load_factory(REPO)
AGENT_17 = "design-reviewer"
REVIEW = """# Review of the design

## Issues

### 1. Blocker: The totals don't help
- Screen: overview, users
- Problem: Three totals in a table.
- Fix: Key figures and a chart.

## Marks

| Screen | Mark | Why |
| --- | --- | --- |
| overview | 2 | Only totals |
| users | 3 | No search |
| door | 5 | Clear and calm |
"""
NAMES = ("overview", "users", "door")
ISSUES = [{"where": "overview, users", "what": "Totals. Add figures and a chart."}]
GOOD = {"status": "done", "verdict": "fix", "issues": ISSUES}


def findings(folder: Path, text: str = REVIEW, **answer: Any) -> str:
    """What the checks say about this review."""
    screens = [{"name": n, "title": n, "role": "Owner", "tags": []} for n in NAMES]
    report = {"screens": screens, "tags": [], "paths": [], "problems": []}
    (folder / "prototype").mkdir()
    (folder / "prototype" / "pages.json").write_text(json.dumps(report))
    (folder / "04-design-review.md").write_text(text, encoding="utf-8")
    checks = load_checks(FACTORY, AGENT_17)
    assert checks is not None
    given = CheckInput(GOOD | answer, folder, (), person_answered=False)
    return "\n".join(finding.text for finding in checks.check(given))


def test_a_complete_review_passes(tmp_path: Path) -> None:
    assert findings(tmp_path) == ""


def test_a_good_prototype_has_no_issues(tmp_path: Path) -> None:
    issues, marks = REVIEW.split("## Marks")
    text = f"{issues.split('### 1')[0]}None\n\n## Marks{marks}"
    text = text.replace("| 2 |", "| 4 |").replace("| 3 |", "| 5 |")
    assert findings(tmp_path, text, verdict="pass", issues=[]) == ""


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("| door | 5 | Clear and calm |\n", "", "door is 0 times"),
        ("| door | 5 |", "| door | 3 |", "door has the mark 3, so it needs"),
        ("| door | 5 |", "| door | 4.5 |", "door needs a whole mark"),
        ("| door | 5 |", "| hall | 5 |", '"hall" has a mark, but'),
        ("- Screen: overview, users", "- Screen: overview, hall", 'the id "hall"'),
        ("- Fix: Key figures and a chart.\n", "", 'needs a line "- Fix: ...'),
        ("### 1. Blocker:", "### 1. Bad:", "must look like"),
        ("1. Blocker:", "1. Suggestion:", 'The verdict must be "pass"'),
        ("- Screen: overview, users", "- Screen: overview", "must list the same"),
    ],
)
def test_each_rule_for_a_review(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    assert problem in findings(tmp_path, REVIEW.replace(old, new))


def test_a_review_asks_nothing(tmp_path: Path) -> None:
    assert "asks no questions" in findings(tmp_path, status="needs_answer")
