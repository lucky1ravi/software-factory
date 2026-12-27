"""Crashes, the stop button, and going on again."""

from __future__ import annotations

from typing import Any

import pytest
from conftest import RAVI, RUN, Bench

from factory.claude import NO_LOGIN, OLD_LOGIN
from factory.errors import NotAllowedError, RecordError
from factory.stepfolder import StepFolder


def test_a_crash_gets_one_more_try_and_then_a_person(bench: Bench) -> None:
    bench.play({"product-analyst": [{"crash": True}, {"crash": True}]})
    bench.start()
    bench.one_step()
    assert "It gets one more try" in bench.one_step()
    bench.one_step()
    waiting = bench.state().waiting
    assert waiting is not None
    assert waiting.kind == "decision"
    assert "Segmentation fault" in waiting.note


def test_a_crash_counts_at_the_full_limit(bench: Bench) -> None:
    bench.play({"intake-router": [{"crash": True}]})
    bench.start()
    bench.one_step()
    assert bench.state().spent_usd == pytest.approx(0.25)


def test_running_out_of_turns_is_said_plainly(bench: Bench) -> None:
    bench.play({"intake-router": [{"ending": "error_max_turns"}]})
    bench.start()
    assert "used all its turns" in bench.one_step()


def test_a_run_restarts_from_its_last_good_step(bench: Bench) -> None:
    bench.start()
    bench.one_step()
    bench.plan()
    bench.reload()
    assert "is working" in bench.plan().message
    bench.people.resume(RUN, RAVI)
    state = bench.go()
    assert state.step.name == "gate-1"
    outcomes = [(a.agent, a.outcome) for a in state.attempts]
    assert outcomes[:3] == [
        ("intake-router", "passed"),
        ("product-analyst", "broken"),
        ("product-analyst", "passed"),
    ]


def test_a_silent_crash_is_noticed_after_its_time_is_over(bench: Bench) -> None:
    bench.start()
    bench.plan()
    bench.clock.forward(hours=1)
    planned = bench.plan()
    assert planned.folder is not None
    assert [a.outcome for a in bench.state().attempts] == ["broken", None]


def test_a_late_result_of_an_older_try_is_refused(bench: Bench) -> None:
    bench.start()
    old = bench.engine.plan(RUN, bench.step.with_name("old")).folder
    assert old is not None
    old.write_result(bench.claude.run(old))
    bench.people.resume(RUN, RAVI)
    bench.plan()
    with pytest.raises(RecordError, match="older try"):
        bench.engine.save(RUN, old)


def test_stop_ends_a_run_and_its_step_is_not_used(bench: Bench) -> None:
    bench.start()
    folder = bench.plan().folder
    assert folder is not None
    folder.write_result(bench.claude.run(folder))
    bench.people.stop(RUN, RAVI, "")
    assert "isn't used" in bench.engine.save(RUN, folder)
    assert bench.plan().folder is None
    assert "01-intake.yaml" not in bench.files()
    bench.people.resume(RUN, RAVI)
    assert bench.go().step.name == "gate-1"


def test_stop_all_holds_every_run_until_it_is_lifted(bench: Bench) -> None:
    bench.start("0001-one")
    bench.start("0002-two")
    bench.people.stop_all(RAVI, "Something looks wrong.")
    for run in ("0001-one", "0002-two"):
        with pytest.raises(NotAllowedError, match="Something looks wrong"):
            bench.plan(run)
    with pytest.raises(NotAllowedError):
        bench.people.resume_all("somebody")
    bench.people.resume_all(RAVI)
    assert bench.plan("0001-one").folder is not None


def test_a_missing_login_is_explained_and_not_tried_again(bench: Bench) -> None:
    bench.environment.pop("CLAUDE_CODE_OAUTH_TOKEN")
    bench.reload()
    bench.start()
    assert NO_LOGIN in bench.one_step()
    assert bench.state().status == "waiting"
    bench.environment["CLAUDE_CODE_OAUTH_TOKEN"] = "stand-in"
    bench.reload()
    bench.people.again(RUN, RAVI, "")
    assert bench.go().step.name == "gate-1"


def refused(status: int, text: str) -> dict[str, Any]:
    """What a session reports when Claude refuses to start."""
    report = {"is_error": True, "api_error_status": status, "result": text}
    return {"report": report, "usd": 0}


def test_an_old_login_is_not_tried_again(bench: Bench) -> None:
    bench.play({"intake-router": [refused(401, "Unauthorized")]})
    bench.start()
    assert OLD_LOGIN in bench.one_step()
    assert bench.state().status == "waiting"
    assert bench.people.go_on() == []


def test_a_run_goes_on_by_itself_when_the_plan_works_again(bench: Bench) -> None:
    today = refused(429, "You've hit your limit, resets 3pm")
    tomorrow = refused(429, "You've hit your limit, resets 8pm")
    bench.play({"intake-router": [today, today, tomorrow]})
    bench.start()
    message = bench.one_step()
    assert "used up for now.**\n\nYou've hit your limit, resets 3pm" in message
    # The clock stands at 9:00, so there is nothing to try until just after 15:00.
    assert bench.people.go_on() == []
    bench.clock.forward(hours=6, minutes=3)
    assert bench.people.go_on() == [RUN]
    assert bench.one_step() == ""
    bench.clock.forward(days=1)
    assert bench.people.go_on() == [RUN]
    assert "resets 8pm" in bench.one_step()
    bench.clock.forward(hours=30)
    assert bench.people.reminders() == []
    assert bench.people.go_on() == [RUN]
    assert bench.go().step.name == "gate-1"
    assert bench.people.go_on() == []


def test_a_job_is_told_how_long_to_sleep_for_the_plan(bench: Bench) -> None:
    bench.play({"intake-router": [refused(429, "You've hit your limit, resets 3pm")]})
    bench.start()
    assert bench.people.minutes_to_reset(RUN) is None
    bench.one_step()
    # From 9:00 to two minutes after 15:00 is more than one job can sleep. Several
    # sleep it one after the other, so it is told the whole wait.
    whole = bench.people.minutes_to_reset(RUN)
    assert whole is not None and 358 <= whole <= 362
    bench.clock.forward(hours=2)
    minutes = bench.people.minutes_to_reset(RUN)
    assert minutes is not None and 238 <= minutes <= 242
    bench.clock.forward(minutes=minutes)
    assert bench.people.minutes_to_reset(RUN) is None
    assert bench.people.go_on() == [RUN]


def test_nothing_goes_on_while_everything_is_stopped(bench: Bench) -> None:
    bench.play({"intake-router": [refused(429, "resets 3pm")]})
    bench.start()
    bench.one_step()
    bench.people.stop_all(RAVI, "Wait for me.")
    assert bench.people.go_on() == []
    bench.people.resume_all(RAVI)
    bench.people.again(RUN, RAVI, "")
    assert bench.state().status == "ready"


def test_a_run_waits_when_the_next_agent_is_not_built(bench: Bench) -> None:
    worker = bench.home / "agents" / "product-analyst.md"
    worker.unlink()
    bench.start()
    assert "isn't built yet" in bench.one_step()
    worker.touch()
    bench.reload()
    bench.people.resume(RUN, RAVI)
    assert bench.go().step.name == "gate-1"


def test_a_wrong_intake_can_be_corrected_while_the_run_waits(bench: Bench) -> None:
    (bench.home / "agents" / "product-analyst.md").unlink()
    bench.start()
    bench.go()
    bench.people.again(RUN, RAVI, "This is a new product, not a change.")
    bench.one_step()
    files = bench.last_seen("intake-router")["files"]
    assert "comments/again-1.md" in files


@pytest.mark.parametrize("name", ["../other", "UPPER", "", "a/b", "-x"])
def test_a_run_name_can_not_leave_the_records(bench: Bench, name: str) -> None:
    with pytest.raises(RecordError, match="Not a valid run name"):
        bench.records.folder(name)


def test_a_damaged_record_is_reported(bench: Bench) -> None:
    bench.start()
    path = bench.records.folder(RUN) / "state.json"
    path.write_text('{"run_id": "0042-test"}')
    with pytest.raises(RecordError, match="damaged"):
        bench.state()


def test_an_empty_step_folder_has_no_result(bench: Bench) -> None:
    assert StepFolder(bench.step).result() is None


def test_a_stopped_run_goes_on_with_advice_for_the_agent(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.one_step()
    bench.one_step()
    bench.people.stop(RUN, RAVI, "Wrong way.")
    stopped = bench.state()
    assert "`/again` and your advice" in bench.engine.messages.now(stopped)
    with pytest.raises(NotAllowedError, match="what should change"):
        bench.people.again(RUN, RAVI, "")
    said = bench.people.again(RUN, RAVI, "Use the list that is there already.")
    assert "The run goes on." in said
    state = bench.state()
    assert (state.status, state.position) == ("ready", stopped.position)
    assert state.to_fix == ["Follow the comment in comments/again-1.md."]
    note = bench.records.folder(RUN) / "comments" / "again-1.md"
    assert "Use the list that is there already." in note.read_text(encoding="utf-8")
