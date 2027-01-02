"""Agent 11: the rules for servers, the checks on its plan, and the merge at Gate 4."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
from conftest import RAVI, REPO, RUN, TINY, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.config import load_factory
from factory.errors import NotAllowedError, RecordError
from factory.infrastructure import ServerPlan, judge, read_plan

FACTORY = load_factory(REPO)
AGENT_11, AGENT_10 = "release-engineer", "verifier"
PLAN = "11-release-plan.md"
ALL_RIGHTS = {"Statement": {"Effect": "Allow", "Action": "*", "Resource": "*"}}
ONE_RIGHT = {
    "Statement": [{"Effect": "Allow", "Action": "s3:GetObject", "Resource": "*"}]
}


def resource(
    kind: str,
    *actions: str,
    before: dict[str, Any] | None = None,
    **after: Any,
) -> dict[str, Any]:
    """One entry of a Terraform plan."""
    change = {"actions": list(actions), "before": before, "after": after}
    return {"address": f"{kind}.main", "type": kind, "change": change}


def rule(port: int, last: int | None = None) -> dict[str, Any]:
    """A way in for everyone."""
    return {"from_port": port, "to_port": last or port, "cidr_blocks": ["0.0.0.0/0"]}


DANGEROUS = {
    "a database is deleted": (resource("aws_db_instance", "delete"), "delete"),
    "a database is replaced": (
        resource("aws_db_instance", "delete", "create"),
        "It would replace aws_db_instance.main",
    ),
    "files are deleted": (resource("aws_s3_bucket", "delete"), "delete"),
    "a network is replaced": (resource("aws_subnet", "create", "delete"), "replace"),
    # This one happened: it took PropertyOS off the internet on 4 November.
    "the service directory is replaced": (
        resource("aws_service_discovery_service", "delete", "create"),
        "what uses it, is lost",
    ),
    "somebody gets all rights": (
        resource("aws_iam_policy", "create", policy=json.dumps(ALL_RIGHTS)),
        "do everything with everything",
    ),
    "a role gets all rights inside": (
        resource(
            "aws_iam_role",
            "update",
            inline_policy=[{"policy": json.dumps(ALL_RIGHTS)}],
        ),
        "do everything with everything",
    ),
    "the database port is open": (
        resource("aws_security_group", "update", ingress=[rule(443), rule(5432)]),
        "opens port 5432 to the whole internet",
    ),
    "all ports are open": (
        resource("aws_security_group_rule", "create", type="ingress", **rule(1, 65535)),
        "opens port 1 to 65535",
    ),
    "a database becomes public": (
        resource(
            "aws_db_instance",
            "update",
            before={"publicly_accessible": False},
            publicly_accessible=True,
        ),
        "reachable from the internet",
    ),
    "a protection is switched off": (
        resource(
            "aws_rds_cluster",
            "update",
            before={"deletion_protection": True},
            deletion_protection=False,
        ),
        "lose its protection",
    ),
}
SAFE = {
    "a new database": resource("aws_db_instance", "create", deletion_protection=True),
    "a bigger database": resource("aws_db_instance", "update", allocated_storage=100),
    "a new version of a service": resource(
        "aws_ecs_task_definition", "delete", "create"
    ),
    "a website": resource(
        "aws_security_group", "create", ingress=[rule(80), rule(443)]
    ),
    "a small right": resource("aws_iam_policy", "create", policy=json.dumps(ONE_RIGHT)),
    "an old alarm is gone": resource("aws_cloudwatch_metric_alarm", "delete"),
}


@pytest.mark.parametrize(("change", "problem"), DANGEROUS.values(), ids=DANGEROUS)
def test_a_dangerous_change_is_found(change: dict[str, Any], problem: str) -> None:
    (danger,) = judge([change]).dangers
    assert problem in danger


@pytest.mark.parametrize("change", SAFE.values(), ids=SAFE)
def test_a_safe_change_is_left_alone(change: dict[str, Any]) -> None:
    assert judge([change]).dangers == ()


def test_a_plan_is_read_without_what_stays(tmp_path: Path) -> None:
    path = tmp_path / "plan.json"
    listed = [
        resource("aws_db_instance", "no-op"),
        resource("aws_ecs_service", "delete", "create"),
        resource("aws_ami", "read"),
    ]
    path.write_text(json.dumps({"resource_changes": listed}))
    assert judge(read_plan(path)).changes == ("replace aws_ecs_service.main",)
    path.write_text("{}")
    with pytest.raises(RecordError):
        read_plan(path)


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A plan that passes every check."""
    (tmp_path / PLAN).write_text(stand_in.RELEASE.format(servers="No change"))
    return tmp_path


def found(folder: Path, code: CodeFacts | None = None, **answer: Any) -> list[Finding]:
    """What the checks say about this plan."""
    checks = load_checks(FACTORY, AGENT_11)
    assert checks is not None
    given = {"status": "done", **answer}
    return checks.check(CheckInput(given, folder, (), False, code=code))


def test_a_complete_plan_passes(folder: Path) -> None:
    assert found(folder) == []
    assert found(folder, CodeFacts({}, (), servers=ServerPlan())) == []
    (folder / PLAN).unlink()
    assert len(found(folder)) == 9
    assert found(folder, status="needs_answer") == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("## Database\nNo change", "## Database", 'needs text under "## Database"'),
        ("1. Run `git revert", "- Run `git revert", 'number the steps under "## Undo"'),
        ("| Errors | None | There is one |\n", "", "a table with at least one row"),
    ],
)
def test_each_rule_for_the_plan(folder: Path, old: str, new: str, problem: str) -> None:
    text = (folder / PLAN).read_text()
    assert old in text
    (folder / PLAN).write_text(text.replace(old, new))
    (one,) = found(folder)
    assert problem in one.text


def patch(*lines: str) -> dict[str, str]:
    """A change of one file for the servers."""
    name, text = "infra/main.tf", "\n".join(lines)
    return {name: f"diff --git a/{name} b/{name}\n@@ -1 +1 @@\n{text}\n"}


def test_a_danger_waits_for_a_person(folder: Path) -> None:
    (folder / PLAN).write_text(stand_in.RELEASE.format(servers="A new one"))
    servers = ServerPlan(("delete aws_db_instance.main",), ("It would delete it.",))
    ask, note = found(folder, CodeFacts(patch("+x"), (), servers=servers))
    assert (ask.kind, note.kind) == ("ask", "note")
    assert "It would delete it. Is that right?" in ask.text
    assert "delete aws_db_instance.main" in note.text


def test_without_a_real_plan_the_files_are_checked(folder: Path) -> None:
    (folder / PLAN).write_text(stand_in.RELEASE.format(servers="A new one"))
    gone = 'resource "aws_db_instance" "main" {'
    moved = CodeFacts(patch(f"-{gone}", f"+{gone}"), ())
    assert [finding.kind for finding in found(folder, moved)] == ["note"]
    deleted = found(folder, CodeFacts(patch(f"-{gone}"), ()))
    assert [finding.kind for finding in deleted] == ["ask", "note"]
    assert "aws_db_instance.main, so it would be deleted" in deleted[0].text
    rights = found(folder, CodeFacts(patch('+  actions = ["*"]'), ()))
    assert "gives a right to do everything" in rights[0].text


def test_the_plan_must_not_hide_a_change(folder: Path) -> None:
    hidden, _ = found(folder, CodeFacts(patch("+x"), ()))
    assert 'says "No change"' in hidden.text


def at_gate_4(bench: Bench, **move: Any) -> None:
    """Take a small fix through its merge, and let agent 11 work."""
    bench.play({AGENT_11: [move]}, type="small_fix")
    bench.start()
    bench.go()
    bench.approve("gate-3")
    bench.go()


def test_people_learn_that_nothing_is_released_by_itself(bench: Bench) -> None:
    told = "Nothing is released by itself. A person carries out the plan: `11-rel"
    at_gate_4(bench)
    assert told in bench.engine.messages.now(bench.state())
    said = bench.approve("gate-4")
    assert "The run is finished" in said
    assert told in said


def test_a_change_to_servers_is_merged_at_gate_4(bench: Bench) -> None:
    plan = {"resource_changes": [resource("aws_ecs_service", "create")]}
    at_gate_4(bench, servers={"plan.json": json.dumps(plan)})
    state = bench.state()
    assert (state.status, state.step.name) == ("waiting", "gate-4")
    text = bench.engine.messages.now(state)
    assert "create aws_ecs_service.main" in text
    pull = bench.pulls[-1]
    assert pull.branch == f"factory/{RUN}-gate-4"
    assert pull.title.startswith("Servers for: ")
    assert "## Undo" in pull.body
    bench.approve("gate-4")
    assert (bench.app / "infra" / "plan.json").is_file()
    assert bench.state().status == "done"
    assert "merged/gate-4.patch" in bench.files()


def test_a_dangerous_change_never_reaches_gate_4_unseen(bench: Bench) -> None:
    plan = {"resource_changes": [resource("aws_db_instance", "delete")]}
    at_gate_4(bench, servers={"plan.json": json.dumps(plan)})
    waiting = bench.state().waiting
    assert waiting is not None
    assert (waiting.kind, waiting.what) == ("answer", AGENT_11)
    assert "It would delete aws_db_instance.main" in waiting.note


def test_a_plan_that_cannot_be_made_is_not_a_plan(bench: Bench) -> None:
    code = replace(TINY, commands={**TINY.commands, "plan": "false"})
    bench.apps = (replace(bench.apps[0], code=code), *bench.apps[1:])
    bench.reload()
    with pytest.raises(RecordError, match="no plan for the servers"):
        at_gate_4(bench, servers={"plan.json": "{}"})


def test_a_release_without_new_servers_needs_no_merge(bench: Bench) -> None:
    at_gate_4(bench)
    assert len(bench.pulls) == 1
    assert "merged/gate-3.patch" in bench.last_seen(AGENT_11)["files"]
    bench.people.approve(RUN, "gate-4", RAVI)
    assert bench.state().status == "done"


def test_the_verifier_sends_a_plan_back(bench: Bench) -> None:
    issue = {"where": "Undo", "what": "It loses the new ratings."}
    note = {"note": {"verdict": "fix", "issues": [issue]}}
    bench.play({AGENT_10: [{}, note]}, type="small_fix")
    bench.start()
    bench.go()
    bench.approve("gate-3")
    state = bench.go()
    assert state.step.name == "gate-4"
    assert [a.agent for a in state.attempts][-4:] == [AGENT_11, AGENT_10] * 2
    assert "It loses the new ratings." in bench.last_seen(AGENT_11)["prompt"]


@pytest.mark.parametrize(("name", "count"), [("cases", 3), ("held-back", 1)])
def test_every_test_release_has_what_was_merged(name: str, count: int) -> None:
    cases = load_cases(FACTORY, AGENT_11, name).cases
    assert len(cases) == count
    for case in cases:
        assert len(case.right["known"]) == 2
        assert case.files["merged/gate-3.patch"].startswith("diff --git ")
        assert {"00-request.md", "01-intake.yaml", "code-map.md"} <= case.files.keys()


def test_a_change_without_a_pull_request_can_not_be_approved(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    state.pulls.clear()
    bench.records.save(state)
    with pytest.raises(NotAllowedError, match="/send-back gate-3 verifier: check"):
        bench.approve("gate-3")
    assert not bench.state().approvals
    bench.people.send_back(RUN, "gate-3", RAVI, "verifier: check again")
    bench.go()
    assert "approved" in bench.approve("gate-3")


def test_the_plan_names_every_promise_that_it_sets_up(folder: Path) -> None:
    tasks = stand_in.TASKS + "for_release: [B1]\nbefore_release: ['B12: Ask.']\n"
    (folder / "08-tasks.yaml").write_text(tasks)
    alarm, person = found(folder)
    assert "doesn't name B1 of" in alarm.text
    assert "doesn't name B12 of" in person.text
    text = (folder / PLAN).read_text()
    done = text.replace("## Undo", "The alarm is B1, and B12 is asked.\n\n## Undo")
    (folder / PLAN).write_text(done)
    assert found(folder) == []
