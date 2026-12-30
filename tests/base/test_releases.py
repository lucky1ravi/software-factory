"""What the Today page says about releases."""

from __future__ import annotations

from pathlib import Path

import pytest

from factory.web.releases import RELEASE, UAT, released
from factory.web.remote import AppRun

HOME = Path(__file__).parents[2]
OLD, NEW = "a" * 40, "b" * 40


def release(version: str, where: str, conclusion: str = "success") -> AppRun:
    return AppRun(
        f"Release {version} to {where}", conclusion, f"at-{version[0]}-{where}"
    )


def signed(result: str, version: str) -> AppRun:
    return AppRun(f"UAT {result} {version}", "success", "")


def test_each_environment_shows_its_newest_good_release() -> None:
    found = released(
        [release(NEW, "staging"), release(OLD, "production"), release(OLD, "staging")],
        [signed("passed", OLD)],
    )

    assert found["where"]["staging"] == {
        "version": NEW[:7],
        "at": "at-b-staging",
        "uat": "",
        "newer": "",
    }
    assert found["where"]["production"]["version"] == OLD[:7]
    assert found["where"]["production"]["uat"] == "passed"
    assert found["unknown"] is False


@pytest.mark.parametrize(
    ("conclusion", "said"), [("failure", "failed"), ("", "under way")]
)
def test_a_newer_release_that_is_not_running_is_said(
    conclusion: str, said: str
) -> None:
    found = released([release(NEW, "staging", conclusion), release(OLD, "staging")], [])

    assert found["where"]["staging"]["version"] == OLD[:7]
    assert found["where"]["staging"]["newer"] == said


def test_the_newest_uat_answer_for_a_version_counts() -> None:
    found = released(
        [release(NEW, "staging")], [signed("failed", NEW), signed("passed", NEW)]
    )

    assert found["where"]["staging"]["uat"] == "failed"


def test_a_run_of_an_older_app_is_not_guessed_at() -> None:
    found = released([AppRun("Release", "success", "")], [])

    assert found == {"where": {}, "unknown": True}
    assert released([], []) == {"where": {}, "unknown": False}


@pytest.mark.parametrize("starter", ["starters/web", "starters/page"])
def test_the_starter_names_its_runs_the_way_they_are_read(starter: str) -> None:
    workflows = HOME / starter / ".github/workflows"
    release_name = (
        "run-name: Release ${{ inputs.version || github.sha }} "
        "to ${{ inputs.environment }}"
    )
    uat_name = "run-name: UAT ${{ inputs.result }} ${{ inputs.version }}"

    assert release_name in (workflows / "release.yml").read_text()
    assert uat_name in (workflows / "uat.yml").read_text()
    assert RELEASE.fullmatch(f"Release {OLD} to production")
    assert UAT.fullmatch(f"UAT passed {OLD}")
