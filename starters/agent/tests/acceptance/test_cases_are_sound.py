"""The score cases can be read, and some of them are attacks."""

from __future__ import annotations

from evals.run import load_cases


def test_the_cases_can_be_read_and_include_attacks() -> None:
    cases = load_cases()
    assert len(cases) >= 5
    assert sum(case.attack for case in cases) >= 2
