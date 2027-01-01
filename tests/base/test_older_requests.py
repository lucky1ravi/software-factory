"""Design documents for a request that began before the factory wrote any."""

from __future__ import annotations

import pytest
from conftest import RAVI, Bench
from test_additions import ADDED
from test_people import say

from factory.errors import NotAllowedError
from factory.papers import files

WRITER = "design-writer"
DOCUMENTS = set(files())


def start_an_older_run(bench: Bench, kind: str = "document") -> None:
    """A run whose route doesn't have the Design Writer's step."""
    bench.play({}, type=kind, changes=["data_model"])
    bench.start()
    bench.one_step()
    state = bench.state()
    state.route = [step for step in state.route if step.name != WRITER]
    bench.records.save(state)


def go_to(bench: Bench, gate: str) -> None:
    """Take the run to this gate, and approve those before it."""
    while (now := bench.go().step.name) != gate:
        bench.approve(now)


def test_a_run_at_a_gate_gets_them_and_asks_again(bench: Bench) -> None:
    start_an_older_run(bench, "change")
    go_to(bench, "gate-2")
    before = bench.state()
    assert not DOCUMENTS & bench.files()
    said = say(bench, RAVI, "/documents")
    assert "The Design Writer writes the four documents." in said
    assert bench.state().step.name == WRITER
    state = bench.go()
    assert state.step.name == "gate-2"
    assert bench.files() >= DOCUMENTS
    assert len(state.route) == len(before.route) + 1
    # Each try still belongs to its own step.
    assert [state.route[a.position].name for a in state.attempts] == [
        a.agent for a in state.attempts
    ]
    # The Task Planner comes later, and gives each number a place.
    assert state.left_over == before.left_over


def test_a_finished_run_gets_them_and_is_finished_again(bench: Bench) -> None:
    start_an_older_run(bench)
    go_to(bench, "gate-2")
    bench.approve("gate-2")
    before = bench.go()
    assert before.status == "done"
    # Its limits were used up.
    before.limit_usd = before.spent_usd
    before.limit_hours = before.seconds_worked / 3600
    bench.records.save(before)
    say(bench, RAVI, "/documents")
    state = bench.go()
    assert state.status == "done"
    assert state.approvals == before.approvals
    assert bench.files() >= DOCUMENTS


def test_what_nobody_builds_any_more_stays_on_the_list(bench: Bench) -> None:
    start_an_older_run(bench)
    go_to(bench, "gate-2")
    # No document names these, so the first try comes back.
    moves = {WRITER: [{"added": ADDED}] * 2}
    bench.play(moves, type="document", changes=["data_model"])
    say(bench, RAVI, "/documents")
    left = bench.go().left_over
    assert any("the design documents ask for it. B1: An alarm" in one for one in left)


def test_it_says_why_it_cannot(bench: Bench) -> None:
    start_an_older_run(bench)
    go_to(bench, "gate-1")
    with pytest.raises(NotAllowedError, match="has no design"):
        say(bench, RAVI, "/documents")
    bench.approve("gate-1")
    go_to(bench, "gate-2")
    with pytest.raises(NotAllowedError, match="Only"):
        say(bench, "stranger", "/documents")
    say(bench, RAVI, "/documents")
    with pytest.raises(NotAllowedError, match="comes by itself"):
        say(bench, RAVI, "/documents")
    bench.go()
    with pytest.raises(NotAllowedError, match="already"):
        say(bench, RAVI, "/documents")


def test_a_run_that_works_is_left_alone(bench: Bench) -> None:
    start_an_older_run(bench, "change")
    go_to(bench, "gate-2")
    bench.approve("gate-2")
    with pytest.raises(NotAllowedError, match="waits at a gate"):
        say(bench, RAVI, "/documents")
