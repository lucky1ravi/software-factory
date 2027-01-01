"""The agents after the Spec Critic know what the requirements say about the list.

The requirements of a new product settle the list of what every product has: some of
their requirements come from it, and a table says what the product leaves out. Whoever
plans from the requirements has to know both, or builds what a person left for later.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml
from conftest import REPO

LIST = "product-standard.md"
REQUIREMENTS = "02-prd.md"
# These two write the tables and judge them.
SETTLE_IT = {"product-analyst", "spec-critic"}
# They show, design, judge, test, split or describe what the requirements ask for.
PLAN_FROM_THEM = (
    "prototype-builder",
    "design-reviewer",
    "architect",
    "security-reviewer",
    "test-designer",
    "task-planner",
    "design-writer",
)


def skill(agent: str) -> str:
    return (REPO / "skills" / agent / "SKILL.md").read_text(encoding="utf-8")


def roster() -> dict[str, dict[str, Any]]:
    listed = yaml.safe_load((REPO / "roster.yaml").read_text(encoding="utf-8"))
    return {name: entry for name, entry in listed.items() if isinstance(entry, dict)}


def gets(entry: dict[str, Any]) -> list[str]:
    return [*entry.get("needs", []), *entry.get("also", [])]


@pytest.mark.parametrize("agent", PLAN_FROM_THEM)
def test_an_agent_that_plans_from_the_requirements_knows_the_tables(agent: str) -> None:
    text = skill(agent)
    assert REQUIREMENTS in gets(roster()[agent])
    # A requirement from the list counts like every other.
    assert "- Standard:" in text
    # A row that leaves something out is no work.
    for word in ('"Standard"', '"Later"', '"Taken out"', '"Doesn\'t apply"'):
        assert word in text, f"{agent} doesn't know {word}"


def test_nobody_else_needs_the_requirements_to_work() -> None:
    """A new agent that works from the requirements has to learn the tables too."""
    need = {name for name, entry in roster().items() if REQUIREMENTS in entry["needs"]}
    assert need - SETTLE_IT <= set(PLAN_FROM_THEM)


@pytest.mark.parametrize("agent", ["architect", "test-designer"])
def test_the_design_and_the_tests_are_made_with_the_list(agent: str) -> None:
    """The list says what a point holds and how it is proved."""
    assert LIST in roster()[agent]["also"]


def test_an_agent_that_gets_the_list_is_told_what_it_is() -> None:
    for name, entry in roster().items():
        if LIST in gets(entry):
            assert f"`{LIST}`" in skill(name), f"{name} gets a file it knows nothing of"
