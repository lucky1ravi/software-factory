"""What a person looks at before a gate, sorted by how much it needs them."""

from __future__ import annotations

from typing import Any

import pytest
from conftest import RAVI, Bench

from factory import review
from factory.config import form_problems, load_factory
from factory.messages import Messages
from factory.notes import LEFT_ALONE, says_nothing, sort_notes
from factory.state import Approval, Attempt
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
    "could get paid SMS codes. Counting them as well would close this."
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


@pytest.mark.parametrize(
    ("one", "two"),
    [
        (PHONE, PHONE.replace("REQ-23", "REQ-24")),
        # The same words about two screens are two faults.
        (
            "REQ-1; signup: The button is too small.",
            "REQ-1; list: The button is too small.",
        ),
        (
            "REQ-1; signup: The button is hidden.",
            "REQ-1; signup: The button is too small on a phone.",
        ),
        # Small words such as "is" and "the" don't make them alike.
        (
            "The date is not on the page when it is the last.",
            "The name is not on the page when it is the first.",
        ),
        # One other word can make it another fault.
        (
            "The export leaves out the phone number.",
            "The import leaves out the phone number.",
        ),
        (
            "The export of tenants for an administrator leaves out the phone number "
            "and the email address. Nobody can call them.",
            "The import of tenants for an administrator leaves out the phone number "
            "and the email address. Only a few people noticed it.",
        ),
        (
            "Release plan, step 8: the two test bookings on staging are never deleted.",
            "Release plan, step 9: the two test accounts on staging are never closed.",
        ),
        (
            "The export leaves out the phone number and the email address of tenants.",
            "The export for owners leaves out the phone number and the email address "
            "of tenants.",
        ),
        # A "not" makes it the opposite, in every form.
        (
            "The phone number is shown to other tenants on the booking page.",
            "The phone number isn't shown to other tenants on the booking page.",
        ),
        (
            "The phone number isn't shown to other tenants on the booking page.",
            "On the booking page the phone number is shown to all other tenants.",
        ),
        (
            "The first page of the export for tenants opens within 0.5 seconds only.",
            "For tenants, the first page of an export only opens within 5 seconds.",
        ),
        (
            "The plan is unsafe. In step 8 two test bookings on staging stay.",
            "The plan is unsafe. In step 9 two test accounts on staging stay as well.",
        ),
        # Too short to say that it is the same.
        ("T-001: A test is missing.", "T-002: A test is missing."),
        ("REQ-1.a: It is slow.", "REQ-1.b: It is slow."),
        (
            "A test is missing. Nobody tries the password reset with two leases.",
            "A test is missing. Nobody tries the password change with two leases.",
        ),
        # A program writes the same words before each remark of the Builder.
        (
            "T-001: The Builder noticed this and left it as it is: It is slow.",
            "T-002: The Builder noticed this and left it as it is: The menu flickers.",
        ),
    ],
)
def test_different_faults_stay_apart(one: str, two: str) -> None:
    assert len(review.build([], [], [one, two]).faults) == 2


@pytest.mark.parametrize(
    ("one", "two"),
    [
        ("REQ-1: It is slow.", "REQ-1: It is slow."),
        (f"T-001: {LEFT_ALONE}- Nobody tried it.", "T-001: Nobody tried it."),
    ],
)
def test_the_same_few_words_about_one_place_are_one_fault(one: str, two: str) -> None:
    (found,) = review.build([], [one], [two]).faults
    assert found.open and found.texts == tuple(dict.fromkeys((one, two)))
    # Nothing is left to say about the other one.
    assert found.also == ()


def test_the_same_first_sentence_is_the_same_fault() -> None:
    said = "No test clicked through the changed screens in a real browser."
    both = [f"T-001: {said} Try them yourself.", f"T-001: {said} It took too long."]
    (one,) = review.build([], [], both).faults
    assert one.texts == tuple(both)


@pytest.mark.parametrize(
    ("report", "nothing"),
    [
        ("Nothing.", True),
        ("REQ-1: None.", True),
        ("T-001: REQ-1; list: Nothing else.", True),
        (f"T-001: {LEFT_ALONE}Nothing else.", True),
        (f"{LEFT_ALONE}- None", True),
        (f"T-001: {LEFT_ALONE}Nothing warns before a deletion.", False),
    ],
)
def test_a_report_of_nothing_is_no_fault(report: str, nothing: bool) -> None:
    assert says_nothing(report) == nothing


def test_a_remark_of_the_builder_can_name_a_place_too() -> None:
    remark = f"T-001: {LEFT_ALONE}- REQ-1.a, REQ-2; list, task: It is slow."
    (one,) = review.build([], [], [remark]).faults
    assert (one.title, one.screen, one.texts) == ("It is slow.", "list", (remark,))


def test_what_other_reports_say_is_there_to_read() -> None:
    said = "The export leaves out the phone number and the email address of tenants."
    more = "Nobody can call them."
    remark = f"T-002: {LEFT_ALONE}- {said} {more}"
    other = (
        "In the `export` of tenants, phone number and email address are missing (L7). "
        "Nobody can call them. It prints the bank account."
    )
    (one,) = review.build([], [], [said, remark, other]).faults
    assert (one.title, one.more) == (said, "")
    # Only what isn't there yet, so a difference stands at the front.
    assert one.also == (
        more,
        "In the export of tenants, phone number and email address are missing. "
        "It prints the bank account.",
    )


def test_what_a_person_knew_at_the_last_approval_is_not_new() -> None:
    found = review.build([], [OFFLINE], [PHONE, "It is slow."], {PHONE, OFFLINE}).faults
    # The reviewer asks for it now, so it counts as new although it was known.
    assert [(one.title[:9], one.new) for one in found] == [
        ('It says "', True),
        ("The limit", False),
        ("It is slo", True),
    ]


def test_a_new_report_is_never_hidden_behind_an_old_one() -> None:
    said = "No test clicked through the changed screens in a real browser."
    old, new = f"T-001: {said}", f"T-002: {said}"
    (one,) = review.build([], [], [old, new], {old}).faults
    assert one.new and one.texts == (new, old)
    (one,) = review.build([], [], [old, new], {old, new}).faults
    assert not one.new
    # The words and the screen of the reviewer stay, if the reviewer asks for it.
    asked = f"REQ-1; list: {said}"
    (one,) = review.build([], [asked], [new], {asked}).faults
    assert one.open and one.new and one.screen == "list"
    assert one.texts == (asked, new)


def test_a_fault_that_comes_back_is_new_again(bench: Bench) -> None:
    bench.play({}, type="new_product", app=None)
    bench.start()
    state = bench.go()
    fault = "The list is empty."

    def tried(at: str, left: list[str]) -> Attempt:
        return Attempt(
            "verifier", 9, "", at, 1, 1, "T-001", at, outcome="passed", left=left
        )

    empty = f"T-001: {LEFT_ALONE}Nothing else."
    state.attempts = [tried("2026-12-01", [fault]), tried("2026-12-02", [empty])]
    state.approvals = [Approval("gate-3", RAVI, "2026-12-03", "T-001", {})]
    assert state.left_over == [] and state.seen_faults == set()
    state.attempts.append(tried("2026-12-04", [fault]))
    assert state.left_over == [fault] and state.seen_faults == set()
    state.approvals.append(Approval("gate-3", RAVI, "2026-12-05", "T-001", {}))
    assert state.seen_faults == {fault}


def test_what_nobody_has_decided_is_a_question_and_no_fault() -> None:
    open_one = (
        "Not decided yet (D2): What is the lowest share? Until then the design follows "
        "the suggestion: 10%"
    )
    found = review.build([], [], [open_one, PHONE])
    assert [one.texts for one in found.faults] == [(PHONE,)]
    (theme,) = found.themes
    assert (theme.title, theme.undecided) == ("Not decided yet", True)
    (rule,) = theme.rules
    assert (rule.title, rule.text) == ("D2", open_one)
    assert rule.parts[0].startswith("What is the lowest share? Until then")


def test_what_the_documents_add_stands_together_for_each_document() -> None:
    added = [
        "Added to the design (Architecture): An alarm (B1). Nobody looks all day",
        "Added to the design (Database design): An index; a second one. It's faster",
        "Added to the design (Architecture): A limit. One computer could ask for all",
    ]
    # A run from before this change keeps its notes as they are.
    before = "Added to the design: A nightly copy. A mistake must not take all data"
    found = review.build([*added, before, "Look at the cost"], [], [])
    checks, documents = found.themes
    assert [rule.text for rule in checks.rules] == [before, "Look at the cost"]
    assert documents.title == "Added to the design"
    assert [(rule.title, rule.text) for rule in documents.rules] == [
        ("Architecture", added[0]),
        ("Architecture", added[2]),
        ("Database design", added[1]),
    ]
    assert documents.rules[0].parts == ("An alarm (B1). Nobody looks all day",)
    assert documents.rules[2].parts == ("An index; a second one. It's faster",)


def test_a_hidden_test_that_runs_again_later_needs_nobody() -> None:
    moved = "A hidden test for REQ-3.a still fails. It runs again with task T-002."
    found = review.build([moved], [moved, OFFLINE], [])
    assert [(one.title[:13], one.open) for one in found.faults] == [
        ('It says "Remo', True),
        ("A hidden test", False),
    ]
    assert found.themes == ()


def test_an_assumption_stays_with_its_target_or_among_the_rules() -> None:
    notes = [
        "Target: Users: 100 people (measured: x)",
        "Target: Speed: 2 seconds (measured: timed) Assumed: nobody said this.",
        "Target: Downtime: 1 day (measured: x) Assumed: nobody said this.",
        "Assumption: Users: everybody has a smartphone.",
        "Assumption: Speed: 2 seconds.",
        "Assumption: Downtime: nobody works with it at night.",
    ]
    found = review.build(notes, [], [])
    # It isn't what the target says, or it is about a target that a person gave.
    assert [one.note for one in found.targets] == [
        "",
        "",
        "Nobody works with it at night.",
    ]
    (rest,) = found.themes
    assert [rule.text for rule in rest.rules] == ["Users: everybody has a smartphone."]


def test_every_assumption_about_a_topic_stays() -> None:
    assumed = "Assumed: nobody said this."
    notes = [
        f"Target: Users: 5 people of the staff (measured: x) {assumed}",
        f"Target: Users: 50 visitors a day (measured: x) {assumed}",
        "Assumption: Users: all visitors have a smartphone.",
        "Assumption: Users: the staff share no account",
        "Assumption: Users: The staff share no account.",
        "Assumption: Users: the staff speak English.",
        # Nearly the same words, with another number.
        "Assumption: Users: 60 visitors a day.",
        f"Target: Speed: A page opens within 2s (measured: x) {assumed}",
        "Assumption: Speed: a page opens within 15s.",
        "Assumption: Speed: within 5s.",
        # The second target says the same, so nobody has to read it again.
        f"Target: Growth: 5 people more in a year (measured: x) {assumed}",
        f"Target: Growth: 5 people more (measured: x) {assumed}",
        "Assumption: Growth: 5 people more.",
        "Assumption: Growth: .5 people more.",
        # One word more, and it is about the address of a person.
        f"Target: Personal data: Email and password (measured: address) {assumed}",
        "Assumption: Personal data: email, password and address.",
        # The opposite, with nearly the same words.
        f"Target: Privacy: Tenants don't see phone numbers (measured: x) {assumed}",
        "Assumption: Privacy: tenants see phone numbers.",
        f"Target: Laws: Tenants see names, not phone numbers (measured: x) {assumed}",
        "Assumption: Laws: tenants see phone numbers, not names.",
        "Assumption: Laws: tenants see names, not phone numbers.",
        "Assumption: Laws: tenants see only names, not phone numbers.",
        # Two that are alike, and a target that they don't repeat.
        f"Target: Price: 5 euros (measured: x) {assumed}",
        "Assumption: Price: visitors pay by card in the app.",
        "Assumption: Price: visitors pay by card at the desk.",
    ]
    found = review.build(notes, [], [])
    assert [one.note for one in found.targets] == [
        "The staff share no account. The staff speak English.",
        "All visitors have a smartphone. 60 visitors a day.",
        "A page opens within 15s. Within 5s.",
        ".5 people more.",
        "",
        "Email, password and address.",
        "Tenants see phone numbers.",
        "Tenants see phone numbers, not names. "
        "Tenants see only names, not phone numbers.",
        "Visitors pay by card in the app. Visitors pay by card at the desk.",
    ]
    assert found.themes == ()


def test_a_report_without_words_still_has_a_title() -> None:
    assert review.build([], ["REQ-1; list: "], []).faults[0].title == "REQ-1; list: "


def test_a_title_is_for_a_person() -> None:
    key = "T-001: `infra/keys.tf` still has the old key. Change it."
    (one,) = review.build([], [], [key]).faults
    # The name of a file stays as it is. The agents still get their own words.
    assert one.title == "infra/keys.tf still has the old key."
    assert one.texts == (key,)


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
        (_with(why="See S-13."), 'what "S-13" is'),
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
