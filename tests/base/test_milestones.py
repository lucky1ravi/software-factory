"""The next module is designed while the current one is built, and then waits."""

from __future__ import annotations

from pathlib import Path

from conftest import Bench

from factory import milestones
from factory.records import Records
from factory.routes import RouteStep
from factory.state import RunState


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
