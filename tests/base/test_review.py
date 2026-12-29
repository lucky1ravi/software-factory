"""What a person looks at before a gate, sorted by how much it needs them."""

from __future__ import annotations

from typing import Any

import pytest
from conftest import RAVI, Bench

from factory import review
from factory.config import form_problems, load_factory
from factory.messages import Messages
from factory.notes import sort_notes
from factory.web import views
from factory.web.reading import Run

DECISION: dict[str, Any] = {
    "title": "Who can join?",
    "now": "Anyone can join.",
    "why": "You said 100 people.",
    "choices": [
        {"choice": "Anyone", "means": "As it is now", "change": ""},
        {"choice": "Only people I add", "means": "", "change": "Only added people."},
    ],
    "about": ["REQ-1"],
}
THEME = {"title": "Signing in", "about": "Passwords.", "requirements": ["REQ-1"]}
NOTES = [
    "Target: Speed: 2 seconds (measured: timed (by hand)) Assumed: nobody said this.",
    "Target: Users: 100 people (measured: 100 accounts)",
    "Assumption: Speed: a page opens within 2 seconds.",
    "Assumption: The app is in English.",
    "Assumption: REQ-1, Sign in: a password has 8 characters; the link works once",
    "Assumption: REQ-2, Add a task: the newest comes first",
    "An older note",
]
PHONE = (
    "REQ-23: the limit of 5 codes a day isn't counted for each phone number, so "
    "strangers could get paid codes. Nobody asked me to correct it."
)
PHONE_TOO = (
    "REQ-23: the limit of 5 codes a day is not stated per phone number, so strangers "
    "could get paid codes. Counting them as well would close this."
)
OFFLINE = (
    'REQ-20, REQ-29; task: It says "Removed. Nothing will be sent.", which is not '
    "true yet (L32). Say that it may still be sent."
)


def test_nothing_gets_lost_and_nothing_is_shown_twice() -> None:
    noted = [*NOTES, *review.as_notes({"decide": [DECISION], "themes": [THEME]})]
    found = review.build(noted, [OFFLINE], [PHONE, PHONE_TOO])
    assert found.decisions == (DECISION,)
    speed, users = found.targets
    assert (speed.target, speed.measured) == ("2 seconds", "timed (by hand)")
    assert speed.assumed and not users.assumed
    themes = {one.title: [rule.text for rule in one.rules] for one in found.themes}
    assert themes == {
        "Points to check": ["An older note"],
        "Signing in": [NOTES[4].removeprefix("Assumption: ")],
        "Everything else": [
            "The app is in English.",
            "REQ-2, Add a task: the newest comes first",
        ],
    }
    # Only the points that nobody decided are open at the start.
    assert [one.undecided for one in found.themes] == [True, False, False]
    sign_in = found.themes[1].rules[0]
    assert sign_in.title == "Sign in"
    assert sign_in.parts == ("A password has 8 characters", "The link works once")


def test_a_fault_that_two_agents_report_is_shown_once_with_both_texts() -> None:
    found = review.build([], [OFFLINE], [PHONE, PHONE_TOO]).faults
    offline, phone = found
    assert offline.open and offline.screen == "task"
    # The dot inside the quote ends nothing, and the lesson's number says nothing.
    assert offline.title.endswith("which is not true yet.")
    assert offline.more == "Say that it may still be sent."
    assert phone.texts == (PHONE, PHONE_TOO)
    assert not phone.open and not phone.screen
    assert phone.title.startswith("The limit of 5 codes")


def test_faults_of_other_requirements_stay_apart() -> None:
    other = PHONE.replace("REQ-23", "REQ-24")
    assert len(review.build([], [], [PHONE, other]).faults) == 2


def test_an_open_point_starts_with_its_plain_sentence() -> None:
    issue = {"where": "REQ-1; task", "title": "It is too late", "what": "Say why."}
    text = review.open_point(issue)
    assert text == "REQ-1; task: It is too late. Say why."
    assert review.build([], [text], []).faults[0].title == "It is too late."
    assert (
        review.open_point({"where": "REQ-1", "what": "Say why."}) == "REQ-1: Say why."
    )


def _with(**fields: Any) -> dict[str, Any]:
    return {"decide": [{**DECISION, **fields}]}


KEEP, OTHER = DECISION["choices"]


@pytest.mark.parametrize(
    ("answer", "problem"),
    [
        (_with(), ""),
        ({}, ""),
        (_with(choices=[{**KEEP, "change": "x"}, OTHER]), 'its "change" is empty'),
        (_with(choices=[KEEP, {**OTHER, "change": " "}]), "what the agents have to do"),
        (_with(now="REQ-1 lets them."), 'what "REQ-1" is'),
        (_with(why="See L32."), 'what "L32" is'),
        (_with(why="See 02-prd.md."), 'what "02-prd.md" is'),
        ({"decide": [DECISION] * 9}, "9 decisions are too many"),
    ],
)
def test_a_decision_is_for_a_person(answer: dict[str, Any], problem: str) -> None:
    found = "\n".join(review.problems(answer))
    assert problem in found if problem else found == ""


def test_the_reviewers_decisions_reach_the_gate(bench: Bench) -> None:
    form = load_factory(bench.home).form("hand-over")
    answer = {
        "status": "done",
        "summary": "Fine.",
        "verdict": "pass",
        "decide": [DECISION],
        "themes": [THEME],
    }
    assert form_problems(form, answer) == []
    rule = "- Suggested: the newest comes first"
    moves: dict[str, list[dict[str, Any]]] = {
        "product-analyst": [{"suggested": rule}],
        "spec-critic": [{"answer": answer}] * 3,
    }
    bench.play(moves, type="new_product", app=None)
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-1"
    factory, workflow = bench.engine.factory, bench.engine.workflow
    who = views.person(RAVI, workflow)
    found = views.detail(Run(state, {}, "To-do"), factory, workflow, who).review
    # The second review of the same agent replaces the first.
    assert found.decisions == (DECISION,)
    assert [one.title for one in found.themes] == ["Signing in"]
    message = Messages(factory, workflow).now(state)
    assert "**Who can join?** Now: Anyone can join." in message
    assert "- Only people I add" in message
    assert "Decision: {" not in message and "Theme: {" not in message
    assert sort_notes(state.notes).others == ()
