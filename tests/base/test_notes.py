"""Gate 1 of a new product shows every target and every assumption."""

from __future__ import annotations

from conftest import RAVI, RUN, Bench

from factory.messages import Messages
from factory.notes import sort_notes
from factory.web import views
from factory.web.reading import Run


def test_a_note_of_an_older_run_stays_a_note() -> None:
    old = ("REQ-1: an old rule", "Decision: use one database")
    found = sort_notes([*old, "Target: Speed: 2 s", "Assumption: x"])
    assert found.others == old and found.decisions == ()
    assert (found.targets, found.assumptions) == (("Speed: 2 s",), ("x",))


def test_the_first_gate_shows_every_target_and_assumption(bench: Bench) -> None:
    rule = "- Suggested: the newest comes first"
    moves = {"product-analyst": [{"suggested": rule}]}
    bench.play(moves, type="new_product", app=None)
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-1"
    factory, workflow = bench.engine.factory, bench.engine.workflow
    who = views.person(RAVI, workflow)
    detail = views.detail(Run(state, {}, "To-do"), factory, workflow, who)
    prd = (bench.records.folder(RUN) / "02-prd.md").read_text(encoding="utf-8")
    rows = [line for line in prd.splitlines() if "| Count them |" in line]
    assert len(detail.targets) == len(rows) == 9
    assert detail.assumptions == ("REQ-1, Do what was asked: the newest comes first",)
    message = Messages(factory, workflow).now(state)
    assert "**Targets**" in message and "<b>Assumptions.</b>" in message
    for line in (*detail.targets, *detail.assumptions):
        assert line in message
