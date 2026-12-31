"""Which runs get the list of what every product has, and what it stops there."""

from __future__ import annotations

from typing import Any

import pytest
from conftest import RAVI, RUN, Bench

from factory.errors import ConfigError

LIST = "product-standard.md"
ANALYST = "product-analyst"
CRITIC = "spec-critic"


def new_product(bench: Bench, *moves: dict[str, Any]) -> None:
    bench.play({ANALYST: list(moves)}, type="new_product", app=None)
    bench.start()


def an_older_run(bench: Bench, *moves: dict[str, Any]) -> None:
    """A new product that began before the factory had the list."""
    new_product(bench, *moves)
    (bench.records.folder(RUN) / LIST).unlink()


def test_a_new_run_keeps_a_copy_for_the_analyst_and_the_critic(bench: Bench) -> None:
    new_product(bench)
    assert bench.go().step.name == "gate-1"
    assert LIST in bench.files()
    readers = {seen["agent"] for seen in bench.seen() if LIST in seen["files"]}
    assert readers == {ANALYST, CRITIC}
    # The critic says of every word and point whether it is settled truly.
    path = bench.records.folder(RUN) / "03-spec-review.md"
    review = path.read_text(encoding="utf-8")
    assert "| accounts | yes |" in review
    assert "| S-1 | yes |" in review


def test_a_later_change_of_the_list_does_not_reach_a_run(bench: Bench) -> None:
    new_product(bench)
    copy = bench.records.folder(RUN) / LIST
    before = copy.read_text(encoding="utf-8")
    with (bench.home / ".factory" / LIST).open("a", encoding="utf-8") as file:
        file.write("\nA later thought.\n")
    bench.reload()
    bench.go()
    assert copy.read_text(encoding="utf-8") == before


def test_requirements_that_pass_over_the_list_go_back(bench: Bench) -> None:
    new_product(bench, {"settles": False}, {})
    bench.one_step()
    message = bench.one_step()
    assert '02-prd.md needs a table under "## Kind of product"' in message
    state = bench.state()
    assert (state.status, state.step.name) == ("ready", ANALYST)
    # The second time it settles the list, and the run goes on.
    assert bench.go().step.name == "gate-1"


def test_a_change_to_an_app_settles_nothing(bench: Bench) -> None:
    bench.play({ANALYST: [{"settles": False}]})
    bench.start()
    bench.one_step()
    bench.one_step()
    assert LIST in bench.last_seen(ANALYST)["files"]
    assert bench.state().step.name != ANALYST


def test_a_run_from_before_goes_on_without_the_list(bench: Bench) -> None:
    an_older_run(bench, {"settles": False})
    assert bench.go().step.name == "gate-1"
    assert LIST not in bench.files()
    bench.people.approve(RUN, "gate-1", RAVI)
    bench.one_step()
    assert LIST not in bench.files()


def test_it_gets_the_list_when_a_person_sends_its_requirements_back(
    bench: Bench,
) -> None:
    an_older_run(bench, {"settles": False}, {"settles": False}, {})
    bench.go()
    bench.people.send_back(RUN, "gate-1", RAVI, "Think of the owner")
    assert LIST in bench.files()
    message = bench.one_step()
    assert '02-prd.md needs a table under "## Kind of product"' in message
    assert bench.go().step.name == "gate-1"


def test_it_gets_the_list_when_a_person_changes_the_request(bench: Bench) -> None:
    an_older_run(bench, {"settles": False}, {})
    bench.go()
    bench.people.change(RUN, RAVI, "It also needs a search")
    assert LIST in bench.files()
    assert bench.go().step.name == "gate-1"
    assert "## Kind of product" in (bench.records.folder(RUN) / "02-prd.md").read_text(
        encoding="utf-8"
    )


def test_work_that_goes_back_to_another_agent_brings_no_list(bench: Bench) -> None:
    an_older_run(bench, {"settles": False})
    bench.go()
    bench.people.send_back(RUN, "gate-1", RAVI, "spec-critic Look again")
    assert bench.go().step.name == "gate-1"
    assert LIST not in bench.files()


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("# What every product has\n", "product-standard.md has no points."),
        (
            "## 1. Accounts\n\n| No. | Kind | Counts for | Expected | Proof |\n"
            "| --- | --- | --- | --- | --- |\n| S-1 | always | all | A. | B. |\n",
            "S-1 counts for 'all', which the table of words doesn't have.",
        ),
    ],
)
def test_the_factory_does_not_start_with_a_list_it_cannot_read(
    bench: Bench, text: str, problem: str
) -> None:
    (bench.home / ".factory" / LIST).write_text(text, encoding="utf-8")
    with pytest.raises(ConfigError, match=problem.replace(".", r"\.")):
        bench.reload()
