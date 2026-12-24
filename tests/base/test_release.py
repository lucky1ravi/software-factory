"""The starter kit's way to AWS: a person starts it, nothing unchecked gets through."""

from __future__ import annotations

import re
from typing import Any

import yaml
from conftest import REPO

STARTER = REPO / "starter"
WORKFLOW = STARTER / ".github" / "workflows" / "release.yml"


def loaded() -> dict[Any, Any]:
    return dict(yaml.safe_load(WORKFLOW.read_text(encoding="utf-8")))


def step(name: str) -> str:
    steps = loaded()["jobs"]["release"]["steps"]
    return str(next(one["run"] for one in steps if one.get("name") == name))


def test_only_a_person_starts_a_release() -> None:
    # YAML reads the key `on` as the word for yes.
    assert list(loaded()[True]) == ["workflow_dispatch"]


def test_it_releases_only_a_tested_commit_of_main_and_staging_first() -> None:
    check = step("Check that this version may be released")
    assert "refs/heads/main" in check
    assert "for check in tests journey" in check
    assert "environment=staging" in check


def test_no_step_puts_what_a_person_typed_into_the_shell() -> None:
    steps = loaded()["jobs"]["release"]["steps"]
    assert not any("${{" in one.get("run", "") for one in steps)


def test_every_outside_action_is_pinned() -> None:
    for path in (STARTER / ".github" / "workflows").glob("*.yml"):
        for used in re.findall(r"\buses: (\S+)", path.read_text(encoding="utf-8")):
            assert re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", used), used


def test_no_password_or_key_is_written_in_the_aws_files() -> None:
    for path in (STARTER / "infra").glob("*.tf*"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"AKIA[0-9A-Z]{16}", text), path.name
        # Every password comes from a random resource, never from a written value.
        assert not re.search(r'password\s*=\s*"', text), path.name


def test_the_database_is_private_and_encrypted() -> None:
    database = (STARTER / "infra" / "database.tf").read_text(encoding="utf-8")
    assert re.search(r"publicly_accessible\s*=\s*false", database)
    assert re.search(r"storage_encrypted\s*=\s*true", database)
