"""The next module is designed while the current one is built, and then waits."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from conftest import FORM, RAVI, RUN, Bench

from factory import design_set, earlier, milestones, papers, product, review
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

    assert held(two) == "run `0001-a`"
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
    assert two.waiting.what == "run `0001-a`"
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
    state.route = [
        RouteStep("gate", "gate-1"),
        RouteStep("agent", "architect"),
        RouteStep("gate", "gate-2"),
        RouteStep("agent", "test-designer"),
    ]
    state.position = 0
    bench.engine.flow.settle(state, folder)
    bench.records.save(state)
    return folder


def test_a_product_in_milestones_ends_at_its_first_approval(bench: Bench) -> None:
    folder = at_the_first_approval(bench, NEW_APP, CUT)
    said = bench.approve("gate-1")
    state = bench.state()
    assert "built in 2 milestones" in said and "M1 can be started" in said
    # What all milestones share is designed once. Then the request ends.
    assert [s.name for s in state.route] == ["gate-1", "architect", "gate-2"]
    state.position, state.status = 3, "done"
    bench.records.save(state)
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


# Milestones of one product: what depends on what, and how many are built at once.

PLAN_OF = {
    "modules": [
        {"id": "M1", "request": "Base.", "depends_on": []},
        {"id": "M2", "request": "Sharing.", "depends_on": ["M1"]},
        {"id": "M3", "request": "Money.", "depends_on": ["M1"]},
        {"id": "M4", "request": "Reports.", "depends_on": ["M2", "M3"]},
    ]
}


def test_waves_come_from_what_depends_on_what() -> None:
    order = milestones.waves({"M1": [], "M2": ["M1"], "M3": ["M1"], "M4": ["M2", "M3"]})
    assert order == {"M1": 1, "M2": 2, "M3": 2, "M4": 3}
    # A circle, and what needs it, get no wave.
    assert milestones.waves({"M1": ["M2"], "M2": ["M1"], "M3": []}) == {"M3": 1}


def test_a_milestone_is_unlocked_when_what_it_needs_is_finished(
    tmp_path: Path,
) -> None:
    records = Records(tmp_path)
    kept = milestones.kept(records, "Bench Tracker")
    kept.parent.mkdir(parents=True)
    kept.write_text(yaml.safe_dump(PLAN_OF))
    build = [RouteStep("agent", "test-designer"), RouteStep("agent", "builder")]

    def make(run: str, number: str, status: str, at: str) -> RunState:
        state = put(records, run, f"# Bench Tracker {number}: x\n", status, at)
        state.route, state.position = list(build), 1
        records.save(state)
        return state

    def held(state: RunState, at_once: int = 2) -> str:
        folder = records.folder(state.run_id)
        return milestones.held_by(records, state, folder, at_once)

    four = make("0004-d", "M4", "ready", "2026-01-04")
    two = make("0002-b", "M2", "ready", "2026-01-02")
    three = make("0003-c", "M3", "ready", "2026-01-03")
    # Nothing is finished, and M1 hasn't even started.
    assert held(two) == "M1, which isn't started"
    one = make("0001-a", "M1", "ready", "2026-01-01")
    assert held(two) == "M1, run `0001-a`" and held(one) == ""
    one.status = "done"
    records.save(one)
    # M1 unlocked M2 and M3, which don't need each other: both are built.
    assert held(two) == "" and held(three) == ""
    assert held(four) == "M2, run `0002-b`"
    # With one at a time, the other waits for the one that is being built.
    assert held(three, at_once=1) == "run `0002-b`"
    two.status = three.status = "done"
    records.save(two)
    records.save(three)
    assert held(four) == ""


def test_the_product_run_ends_after_the_design_of_the_whole(bench: Bench) -> None:
    folder = at_the_first_approval(bench, NEW_APP, CUT)
    said = bench.approve("gate-1")
    state = bench.state()
    assert "the design of what all of them share" in said
    assert [s.name for s in state.route] == ["gate-1", "architect", "gate-2"]
    assert state.step.name == "architect" and state.status == "ready"
    assert milestones.only_planned(state, folder)
    # What depends on what is kept with the plan, for the program.
    assert milestones.needs(bench.records, "Task Desk") == {"M1": [], "M2": []}


def test_a_milestone_run_goes_on_with_the_products_documents(bench: Bench) -> None:
    folder = at_the_first_approval(bench, NEW_APP, CUT)
    (folder / "prototype").mkdir()
    (folder / "prototype" / "index.html").write_text("<p>whole</p>")
    bench.approve("gate-1")
    state = bench.state()
    # The design of what all share is approved, and the product's run ends.
    bench.engine.flow.go_to(state, 3, folder)
    bench.records.save(state)
    assert state.status == "done"
    assert "its documents are now the documents of Task Desk" in [
        event.what for event in state.log
    ]
    # Its second milestone is asked for, from the list.
    bench.play({}, type="new_product", app=None)
    asked = NEW_APP.replace("# Big", "# Task Desk M2: Sharing")
    bench.engine.start("0002-m2", asked, RAVI, "a test")
    bench.one_step("0002-m2")
    own = bench.records.folder("0002-m2")
    about = (own / "product" / "milestone.md").read_text()
    assert "builds milestone M2 of Task Desk" in about and "- REQ-2: Two" in about
    assert (own / "product" / "02-prd.md").read_text().count("### REQ-") == 2
    assert (own / "prototype" / "index.html").read_text() == "<p>whole</p>"


PROMISES = """| No | What has to be built | Why | Where | Described in | Milestone |
| --- | --- | --- | --- | --- | --- |
| B1 | An alarm for errors | Nobody would notice | `infra/` | Architecture | {} |
"""


def test_a_finished_product_run_gets_its_documents_later(bench: Bench) -> None:
    """Its run began before there was a Design Writer, and a person asks for them."""
    folder = at_the_first_approval(bench, NEW_APP, CUT)
    (folder / "05-architecture.md").write_text("# Design\n\n## Parts\nOne.\n")
    (folder / "05-data-model.md").write_text("# Data\n\n## Tables\n")
    bench.approve("gate-1")
    state = bench.state()
    bench.engine.flow.go_to(state, 3, folder)
    bench.records.save(state)
    # The writer first forgets to say which milestone builds its line.
    moves = {"design-writer": [{"added": PROMISES.format(m)} for m in ("", "M2")]}
    bench.play(moves, type="new_product", app=None)
    bench.people.write_documents(RUN, RAVI)
    state = bench.go()
    assert state.status == "done" and milestones.only_planned(state, folder)
    asked = "\n".join(text for a in state.attempts for text in a.problems)
    assert "B1 of 05-additions.md doesn't say which milestone builds it" in asked
    # A milestone builds it, so nothing of it is left over.
    assert not any("Not built" in one for one in state.left_over)
    kept = product.store(bench.records, "Task Desk")
    assert all((kept / name).is_file() for name in papers.files())
    assert (kept / design_set.VERSIONS).is_file()
