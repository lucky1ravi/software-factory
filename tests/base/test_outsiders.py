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
