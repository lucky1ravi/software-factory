"""Who may approve which gate, and when two people have to."""

from __future__ import annotations

from typing import Any

import pytest
from conftest import RAVI, RUN, Bench

from factory.commands import carry_out, read_command
from factory.errors import ConfigError, NotAllowedError

ASHA, MEENA = "asha", "meena"


def say(bench: Bench, text: str, by: str) -> str:
    found = read_command(text)
    assert found
    return carry_out(bench.people, RUN, by, found)


def at_gate_1(bench: Bench, settings: dict[str, Any], **form: Any) -> None:
    bench.settings(settings)
    bench.play({}, type="change", **form)
    bench.start()
    assert bench.go().step.name == "gate-1"


def test_a_person_can_be_named_for_one_gate_only(bench: Bench) -> None:
    at_gate_1(bench, {"gate_approvers": {"gate-1": [ASHA]}})
    with pytest.raises(NotAllowedError, match="Only .*asha.* can approve gate-1"):
        say(bench, "/approve gate-1", MEENA)
    say(bench, "/approve gate-1", ASHA)
    state = bench.go()
    assert state.step.name != "gate-1"
    # The next gate isn't hers.
    assert state.step.kind == "gate"
    with pytest.raises(NotAllowedError, match="Only"):
        say(bench, f"/approve {state.step.name}", ASHA)


def test_a_sensitive_change_needs_two_different_people(bench: Bench) -> None:
    at_gate_1(
        bench,
        {
            "gate_approvers": {"gate-1": [ASHA]},
            "two_people": {"gates": ["gate-1"], "touches": ["login"]},
        },
        touches=["login"],
    )
    reply = say(bench, "/approve gate-1", RAVI)
    assert "a second person" in reply
    assert bench.state(RUN).step.name == "gate-1"
    with pytest.raises(NotAllowedError, match="second person"):
        say(bench, "/approve gate-1", RAVI)
    say(bench, "/approve gate-1", ASHA)
    state = bench.state(RUN)
    assert state.step.name != "gate-1"
    assert [a.by for a in state.approvals] == [RAVI, ASHA]
    assert not state.first_approvals


def test_a_failed_merge_takes_both_approvals_back(bench: Bench) -> None:
    at_gate_1(
        bench,
        {
            "gate_approvers": {"gate-1": [ASHA]},
            "two_people": {"gates": ["gate-1"], "touches": ["login"]},
        },
        touches=["login"],
    )
    state = bench.state(RUN)
    state.pulls[state.change] = "https://github.com/x/y/pull/1"
    state.open_points = ["REQ-1: It is slow."]
    bench.records.save(state)
    before = state.notes
    say(bench, "/approve gate-1", RAVI)
    say(bench, "/approve gate-1", ASHA)
    assert bench.state(RUN).to_merge
    bench.clock.forward(minutes=1)
    bench.people.merged(RUN, "GitHub refused it.")
    # Whoever looks at the gate again sees all that was there before.
    state = bench.state(RUN)
    assert (state.approvals, state.first_approvals) == ([], [])
    assert state.open_points == ["REQ-1: It is slow."] and state.notes == before
    assert state.waiting and state.waiting.since == bench.clock().isoformat()
    assert "GitHub refused it." in bench.engine.messages.now(state)


def test_a_harmless_change_still_needs_one(bench: Bench) -> None:
    at_gate_1(
        bench,
        {
            "gate_approvers": {"gate-1": [ASHA]},
            "two_people": {"gates": ["gate-1"], "touches": ["payments"]},
        },
        touches=[],
    )
    say(bench, "/approve gate-1", RAVI)
    assert bench.state(RUN).step.name != "gate-1"


def test_two_people_need_two_who_may_approve(bench: Bench) -> None:
    with pytest.raises(ConfigError, match="only one person"):
        bench.settings({"two_people": {"gates": ["gate-3"], "touches": ["login"]}})
