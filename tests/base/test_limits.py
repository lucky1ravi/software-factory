"""Money, time, rounds and repeated failures stop a run."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest
from conftest import RAVI, REPO, RUN, Bench

from factory import limits
from factory.config import load_factory, load_workflow


def fix(what: str) -> dict[str, Any]:
    """A review that sends the work back."""
    issue = {"where": "REQ-1", "what": what}
    return {"note": {"verdict": "fix", "issues": [issue]}}


def small_limits(bench: Bench) -> None:
    """Limits that a test can reach."""
    runs = {size: {"usd": 40, "hours": 6} for size in "SML"}
    bench.settings({"limits": {"runs": runs}})


def test_the_limits_are_out_of_the_way_but_the_guards_stay() -> None:
    limits_now = load_workflow(
        load_factory(REPO), REPO / ".factory" / "workflow.yaml"
    ).limits
    # The dearest and longest medium run so far took US$31 and 7 hours.
    assert limits_now.runs["M"].usd >= 400
    assert limits_now.runs["M"].hours >= 60
    assert limits_now.day_usd > max(run.usd for run in limits_now.runs.values())
    assert (limits_now.tries, limits_now.same_failure) == (3, 2)


def test_no_agent_has_a_limit_of_its_own() -> None:
    factory = load_factory(REPO)
    for spec in factory.agents.values():
        # Four hours at least. More, and GitHub would end the job before it's saved.
        assert 4 * 60 <= limits.longest(spec) / 60 <= limits.JOB_MINUTES - 8
        text = (REPO / "agents" / f"{spec.name}.md").read_text(encoding="utf-8")
        assert "maxTurns" not in text


def test_a_session_without_a_report_counts_at_a_usual_amount(bench: Bench) -> None:
    bench.start()
    order = bench.plan().folder.order()  # type: ignore[union-attr]
    assert order.usd == 150
    assert order.counts_usd == pytest.approx(0.25)
    assert bench.state().attempts[-1].counted_usd == pytest.approx(0.25)
    assert bench.state().seconds_worked == 0


def to_the_builder(bench: Bench) -> None:
    """Play a small fix up to the Builder."""
    bench.start()
    bench.go()


def test_a_run_stops_when_its_money_is_used(bench: Bench) -> None:
    small_limits(bench)
    bench.play({"product-analyst": [{"usd": 45}]})
    bench.start()
    state = bench.go()
    assert state.status == "stopped"
    assert "used its US$40" in (state.stop_reason or "")


def test_a_higher_limit_lets_a_stopped_run_go_on(bench: Bench) -> None:
    small_limits(bench)
    bench.play({"product-analyst": [{"usd": 45}]})
    bench.start()
    bench.go()
    bench.people.set_limit(RUN, RAVI, 60)
    bench.people.resume(RUN, RAVI)
    assert bench.go().step.name == "gate-1"


def test_the_last_step_gets_only_the_money_that_is_left(bench: Bench) -> None:
    small_limits(bench)
    bench.play({"product-analyst": [{"usd": 39}]})
    bench.start()
    bench.one_step()
    bench.one_step()
    planned = bench.plan()
    assert planned.folder is not None
    assert planned.folder.order().usd == pytest.approx(0.9)


def test_all_runs_share_one_daily_limit(bench: Bench) -> None:
    bench.settings({"limits": {"day_usd": 10}})
    bench.play({"product-analyst": [{"usd": 9.9}]})
    bench.start("0001-one")
    bench.go("0001-one")
    bench.start("0002-two")
    state = bench.go("0002-two")
    assert "today's US$10" in (state.stop_reason or "")
    bench.clock.forward(days=1)
    bench.people.resume("0002-two", RAVI)
    assert bench.go("0002-two").status == "waiting"


def test_a_step_under_way_counts_at_a_usual_amount(bench: Bench) -> None:
    bench.settings({"limits": {"day_usd": 0.3}})
    bench.start("0001-one")
    bench.start("0002-two")
    bench.plan("0001-one")
    planned = bench.engine.plan("0002-two", bench.step.with_name("other"))
    assert planned.folder is not None
    assert planned.folder.order().usd == pytest.approx(0.05)


def test_the_80_percent_warning_comes_once(bench: Bench) -> None:
    small_limits(bench)
    bench.play({"product-analyst": [{"usd": 33}]})
    bench.start()
    bench.one_step()
    assert "US$33.10 of US$40 of this run's money is used" in bench.one_step()
    assert "⚠️" not in bench.one_step()


def test_a_run_stops_when_its_working_time_is_used(bench: Bench) -> None:
    runs = {size: {"usd": 40, "hours": 0.5} for size in "SML"}
    bench.settings({"limits": {"runs": runs}})
    bench.start()
    bench.one_step()
    bench.one_step(minutes=30)
    assert "0.5 hours of working time" in bench.one_step()
    assert bench.state().status == "stopped"


def test_waiting_for_a_person_costs_no_time(bench: Bench) -> None:
    bench.start()
    bench.go()
    bench.clock.forward(days=3)
    bench.people.approve(RUN, "gate-1", RAVI)
    assert bench.go().step.name == "gate-3"


def test_a_session_that_takes_too_long_is_ended(bench: Bench) -> None:
    bench.play({"intake-router": [{"sleep": 3}]})
    bench.start()
    planned = bench.plan()
    assert planned.folder is not None
    order = planned.folder.order()
    short = planned.folder.path / "order.json"
    text = short.read_text().replace(f'"seconds": {order.seconds}', '"seconds": 1')
    short.write_text(text)
    result = bench.claude.run(planned.folder)
    assert not result.ok
    assert "still working" in (result.problem or "")
    assert result.usd == order.counts_usd


def test_three_rounds_with_the_verifier_are_the_most(bench: Bench) -> None:
    reviews = [fix("The list is empty"), fix("No icon"), fix("Wrong order")]
    bench.play({"verifier": reviews}, type="small_fix")
    to_the_builder(bench)
    state = bench.state()
    builds = [attempt for attempt in state.attempts if attempt.agent == "builder"]
    assert len(builds) == 3
    assert state.waiting is not None
    assert state.waiting.kind == "decision"
    assert "All rounds are used" in state.waiting.note


def test_a_failed_hand_over_is_corrected_and_not_written_again(bench: Bench) -> None:
    record = "adr/1-keep-the-list-in-a-cache.md"
    unfinished = {
        "answer": {"status": "done"},
        "new": f"- A cache: it's fast ({record})",
    }
    moves: dict[str, list[dict[str, Any]]] = {
        "architect": [unfinished, {"writes": False}]
    }
    bench.play(moves, changes=["design"])
    bench.start()
    bench.go()
    bench.people.approve(RUN, "gate-1", RAVI)
    bench.one_step()
    assert "drafts/05-architecture.md" in bench.files()
    assert "05-architecture.md" not in bench.files()
    bench.one_step()
    seen = bench.last_seen("architect")
    assert record in seen["files"]
    assert (
        "What you wrote last time is still there: 05-architecture.md" in seen["prompt"]
    )
    # The second session changed nothing, and all of its files count as its work.
    assert {"05-architecture.md", record} <= bench.files()
    assert not any(name.startswith("drafts") for name in bench.files())


def test_advice_comes_with_the_files_of_the_failed_hand_over(bench: Bench) -> None:
    unfinished = {"answer": {"status": "done"}}
    bench.play({"product-analyst": [unfinished, unfinished]})
    bench.start()
    waiting = bench.go().waiting
    assert waiting is not None
    assert waiting.kind == "decision"
    bench.people.again(RUN, RAVI, "Fill in the form.")
    bench.go()
    assert "02-prd.md" in bench.last_seen("product-analyst")["files"]
    assert "last time" not in bench.last_seen("spec-critic")["prompt"]


def test_the_same_failure_twice_stops_the_loop_early(bench: Bench) -> None:
    reviews = [fix("Expected 3 homes, got 0"), fix("Expected 5 homes, got 1")]
    bench.play({"verifier": reviews}, type="small_fix")
    to_the_builder(bench)
    waiting = bench.state().waiting
    assert waiting is not None
    assert "The same failure came back" in waiting.note


def test_advice_from_a_person_gives_the_builder_fresh_rounds(bench: Bench) -> None:
    reviews = [fix("Expected 3 homes, got 0"), fix("Expected 5 homes, got 1")]
    bench.play({"verifier": reviews}, type="small_fix")
    to_the_builder(bench)
    bench.people.again(RUN, RAVI, "Look at the plan tiers.")
    assert bench.go().step.name == "gate-3"
    assert "comments/again-1.md" in bench.last_seen("builder")["files"]


def test_the_builder_reads_why_its_work_came_back(bench: Bench) -> None:
    bench.play({"verifier": [fix("The list is empty")]}, type="small_fix")
    to_the_builder(bench)
    assert "REQ-1: The list is empty" in bench.last_seen("builder")["prompt"]


def test_open_points_reach_gate_1_after_two_rounds(bench: Bench) -> None:
    bench.play({"spec-critic": [fix("No limit is given"), fix("No role is named")]})
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-1"
    assert state.open_points == ["REQ-1: No role is named"]
    assert "No role is named" in bench.plan().message


def test_what_an_agent_was_not_allowed_to_do_is_kept(bench: Bench) -> None:
    denials = [
        {"tool_name": "Write", "tool_input": {"file_path": "/etc/hosts"}},
        {"tool_name": "Bash", "tool_input": {"command": "curl example.com"}},
        {"tool_name": "Skill"},
    ]
    report = {"permission_denials": denials}
    bench.play({"intake-router": [{"report": report}]})
    bench.start()
    bench.one_step()
    denied = bench.state().attempts[0].denied
    assert denied == ["Write: /etc/hosts", "Bash: curl example.com", "Skill: "]


@pytest.mark.parametrize(
    ("said", "due"),
    [
        ("You've hit your limit, resets 3pm", "2026-12-22T15:02:00+00:00"),
        ("resets 4:10am (Asia/Calcutta)", "2026-12-23T04:12:00+05:30"),
        ("resets Dec 27, 11pm (UTC)", "2026-12-27T23:02:00+00:00"),
        ("resets Jan 2 at 1am", "2027-01-02T01:02:00+00:00"),
        ("Claude AI usage limit reached|1798000000", "2026-12-23T04:28:40+00:00"),
        ("You've hit your limit", None),
        ("resets 3pm (Moon/Base)", None),
        ("resets Feb 31, 3pm", None),
    ],
)
def test_the_reset_time_is_read_from_the_message(said: str, due: str | None) -> None:
    told_at = datetime(2026, 12, 22, 9, 0, tzinfo=UTC)
    found = limits.plan_works_at(said, told_at)
    assert found == (datetime.fromisoformat(due) if due else None)
