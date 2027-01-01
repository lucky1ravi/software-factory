"""Answers, commands and reminders."""

from __future__ import annotations

import pytest
from conftest import FORM, RAVI, RUN, Bench

from factory.commands import carry_out, read_command
from factory.errors import NotAllowedError
from factory.messages import Messages

UNSURE = {"answer": {**FORM, "confidence": 0.4, "missing": ["Which screen?"]}}


def say(bench: Bench, by: str, text: str) -> str:
    """Write a command on the issue."""
    command = read_command(text)
    assert command is not None
    return carry_out(bench.people, RUN, by, command)


def test_an_unsure_intake_asks_and_then_uses_the_answer(bench: Bench) -> None:
    bench.play({"intake-router": [UNSURE]})
    bench.start()
    message = bench.one_step()
    assert "only 40% sure" in message
    assert "Which screen?" in message
    say(bench, RAVI, "/answer It is about the home page.")
    assert bench.go().step.name == "gate-1"
    answers = (bench.records.folder(RUN) / "00-answers.md").read_text()
    assert "It is about the home page." in answers


def test_questions_can_be_accepted_with_one_reply(bench: Bench) -> None:
    question = {"question": "Who sees it?", "suggested": "Everyone"}
    asks = {"status": "needs_answer", "summary": "One question."}
    move = {"answer": {**asks, "questions": [question]}}
    bench.play({"product-analyst": [move]})
    bench.start()
    bench.go()
    assert "Who sees it? (suggested: Everyone)" in bench.plan().message
    say(bench, RAVI, "/answer ok")
    answers = (bench.records.folder(RUN) / "00-answers.md").read_text()
    assert "Use your suggested answers." in answers


def test_questions_come_with_numbers_and_with_what_was_written(bench: Bench) -> None:
    questions = [
        {"question": "Who sees it?", "suggested": "Everyone"},
        {"question": "Who can change it?", "suggested": "Managers"},
    ]
    asks = {"status": "needs_answer", "summary": "Two.", "questions": questions}
    bench.play({"product-analyst": [{"answer": asks}]})
    bench.start()
    bench.one_step()
    message = bench.one_step()
    assert "2. Who can change it? (suggested: Managers)" in message
    assert "`/answer 1: only managers. 3: yes, but 10 days.`" in message
    assert "Files: `02-brief.md`" in message
    assert "02-brief.md" in bench.files()


def test_after_an_answer_the_agent_sees_its_own_brief(bench: Bench) -> None:
    question = {"question": "Who sees it?", "suggested": "Everyone"}
    asks = {"status": "needs_answer", "summary": "One.", "questions": [question]}
    bench.play({"product-analyst": [{"answer": asks}]})
    bench.start()
    bench.go()
    say(bench, RAVI, "/answer 1: only staff.")
    bench.one_step()
    seen = bench.last_seen("product-analyst")["files"]
    assert {"00-answers.md", "02-brief.md"} <= set(seen)


def test_rules_that_nobody_gave_are_shown_until_the_gate(bench: Bench) -> None:
    move = {"suggested": "- Suggested: managers see it too"}
    bench.play({"product-analyst": [move]}, changes=["design"])
    bench.start()
    bench.one_step()
    rule = "- REQ-1, Do what was asked: managers see it too"
    said = bench.one_step()
    assert rule not in said and "1 assumption" in said
    bench.go()
    assert rule in bench.plan().message
    say(bench, RAVI, "/approve gate-1\ndecided: Who can join? Anyone.")
    what = [event.what for event in bench.state().log]
    assert "at gate-1, decided: Who can join? Anyone." in what
    assert bench.go().step.name == "gate-2"
    assert rule not in bench.plan().message


def test_a_stranger_can_not_answer(bench: Bench) -> None:
    bench.play({"intake-router": [UNSURE]})
    bench.start()
    bench.one_step()
    with pytest.raises(NotAllowedError):
        say(bench, "somebody", "/answer yes")


def test_client_work_without_permission_waits(bench: Bench) -> None:
    bench.play({}, app="Orchid")
    bench.start()
    assert "written permission" in bench.one_step()
    say(bench, RAVI, "/answer ok")
    assert "written permission" in bench.one_step()


@pytest.mark.parametrize(
    ("text", "status"),
    [("/stop", "stopped"), ("/approve GATE-1", None), ("/limit many", None)],
)
def test_commands_do_what_they_say_or_explain(
    bench: Bench, text: str, status: str | None
) -> None:
    bench.start()
    bench.go()
    if status is None:
        with pytest.raises(NotAllowedError, match="Commands:"):
            say(bench, RAVI, text)
    else:
        say(bench, RAVI, text)
        assert bench.state().status == status


def test_a_gate_shows_first_what_nobody_has_approved_yet(bench: Bench) -> None:
    bench.play({}, changes=["design"])
    bench.start()
    bench.go()
    first = bench.plan().message
    assert "To read:\n- `01-intake.yaml`" in first
    assert "Approved before" not in first
    bench.approve("gate-1")
    bench.go()
    second = bench.plan().message
    first, *_ = [line for line in second.split("\n") if line.startswith("- ")]
    assert first == "- `documents/architecture.md`"
    assert "- `05-architecture.md`" in second
    assert "Approved before, and still the same: `01-intake.yaml`, `02-" in second


@pytest.mark.parametrize("text", ["Looks good to me", "I would /approve gate-1", ""])
def test_other_comments_are_just_talk(text: str) -> None:
    assert read_command(text) is None


def test_reminders_follow_the_4_and_24_hour_rule(bench: Bench) -> None:
    bench.settings({"backup": ["second"]})
    bench.start()
    bench.go()
    bench.clock.forward(hours=3.9)
    assert bench.people.reminders() == []
    bench.clock.forward(hours=0.2)
    assert bench.people.reminders()[0].text.startswith(f"@{RAVI} This has waited")
    bench.clock.forward(hours=10)
    assert bench.people.reminders() == []
    bench.clock.forward(hours=10)
    assert bench.people.reminders()[0].text.startswith("@second This has waited 24")
    assert bench.people.reminders() == []


def test_the_backup_can_approve(bench: Bench) -> None:
    bench.settings({"backup": ["second"]})
    bench.start()
    bench.go()
    say(bench, "Second", "/approve gate-1")
    assert bench.state().approvals[0].by == "Second"


def test_no_reminder_for_an_agent_that_is_not_built(bench: Bench) -> None:
    (bench.home / "agents" / "product-analyst.md").unlink()
    bench.start()
    bench.go()
    bench.clock.forward(days=2)
    assert bench.people.reminders() == []


def test_the_files_at_a_gate_are_links(bench: Bench) -> None:
    bench.start()
    bench.go()
    messages = Messages(bench.engine.factory, bench.engine.workflow, "https://x/runs")
    said = messages.now(bench.state())
    assert f"[01-intake.yaml](https://x/runs/{RUN}/01-intake.yaml)" in said


def test_a_silent_agent_is_reported_once(bench: Bench) -> None:
    bench.start()
    bench.plan()
    # An agent may work as long as a job on GitHub can last.
    bench.clock.forward(hours=6)
    assert bench.people.reminders() == []
    bench.clock.forward(minutes=5)
    assert "No word from agent 1" in bench.people.reminders()[0].text
    assert bench.people.reminders() == []


def test_a_limit_below_the_spend_is_refused(bench: Bench) -> None:
    bench.start()
    bench.go()
    with pytest.raises(NotAllowedError, match="already used"):
        say(bench, RAVI, "/limit 0.1")
