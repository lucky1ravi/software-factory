"""A changed wish: back to the requirements, and every gate asks again."""

from __future__ import annotations

import pytest
from conftest import RAVI, RUN, Bench

from factory.commands import carry_out, read_command
from factory.errors import NotAllowedError


def say(bench: Bench, text: str, by: str = RAVI) -> str:
    found = read_command(text)
    assert found
    return carry_out(bench.people, RUN, by, found)


def test_a_change_goes_back_to_the_requirements(bench: Bench) -> None:
    bench.play({}, type="change")
    bench.start()
    first = bench.go()
    assert first.step.name == "gate-1"
    say(bench, "/approve gate-1")
    later = bench.go()
    assert later.waiting and later.waiting.kind == "gate"
    reply = say(bench, "/change Also show the price of each amenity")
    assert "goes to the requirements first" in reply
    state = bench.state(RUN)
    assert state.step.name == "product-analyst"
    assert "comments/change-1.md" in bench.files(RUN)
    again = bench.go()
    # The first gate asks again, although it was approved before.
    assert again.step.name == "gate-1"
    seen = bench.last_seen("product-analyst")
    assert "comments/change-1.md" in seen["files"]
    assert "The person wants a change" in seen["prompt"]


def test_who_may_change_and_when(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    with pytest.raises(NotAllowedError, match="no requirements"):
        say(bench, "/change Something else")
    with pytest.raises(NotAllowedError, match="Only an approver"):
        say(bench, "/change Something else", by="stranger")
