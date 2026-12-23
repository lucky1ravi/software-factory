"""Every type of task runs from the request to the end, with its own gates."""

from __future__ import annotations

from typing import Any

import pytest
from conftest import RAVI, RUN, Bench

LOOP = "2 3 "
BUILD = "9 10 6 G3 "
ROUTES = [
    ("new_product", {}, f"1 {LOOP}4 3 G1 5 6 G2 7 8 {BUILD * 2}11 10 G4 12"),
    ("change", {}, f"1 {LOOP}G1 7 8 {'9 10 G3 ' * 2}11 10 G4 12"),
    (
        "change",
        {"changes": ["screens"]},
        f"1 {LOOP}4 3 G1 7 8 {'9 10 G3 ' * 2}11 10 G4 12",
    ),
    (
        "change",
        {"changes": ["data_model"]},
        f"1 {LOOP}G1 5 6 G2 7 8 {BUILD * 2}11 10 G4 12",
    ),
    ("change", {"touches": ["login"]}, f"1 {LOOP}G1 7 8 {BUILD * 2}11 10 G4 12"),
    ("migration", {}, f"1 {LOOP}G1 5 6 G2 7 8 {BUILD * 2}11 10 G4 12"),
    ("document", {}, f"1 {LOOP}G1 5 6 G2 12"),
    ("demo", {}, f"1 {LOOP}4 3 G1"),
    ("small_fix", {}, "1 7 9 10 G3 11 10 G4"),
]


@pytest.mark.parametrize(("kind", "form", "expected"), ROUTES)
def test_a_run_visits_the_planned_agents_and_gates(
    bench: Bench, kind: str, form: dict[str, Any], expected: str
) -> None:
    # Agent 10 can't check releases yet and would ask a person. That isn't tested here.
    (bench.home / "checks" / "verifier.py").unlink()
    app = None if kind == "new_product" else "PropertyOS"
    bench.play({}, type=kind, app=app, **form)
    bench.start()
    visited: list[str] = []
    while bench.state().status != "done":
        state = bench.go()
        done = state.attempts[len([v for v in visited if v[0] != "G"]) :]
        numbers = bench.engine.factory.agents
        visited += [str(numbers[attempt.agent].number) for attempt in done]
        if state.waiting and state.waiting.kind == "code":
            bench.people.resume(RUN, RAVI, "PropertyOS")
        elif state.waiting:
            visited.append(state.waiting.what.replace("gate-", "G"))
            bench.approve(state.waiting.what)
    assert " ".join(visited) == expected


def test_tasks_run_in_order_of_what_they_depend_on(bench: Bench) -> None:
    bench.start()
    bench.go()
    bench.approve("gate-1")
    bench.go()
    assert bench.state().step.task == "T-001"
    bench.approve("gate-3")
    assert bench.go().step.task == "T-002"
    assert "tasks/T-001/09-build-log.md" in bench.files()


@pytest.mark.parametrize(
    ("tasks", "reason"),
    [
        ("tasks: []", "no tasks"),
        ("tasks: [{id: A, depends_on: [B]}, {id: B, depends_on: [A]}]", "wait for"),
        ("tasks: [{id: A, depends_on: [Z]}]", "unknown tasks"),
        ("just text", "can't be used"),
    ],
)
def test_a_task_list_that_makes_no_sense_comes_to_a_person(
    bench: Bench, tasks: str, reason: str
) -> None:
    # Agent 8 has checks for this too. Here, the control program is on its own.
    (bench.home / "checks" / "task_planner.py").unlink()
    bench.play({"task-planner": [{"tasks": tasks}]})
    bench.start()
    bench.go()
    bench.approve("gate-1")
    waiting = bench.go().waiting
    assert waiting is not None
    assert waiting.kind == "decision"
    assert reason in waiting.note


def test_the_approval_names_the_exact_files(bench: Bench) -> None:
    bench.start()
    bench.go()
    bench.approve("gate-1")
    approval = bench.state().approvals[0]
    assert (approval.gate, approval.by) == ("gate-1", RAVI)
    assert len(approval.files["02-prd.md"]) == 64
