"""What the design documents promise gets a place, is built, and is proved."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
import yaml
from conftest import REPO

from factory import additions
from factory.config import load_factory

FACTORY = load_factory(REPO)
LATER_AGENTS = (
    "security-reviewer",
    "test-designer",
    "task-planner",
    "builder",
    "verifier",
    "release-engineer",
)
ADDED = """# Added by the design documents

| No | What has to be built | Why | Where | Described in |
| --- | --- | --- | --- | --- |
| B1 | An alarm for errors | Nobody would notice | `infra/` | Architecture |
| B2 | Refuse a text over 64 KB | It could fill the memory | Server | Architecture |
| B3 | Name the person who reads the alarms | It needs a name | By hand | Architecture |
"""


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A list of additions, and a plan that gives each one a place."""
    (tmp_path / additions.FILE).write_text(ADDED)
    write(tmp_path, plan())
    return tmp_path


def plan(**fields: Any) -> dict[str, Any]:
    """Two tasks and three additions, each in its place."""
    found = yaml.safe_load(stand_in.TASKS)
    found["tasks"][0]["additions"] = ["B2"]
    found |= {"for_release": ["B1"], "before_release": ["B3: Name the person."]}
    return {**found, **fields}


def write(folder: Path, what: dict[str, Any]) -> None:
    (folder / additions.TASKS).write_text(yaml.safe_dump(what, sort_keys=False))


def problems(folder: Path, several: bool = False, **fields: Any) -> list[str]:
    promised = additions.promised(folder)
    return list(additions.without_a_place(plan(**fields), promised, several))


def test_every_number_with_a_place_passes(folder: Path) -> None:
    assert additions.promised(folder)["B2"] == "Refuse a text over 64 KB"
    assert problems(folder) == []


def test_a_run_without_documents_needs_nothing(tmp_path: Path) -> None:
    assert additions.promised(tmp_path) == {}
    assert additions.of_task(tmp_path, "T-001") == []
    assert additions.of_the_release(tmp_path) == []
    (tmp_path / additions.FILE).write_text("# Added by the design documents\n\nNone\n")
    assert additions.promised(tmp_path) == {}


@pytest.mark.parametrize(
    ("fields", "problem"),
    [
        ({"for_release": []}, "B1 of 05-additions.md has no place: An alarm"),
        ({"for_release": ["B1", "B2"]}, "B2 of 05-additions.md is in more than one"),
        ({"for_release": ["B1", "B9"]}, "B9 isn't in 05-additions.md"),
        ({"before_release": ["Name the person."]}, "B3 of 05-additions.md has no"),
        ({"first": ["B3: Ask."]}, "B3 of 05-additions.md is in more than one"),
        ({"before_release": [], "other_apps": ["B3"]}, "leave out `other_apps`"),
    ],
)
def test_no_number_gets_lost(
    folder: Path, fields: dict[str, Any], problem: str
) -> None:
    (one,) = problems(folder, **fields)
    assert problem in one


def test_another_app_of_the_run_may_build_it(folder: Path) -> None:
    left = {"before_release": [], "other_apps": ["B3"]}
    assert problems(folder, several=True, **left) == []


def test_each_step_finds_its_own_numbers(folder: Path) -> None:
    assert additions.of_task(folder, "T-001") == ["B2"]
    assert additions.of_task(folder, "T-002") == []
    assert additions.of_the_release(folder) == ["B1", "B3"]


@pytest.mark.parametrize("name", LATER_AGENTS)
def test_whoever_builds_and_checks_gets_the_documents(name: str) -> None:
    spec = next(one for one in FACTORY.agents.values() if one.name == name)
    assert "documents/*.md" in (*spec.needs, *spec.also)
    skill = (REPO / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    assert "`documents/`" in skill
    assert "05-additions.md" in skill


def test_what_has_a_place_is_not_called_unbuilt_when_the_documents_change_later(
    folder: Path, tmp_path: Path
) -> None:
    run = tmp_path / "run"
    (run / "apps/shop").mkdir(parents=True)
    # While the plan is still to come, nothing can be said.
    assert additions.nobody_builds(folder, ["task-planner"], run) == []
    assert len(additions.nobody_builds(folder, ["gate-4"], run)) == 3
    write(run, plan(for_release=[]))
    (left,) = additions.nobody_builds(folder, ["gate-4"], run)
    assert left == "Not built, the design documents ask for it. B1: An alarm for errors"
    # Another app of the same run builds it.
    write(run / "apps/shop", plan(before_release=[]))
    assert additions.nobody_builds(folder, ["gate-4"], run) == []
