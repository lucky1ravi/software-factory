"""The next module is designed while the current one is built, and then waits."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from conftest import FORM, RAVI, RUN, Bench

from factory import earlier, milestones, review
from factory.records import Records
from factory.routes import RouteStep
from factory.state import RunState
from factory.web import views


def put(records: Records, run_id: str, title: str, status: str, at: str) -> RunState:
    state = RunState(run_id, "me", at, "test", 40, 360, [])
    state.status, state.app = status, "Bench Tracker"  # type: ignore[assignment]
    records.save(state)
    records.folder(run_id).joinpath("00-request.md").write_text(title, "utf-8")
    return state


def test_a_later_module_waits_for_the_earlier_one(tmp_path: Path) -> None:
    records = Records(tmp_path)
    one = put(records, "0001-a", "# Bench Tracker M1: sign-in\n", "ready", "2026-01-01")
    two = put(records, "0002-b", "# Bench Tracker M2: list\n", "ready", "2026-01-02")
    fix = put(records, "0003-c", "# Fix a typo\n", "ready", "2026-01-03")

    def held(state: RunState) -> str:
        return milestones.held_by(records, state, records.folder(state.run_id))

    assert held(two) == "0001-a"
    assert held(one) == "" and held(fix) == ""
    one.status = "done"
    records.save(one)
    assert held(two) == ""


def test_it_goes_on_to_a_design_check_when_the_earlier_one_is_done(
    bench: Bench,
) -> None:
    one = put(bench.records, "0001-a", "# PropertyOS M1: x\n", "ready", "2026-01-01")
    two = put(bench.records, "0002-b", "# PropertyOS M2: y\n", "ready", "2026-01-02")
    one.app = two.app = "PropertyOS"
    two.route = [
        RouteStep("agent", "architect"),
        RouteStep("gate", "gate-2"),
        RouteStep("agent", "test-designer"),
    ]
    bench.records.save(one)
    bench.engine.flow.go_to(two, 2, bench.records.folder(two.run_id))
    bench.records.save(two)
    assert two.waiting and two.waiting.kind == "earlier"
    assert two.waiting.what == "0001-a"
    assert bench.people.go_on() == []
    one.status = "done"
    bench.records.save(one)
    assert bench.people.go_on() == ["0002-b"]
    two = bench.records.load("0002-b")
    assert two.status == "ready" and two.step.name == "architect"
    assert two.to_fix == [milestones.CHECK_AGAIN]


# A large product: the size is judged again, and the planner cuts it into milestones.

NEW_APP = (
    "# Big\n\nEverything.\n\n### New app name\n\nTask Desk\n\n"
    "### New app kind\n\nWeb app with sign-in and a database\n"
)
CUT = {
    "modules": [
        {"id": "M1", "request": "Tasks.", "requirements": ["REQ-1"]},
        {"id": "M2", "request": "Sharing.", "requirements": ["REQ-2"]},
    ]
}


def until(bench: Bench, agent: str, session: int = 1) -> RunState:
    """Take steps until this agent's turn comes for the given time."""
    seen = 0
    for _ in range(40):
        state = bench.state()
        if state.status != "ready":
            raise AssertionError(f"the run {state.status}: {state.waiting}")
        if state.step.name == agent:
            seen += 1
            if seen == session:
                return state
        bench.one_step()
    raise AssertionError(f"{agent} never had its turn")


def test_the_size_is_judged_again_when_the_requirements_are_written(
    bench: Bench,
) -> None:
    large = {**FORM, "size": "L", "reason": "61 requirements", "touches": ["login"]}
    bench.play({"intake-router": [{}, {"answer": large}]}, size="M")
    bench.start()
    state = until(bench, "intake-router", 2)
    assert (state.size, state.limit_usd) == ("M", 600)
    said = bench.one_step()
    state = bench.state()
    assert "The size is L now, not M: 61 requirements" in said
    assert (state.size, state.limit_usd, state.limit_hours) == ("L", 2500, 240)
    form = yaml.safe_load((bench.records.folder(RUN) / "01-intake.yaml").read_text())
    # What the first look decided stays. Only the size, and what is touched, change.
    assert (form["size"], form["touches"], form["type"]) == ("L", ["login"], "change")
    assert [step.name for step in state.route].count("product-planner") == 0


def test_a_smaller_size_takes_no_money_away(bench: Bench) -> None:
    small = {**FORM, "size": "S", "reason": "2 requirements"}
    bench.play({"intake-router": [{}, {"answer": small}]}, size="M")
    bench.start()
    until(bench, "intake-router", 2)
    assert "The size is S now, not M" in bench.one_step()
    state = bench.state()
    assert (state.size, state.limit_usd, state.limit_hours) == ("S", 600, 90)


def test_many_requirements_bring_the_planner_before_the_prototype(
    bench: Bench,
) -> None:
    bench.settings({"milestones_above": 0})
    bench.play({}, type="new_product", app=None)
    bench.start()
    until(bench, "intake-router", 2)
    said = bench.one_step()
    state = bench.state()
    assert "too much to build in one go" in said
    names = [step.name for step in state.route]
    at = state.position
    assert names[at : at + 2] == ["product-planner", "prototype-builder"]
    assert bench.plan().folder is not None
    # Sent back to the requirements, the run comes here again and plans once.
    state.position -= 1
    bench.records.save(state)
    bench.one_step()
    assert [s.name for s in bench.state().route].count("product-planner") == 1


def test_few_requirements_go_on_without_milestones(bench: Bench) -> None:
    bench.play({}, type="new_product", app=None)
    bench.start()
    until(bench, "intake-router", 2)
    assert "is done.** The size stays M." in bench.one_step()
    state = bench.state()
    assert state.step.name == "prototype-builder"
    assert "product-planner" not in [step.name for step in state.route]


def at_the_first_approval(bench: Bench, request: str, cut: dict[str, Any]) -> Path:
    """A run with requirements and a cut, waiting for its first approval."""
    bench.engine.start_duty(RUN, "plan", {"00-request.md": request}, RAVI, None)
    folder = bench.records.folder(RUN)
    (folder / "02-prd.md").write_text("### REQ-1: One\n\n### REQ-2: Two\n")
    (folder / "15-product-plan.md").write_text("# The plan\n")
    (folder / "15-modules.yaml").write_text(yaml.safe_dump(cut))
    state = bench.records.load(RUN)
    state.type = "new_product"
    state.route = [RouteStep("gate", "gate-1"), RouteStep("agent", "architect")]
    state.position = 0
    bench.engine.flow.settle(state, folder)
    bench.records.save(state)
    return folder


def test_a_product_in_milestones_ends_at_its_first_approval(bench: Bench) -> None:
    folder = at_the_first_approval(bench, NEW_APP, CUT)
    said = bench.approve("gate-1")
    state = bench.state()
    assert "built in 2 milestones" in said and "Start M1" in said
    assert state.status == "done" and [s.name for s in state.route] == ["gate-1"]
    assert bench.records.memory("Task Desk").read_text() == "# The plan\n"
    # It built nothing, so later work doesn't read it as finished work on the app.
    assert milestones.only_planned(state, folder)
    assert earlier.work(bench.records, "Task Desk") == ""


def test_one_milestone_or_no_name_is_built_as_one_run(bench: Bench) -> None:
    at_the_first_approval(bench, NEW_APP, {"modules": CUT["modules"][:1]})
    assert "milestones" not in bench.approve("gate-1")
    assert bench.state().step.name == "architect"
    assert not bench.records.memory("Task Desk").is_file()


def test_a_cut_that_nothing_can_keep_is_built_whole(bench: Bench) -> None:
    at_the_first_approval(bench, "# Big\n\nEverything.\n", CUT)
    assert "names no app" in bench.approve("gate-1")
    state = bench.state()
    assert state.step.name == "architect" and state.status == "ready"


def test_the_first_approval_shows_the_milestones(bench: Bench) -> None:
    cut = {
        "modules": [
            {
                "id": "M1",
                "name": "My own tasks",
                "in": ["Tasks"],
                "out": ["Sharing"],
                "done_when": ["A person adds a task."],
                "depends_on": [],
                "requirements": ["REQ-1"],
                "request": "Tasks.",
            },
            {"id": "M2", "request": "Sharing.", "depends_on": ["M1"]},
        ]
    }
    found = review.milestones(yaml.safe_dump(cut))
    assert [(one.id, one.name, one.needs) for one in found] == [
        ("M1", "My own tasks", ()),
        ("M2", "M2", ("M1",)),
    ]
    assert (found[0].done_when, found[0].requirements) == (
        ("A person adds a task.",),
        1,
    )
    # One piece is no cut, and a list that can't be read shows nothing.
    assert review.milestones(yaml.safe_dump({"modules": cut["modules"][:1]})) == ()
    assert review.milestones("modules: [") == ()
    at_the_first_approval(bench, NEW_APP, cut)
    assert "15-modules.yaml" in views.list_files(bench.state())
