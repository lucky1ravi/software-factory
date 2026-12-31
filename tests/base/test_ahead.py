"""Tasks that don't wait for each other are built at the same time."""

from __future__ import annotations

import shutil
from typing import Any

import stand_in_claude as stand_in
from conftest import RAVI, RUN, Bench

from factory.stepfolder import StepFolder
from factory.workbench import lay_out, run_agent

# Two tasks that don't need each other. The stand-in's own list has T-002 after T-001.
APART = stand_in.TASKS.replace("depends_on: [T-001]", "depends_on: []")
SAME_FILE = {"also_writes": ["app/src/same.txt"]}


def at_the_first_task(bench: Bench, tasks: str = APART, **moves: Any) -> None:
    """Play up to the point where the first Builder step is next."""
    bench.play({"task-planner": [{"tasks": tasks}], **moves})
    bench.start()
    bench.go()
    bench.approve("gate-1")
    while bench.state().step.name != "builder":
        bench.one_step()


def work_ahead(bench: Bench, task: str) -> StepFolder:
    """What the two machines without records do with an early build."""
    folder = bench.engine.plan_ahead(RUN, task, bench.step.with_name("early")).folder
    assert folder is not None
    copy = bench.home.with_name("copy-early")
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(bench.app, copy)
    lay_out(folder, copy)
    run_agent(bench.claude, folder)
    return folder


def builds(bench: Bench) -> int:
    """How often the Builder really worked."""
    return sum(seen["agent"] == "builder" for seen in bench.seen())


def test_a_task_that_waits_for_nothing_is_built_at_the_same_time(bench: Bench) -> None:
    at_the_first_task(bench)
    main = bench.plan().folder
    assert main is not None
    assert bench.engine.wanted_ahead(RUN) == ["T-002"]
    early = work_ahead(bench, "T-002")
    assert "Work on task T-002 only." in early.order().prompt
    assert bench.engine.wanted_ahead(RUN) == []
    # The run is at T-001 and doesn't wait for this.
    assert not bench.engine.save_ahead(RUN, "T-002", early)
    bench.work(main)
    bench.engine.save(RUN, main)
    assert bench.go().step.name == "gate-3"
    bench.approve("gate-3")
    state = bench.go()
    assert (state.step.name, state.step.task) == ("gate-3", "T-002")
    # Tested on the code with the first task in it, without the Builder working again.
    assert builds(bench) == 2
    second = [a for a in state.attempts if a.agent == "builder"][-1]
    assert (second.task, second.outcome, second.usd) == ("T-002", "passed", 0)
    assert {path.name for path in (bench.app / "src").iterdir()} >= {"T-001.txt"}
    assert not (bench.records.folder(RUN) / "ahead" / "T-002").exists()


def test_an_early_build_costs_money_like_any_other(bench: Bench) -> None:
    at_the_first_task(bench)
    bench.plan()
    before = bench.state().spent_usd
    early = work_ahead(bench, "T-002")
    bench.engine.save_ahead(RUN, "T-002", early)
    result = early.result()
    assert result is not None
    paid = bench.state().ahead[0]
    assert (paid.outcome, paid.usd) == ("passed", result.usd)
    assert bench.state().spent_usd < before


def test_a_task_that_needs_another_waits_for_it(bench: Bench) -> None:
    at_the_first_task(bench, stand_in.TASKS)
    bench.plan()
    assert bench.engine.wanted_ahead(RUN) == []


def test_one_by_one_when_the_settings_say_so(bench: Bench) -> None:
    bench.settings({"limits": {"builds_at_once": 1}})
    at_the_first_task(bench)
    bench.plan()
    assert bench.engine.wanted_ahead(RUN) == []


def test_the_run_waits_for_a_build_that_is_still_under_way(bench: Bench) -> None:
    at_the_first_task(bench)
    main = bench.plan().folder
    assert main is not None
    early = work_ahead(bench, "T-002")
    bench.work(main)
    bench.engine.save(RUN, main)
    bench.go()
    bench.approve("gate-3")
    waiting = bench.plan()
    assert waiting.folder is None
    assert "being built already" in waiting.message
    # Now the run is told to go on.
    assert bench.engine.save_ahead(RUN, "T-002", early)
    assert bench.go().step.name == "gate-3"
    assert builds(bench) == 2


def test_a_build_that_never_started_holds_nothing_up(bench: Bench) -> None:
    at_the_first_task(bench)
    bench.one_step()
    bench.go()
    bench.approve("gate-3")
    assert bench.go().step.name == "gate-3"
    assert bench.state().ahead[0].outcome == "broken"
    assert builds(bench) == 2


def test_a_build_that_never_reports_back_is_given_up(bench: Bench) -> None:
    at_the_first_task(bench)
    main = bench.plan().folder
    assert main is not None
    work_ahead(bench, "T-002")
    bench.work(main)
    bench.engine.save(RUN, main)
    bench.go()
    bench.approve("gate-3")
    assert bench.plan().folder is None
    assert bench.people.go_on() == []
    bench.clock.forward(hours=7)
    # The daily look wakes the run, and the Builder does the task as usual.
    assert bench.people.go_on() == [RUN]
    assert bench.go().step.name == "gate-3"
    assert bench.state().ahead[0].outcome == "broken"


def test_a_build_that_can_not_start_tells_the_run_to_go_on(bench: Bench) -> None:
    at_the_first_task(bench)
    bench.one_step()
    bench.go()
    bench.approve("gate-3")
    # The machine for the early build comes late: the run is at its task already.
    bench.settings({"limits": {"day_usd": 0.001}})
    early = bench.engine.plan_ahead(RUN, "T-002", bench.step.with_name("early"))
    assert early.folder is None
    assert bench.engine.waits_for_task(RUN, "T-002")


def test_a_build_that_no_longer_fits_is_built_again(bench: Bench) -> None:
    at_the_first_task(bench, builder=[SAME_FILE, SAME_FILE])
    main = bench.plan().folder
    assert main is not None
    early = work_ahead(bench, "T-002")
    bench.work(main)
    bench.engine.save(RUN, main)
    bench.engine.save_ahead(RUN, "T-002", early)
    bench.go()
    # The first task's change is in the app now, with the same new file.
    bench.approve("gate-3")
    state = bench.go()
    assert (state.step.name, state.step.task) == ("gate-3", "T-002")
    assert builds(bench) == 3


def test_a_build_of_a_stopped_run_is_thrown_away(bench: Bench) -> None:
    at_the_first_task(bench)
    bench.plan()
    early = work_ahead(bench, "T-002")
    bench.people.stop(RUN, RAVI, "enough")
    assert not bench.engine.save_ahead(RUN, "T-002", early)
    assert bench.state().ahead[0].outcome == "broken"
    assert not (bench.records.folder(RUN) / "ahead").exists()


def test_a_build_that_writes_what_it_must_not_is_not_kept(bench: Bench) -> None:
    stray = {"also_writes": ["app/tests/acceptance/list.test"]}
    at_the_first_task(bench, builder=[stray])
    bench.plan()
    early = work_ahead(bench, "T-002")
    bench.engine.save_ahead(RUN, "T-002", early)
    assert bench.state().ahead[0].outcome == "broken"
    assert not (bench.records.folder(RUN) / "ahead").exists()


def test_side_builds_leave_the_runs_money_for_the_task_in_hand(bench: Bench) -> None:
    at_the_first_task(bench)
    bench.settings({"limits": {"warn_at": 0.01}})
    bench.plan()
    assert bench.engine.wanted_ahead(RUN) == []
