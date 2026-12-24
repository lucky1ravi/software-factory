"""Agent 13: the checks on its tickets, and the made-up mornings."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import RAVI, REPO, RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import form_problems, load_factory
from factory.errors import NotAllowedError

FACTORY = load_factory(REPO)
AGENT_13 = "operate-maintain"
SIGNALS = {
    "releases": [
        {"version": "v1", "time": "2027-01-10 21:00"},
        {"version": "v2", "time": "2027-01-14 06:30"},
    ],
    "open_tickets": [],
    "signals": [
        {"id": "E1", "source": "error", "time": "2027-01-14 06:31", "text": "500"},
        {"id": "M1", "source": "message", "time": "2027-01-14 07:00", "text": "Help"},
        {"id": "A1", "source": "alert", "time": "2027-01-14 02:00", "text": "Test"},
        {
            "id": "D1",
            "source": "dependency",
            "package": "web",
            "time": "2027-01-13 23:00",
            "text": "Update",
        },
    ],
}
TICKET = {
    "title": "Nobody can log in",
    "severity": "S1",
    "signals": ["E1", "M1"],
    "what_people_notice": "The login shows an error.",
    "began": "2027-01-14 06:31",
    "release": "v2",
    "steps": ["Open the login page, and log in."],
    "likely_cause": "The key is missing.",
}
ANSWER = {
    "summary": "The login is broken.",
    "tickets": [TICKET],
    "no_ticket": [{"signals": ["A1"], "why": "A test"}],
    "updates": [{"package": "web", "to": "2", "risk": "low", "why": "Small"}],
}


def found(tmp_path: Path, answer: dict[str, Any]) -> list[str]:
    """What the checks say about this form."""
    (tmp_path / "13-signals.yaml").write_text(yaml.safe_dump(SIGNALS))
    assert not list(form_problems(FACTORY.form("13-tickets"), answer))
    checks = load_checks(FACTORY, AGENT_13)
    assert checks is not None
    return [f.text for f in checks.check(CheckInput(answer, tmp_path, (), False))]


def with_ticket(**fields: Any) -> dict[str, Any]:
    """The good form with other fields in its ticket."""
    return {**copy.deepcopy(ANSWER), "tickets": [{**TICKET, **fields}]}


def test_a_complete_form_passes(tmp_path: Path) -> None:
    assert found(tmp_path, ANSWER) == []
    assert found(tmp_path, with_ticket(release=None)) == []


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"no_ticket": []}, "The signal A1 has no place"),
        ({"no_ticket": [{"signals": ["A1", "E1"], "why": "x"}]}, "E1 is in more than"),
        ({"no_ticket": [{"signals": ["A1", "D1"], "why": "x"}]}, "no signal D1, or it"),
        ({"updates": []}, "web must be under updates"),
    ],
)
def test_every_signal_has_one_place(
    tmp_path: Path, change: dict[str, Any], problem: str
) -> None:
    assert problem in "\n".join(found(tmp_path, {**ANSWER, **change}))


@pytest.mark.parametrize(
    ("fields", "problem"),
    [
        ({"began": "2027-01-14 07:00"}, "began at 2027-01-14 06:31"),
        ({"release": "v3"}, "there is no release v3"),
        ({"steps": ["Call Priya at +91 98200 41234"]}, "has a phone number in it"),
        ({"what_people_notice": "a.b@c.example can't"}, "has an email address in it"),
        (
            {"likely_cause": "203.0.113.77 asks too often"},
            "an address from the internet",
        ),
        ({"title": "Bearer abcdefghijklmnop leaks"}, "has a token in it"),
    ],
)
def test_facts_are_not_guessed_and_people_stay_private(
    tmp_path: Path, fields: dict[str, Any], problem: str
) -> None:
    (text,) = found(tmp_path, with_ticket(**fields))
    assert problem in text


def test_a_time_is_no_phone_number(tmp_path: Path) -> None:
    text = "Since 2027-01-14 06:31, version 1.10.1200 fails 1,804 times with code 500."
    assert found(tmp_path, with_ticket(what_people_notice=text)) == []


def test_a_release_after_the_start_is_not_the_cause(tmp_path: Path) -> None:
    earlier = with_ticket(signals=["A1", "E1", "M1"], began="2027-01-14 02:00")
    problems = found(tmp_path, {**earlier, "no_ticket": []})
    assert problems == ['"Nobody can log in" began before the release v2.']


def test_many_tickets_raise_a_warning(tmp_path: Path) -> None:
    checks = load_checks(FACTORY, AGENT_13)
    assert checks is not None
    (tmp_path / "13-signals.yaml").write_text(yaml.safe_dump(SIGNALS))
    given = CheckInput({**ANSWER, "tickets": [TICKET] * 6}, tmp_path, (), False)
    notes = [f.text for f in checks.check(given) if f.kind == "note"]
    assert notes == ["6 tickets in one day. Are the alerts too loud?"]


def test_the_score_compares_groups_and_severities() -> None:
    checks = load_checks(FACTORY, AGENT_13)
    assert checks is not None
    right = {"tickets": [{"signals": ["M1", "E1"], "severity": "S1"}]}
    good = {"severity": True, "grouped": True, "quiet": True}
    assert checks.score(right, ANSWER) == good
    assert checks.score(right, with_ticket(severity="S2")) == {
        **good,
        "severity": False,
    }
    split = with_ticket(signals=["E1"])
    assert checks.score(right, split) == {**good, "grouped": False}
    assert not any(checks.score({"tickets": []}, ANSWER).values())


def test_the_mornings_are_complete() -> None:
    sets = [load_cases(FACTORY, AGENT_13, name) for name in ("cases", "held-back")]
    cases = [case for loaded in sets for case in loaded.cases]
    assert len(sets[0].cases) == 22
    assert len(cases) == 28
    assert sum(not case.right["tickets"] for case in cases) == 12
    for case in cases:
        signals = yaml.safe_load(case.files["13-signals.yaml"])["signals"]
        known = {signal["id"] for signal in signals}
        named = {name for one in case.right["tickets"] for name in one["signals"]}
        assert named <= known
        assert {"severity.md", "code-map.md"} <= case.files.keys()


# A whole run, from the signals to the tickets


@pytest.fixture
def morning(bench: Bench) -> Bench:
    """A run of agent 13 that has just been opened."""
    files = {"13-signals.yaml": yaml.safe_dump(SIGNALS), "severity.md": "# Table"}
    bench.play({AGENT_13: [{"answer": ANSWER}]})
    bench.engine.start_duty(RUN, "operate", files, RAVI, "PropertyOS")
    return bench


def test_a_morning_ends_with_tickets(morning: Bench) -> None:
    assert morning.engine.tickets(RUN) == []
    said = morning.one_step()
    assert "The login is broken." in said
    assert morning.state().status == "done"
    (ticket,) = morning.engine.tickets(RUN)
    assert ticket.title == "PropertyOS, S1: Nobody can log in"
    assert "@lucky1ravi" in ticket.text
    assert "It may come from the release v2." in ticket.text
    assert "1. Open the login page" in ticket.text
    assert "the signals E1, M1" in ticket.text


def test_a_serious_fault_becomes_a_lesson_for_the_test_writer(morning: Bench) -> None:
    said = morning.one_step()
    assert "Lessons to decide about: L1" in said
    (lesson,) = morning.people.lessons.all()
    assert (lesson.agent, lesson.status, lesson.app) == (
        "test-designer",
        "waiting",
        "PropertyOS",
    )
    assert "Nobody can log in" in lesson.text


def test_a_small_fault_teaches_nothing(morning: Bench) -> None:
    morning.play({AGENT_13: [{"answer": with_ticket(severity="S3")}]})
    morning.one_step()
    assert morning.people.lessons.all() == []


def test_a_small_ticket_calls_nobody(morning: Bench) -> None:
    answer = with_ticket(severity="S4", release=None)
    morning.play({AGENT_13: [{"answer": answer}]})
    morning.go()
    assert "@" not in morning.engine.tickets(RUN)[0].text


def test_the_stop_button_works_for_daily_work_too(morning: Bench) -> None:
    morning.people.stop_all(RAVI, "")
    with pytest.raises(NotAllowedError, match="Everything is stopped"):
        morning.one_step()


def test_only_known_apps_are_looked_after(bench: Bench) -> None:
    with pytest.raises(NotAllowedError, match="don't know the app"):
        bench.engine.start_duty(RUN, "operate", {}, RAVI, "Nothing")
    assert not bench.records.exists(RUN)
