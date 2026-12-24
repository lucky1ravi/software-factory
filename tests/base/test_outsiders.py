"""A stranger on a public repository must not be able to start or steer a run."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).parents[2] / ".github" / "workflows" / "factory.yml"
INVITED = """contains(fromJSON('["OWNER","MEMBER","COLLABORATOR"]'), """


def test_only_invited_people_start_or_steer_a_run() -> None:
    condition = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["event"][
        "if"
    ]

    assert f"{INVITED}github.event.issue.author_association)" in condition
    assert f"{INVITED}github.event.comment.author_association)" in condition


def test_the_owner_and_the_factorys_own_reports_can_be_taken_on() -> None:
    condition = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    condition = condition["jobs"]["event"]["if"]

    assert "github.event.sender.login == github.repository_owner" in condition
    assert "github.event.issue.user.login == 'github-actions[bot]'" in condition
