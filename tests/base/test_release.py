"""The starter kit's way to AWS: a person starts it, nothing unchecked gets through."""

from __future__ import annotations

import re
from typing import Any

import pytest
import yaml
from conftest import REPO

STARTER = REPO / "starters/web"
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
    assert 'select(.context == "staging")' in check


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


@pytest.mark.parametrize("kit", ["starters/web", "starters/page"])
def test_each_release_lists_its_parts_and_staging_is_scanned(kit: str) -> None:
    path = REPO / kit / ".github" / "workflows" / "release.yml"
    steps = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"]["release"]["steps"]
    named = {one.get("name"): one for one in steps}
    assert "npm sbom" in named["List every part of this version (SBOM)"]["run"]
    scan = named["Scan staging for weak points"]
    assert "env.TARGET == 'staging'" in scan["if"]
    assert re.search(r"ghcr\.io/zaproxy/zaproxy@sha256:[0-9a-f]{64}", scan["run"])
    assert 'select(.riskcode == "3")' in scan["run"]
    # A scan that fails must fail the release, or production would take the version.
    assert "continue-on-error" not in scan


@pytest.mark.parametrize("kit", ["starters/web", "starters/page"])
def test_staging_is_noted_on_the_commit_that_was_released(kit: str) -> None:
    """A deployment names the newest commit, also when an older one was released."""
    folder = REPO / kit / ".github" / "workflows"
    release = yaml.safe_load((folder / "release.yml").read_text(encoding="utf-8"))
    job = release["jobs"]["release"]
    last = job["steps"][-1]
    # Last, so that a failed step, the scan among them, leaves no note.
    assert last["if"] == "env.TARGET == 'staging'"
    assert "statuses/$VERSION" in last["run"] and "context=staging" in last["run"]
    assert job["permissions"]["statuses"] == "write"
    for name in ("release.yml", "uat.yml"):
        assert "deployments?sha=" not in (folder / name).read_text(encoding="utf-8")


ANY = REPO / "starters/any"


def test_a_project_of_any_kind_is_released_only_with_a_dockerfile() -> None:
    release = yaml.safe_load(
        (ANY / ".github/workflows/release.yml").read_text(encoding="utf-8")
    )
    assert list(release[True]) == ["workflow_dispatch"]
    steps = release["jobs"]["release"]["steps"]
    named = {one.get("name"): one for one in steps}
    assert (
        "-f Dockerfile" in named["Check that there is something to put online"]["run"]
    )
    assert "for check in tests journey" in str(steps[0]["run"])
    assert "/health" in named["Check that the product answers"]["run"]
    assert not any("${{" in one.get("run", "") for one in steps)


def test_its_checks_include_the_two_that_a_release_asks_for() -> None:
    ci = yaml.safe_load((ANY / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    assert set(ci["jobs"]) == {"tests", "journey"}
    for path in (ANY / ".github" / "workflows").glob("*.yml"):
        for used in re.findall(r"\buses: (\S+)", path.read_text(encoding="utf-8")):
            assert re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", used), used


def test_it_names_no_database_and_no_password() -> None:
    for path in (ANY / "infra").glob("*.tf*"):
        text = path.read_text(encoding="utf-8")
        assert "aws_db_" not in text and "database" not in text, path.name
        assert not re.search(r'password\s*=\s*"', text), path.name
