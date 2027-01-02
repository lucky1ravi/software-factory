"""The first gate shows how a product meets the list of what every product has."""

from __future__ import annotations

import json
import re
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from factory import review
from factory.standard import (
    BUILT,
    DECIDED,
    IN_A_RUN,
    OPEN,
    OUT,
    UNFIT,
    WAITS,
    Standard,
    in_words,
    read_standard,
    share_in,
    short_name,
    standing,
    where,
)
from factory.web import views
from factory.web.demo import FakeRemote, demo_service
from factory.web.known import settings
from factory.web.reading import ROOT
from factory.web.service import FACTORY_LOGIN, Service

HOME = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 12, 23, 12, 0, tzinfo=UTC)
TODO = "0018-a-to-do-list-for-the-team"
SCOPE = "0012-let-customers-move-their-token-to-later"
PAPER = "0019-print-the-token-on-paper"
WORDS = """| Word | The product | Always with |
| --- | --- | --- |
| every | whatever it is | |
| accounts | people sign in | |
| sells | takes money | |
| messages | sends email, SMS or the like | |
"""
HEAD = "| No. | Kind | Counts for | What is expected | How it is proved |\n| --- |\n"
# A small list: each area with the number, the kind, the words and the text of its
# points.
AREAS = {
    "Who it is for": [
        (
            "S-1",
            "asked",
            "every",
            "Who uses it: one person, or the person's own company? Does it take "
            "money?",
        ),
    ],
    "Accounts": [
        ("S-12", "asked", "accounts", "Who may join: by invitation, or everybody?"),
        (
            "S-13",
            "always",
            "accounts",
            "A forgotten password is replaced through a link. For an unknown "
            "address the answer is the same",
        ),
        (
            "S-27",
            "offered",
            "accounts",
            'A notice for everybody, such as "Closed on Monday"',
        ),
        (
            "S-23",
            "always",
            "accounts",
            "When somebody leaves, their open work goes to somebody else",
        ),
        ("S-48", "asked", "accounts", "After a failure, how much may be lost?"),
    ],
    "Messages": [
        ("S-34", "always", "messages", "Advertising only after a yes"),
        ("S-35", "asked", "messages", "Which ways besides email: SMS, or WhatsApp?"),
    ],
    "Money": [
        ("S-37", "always", "sells", "The whole price is shown before anybody pays"),
    ],
}
LIST = f"# The list\n\n{WORDS}\n" + "\n".join(
    f"## {number}. {area}\n\n{HEAD}"
    + "".join(f"| {' | '.join(point)} | Tests |\n" for point in points)
    for number, (area, points) in enumerate(AREAS.items(), 1)
)
PRD = """# A to-do list

## Kind of product

| Word | Is it? | From |
| --- | --- | --- |
| accounts | Yes | 00-request.md, "each of us signs in" |
| sells | No | Assumed |
| messages | Yes, by email | 00-answers.md, "by email" |

## Requirements

### REQ-1: Join by invitation

Only people whom the owner invited can join.

- Standard: S-12

### REQ-2: A forgotten password

A link by email, which works once.

- Standard: S-13

## Standard

| Point | Settled | From |
| --- | --- | --- |
| S-1 | The 12 people of your own team | 00-request.md, "my team" |
| S-27 | Later | 00-answers.md, "None for now" |
| S-23 | Taken out | 00-answers.md, "No, nobody gets them" |
| S-34 | Doesn't apply: no advertising is sent | 00-answers.md, "only these" |
| S-35 | Email only | Assumed |
"""
CHECKED = """# Review of the requirements

## Issues

None

## Standard

| Row | True | Why |
| --- | --- | --- |
| accounts | yes | The request says so |
| messages | no | REQ-1 sends an invitation, and S-35 says that only email is used |
| S-27 | no | The person ticked it |
| S-35 | yes | Nobody said it |
"""
NOTICE = (
    "S-27, Requirements: The notice that you chose is left out. The requirements put "
    "it off to later, like S-13."
)
FIELD = "REQ-2; signup: The field shows the password. S-13 needs it hidden."
PASSWORD = "\u201cA forgotten password is replaced through a link\u201d"
WAYS = "\u201cWhich ways besides email?\u201d"


@pytest.fixture
def standard(tmp_path: Path) -> Standard:
    path = tmp_path / IN_A_RUN
    path.write_text(LIST, encoding="utf-8")
    return read_standard(path)


def listed(prd: str = PRD, checked: str = "") -> review.Listed:
    found = review.read_listed(LIST, prd, checked)
    assert found is not None
    return found


def test_each_point_that_counts_says_how_it_stands(standard: Standard) -> None:
    found = standing(standard, PRD)

    assert found is not None
    # Nothing is sold, so the point about prices isn't there.
    assert [(one.number, one.state, one.words) for one in found.points] == [
        ("S-1", DECIDED, "The 12 people of your own team"),
        ("S-12", BUILT, "Join by invitation"),
        ("S-13", BUILT, "A forgotten password"),
        ("S-27", WAITS, ""),
        ("S-23", OUT, ""),
        ("S-48", OPEN, ""),
        ("S-34", UNFIT, "no advertising is sent"),
        ("S-35", DECIDED, "Email only"),
    ]
    assert [one.number for one in found.points if one.assumed] == ["S-35"]
    who, *_, ways = found.points
    assert (who.name, who.area) == ("Who uses it?", "Who it is for")
    # The list talks about the person. Here it talks to them.
    assert who.expected.startswith("Who uses it: one person, or your own company?")
    assert (ways.name, ways.area) == ("Which ways besides email?", "Messages")
    assert [(one.number, one.name, one.words) for one in found.product] == [
        ("accounts", "people sign in", "Yes"),
        ("sells", "takes money", "No"),
        ("messages", "sends email, SMS or the like", "Yes, by email"),
    ]
    assert [one.number for one in found.product if one.assumed] == ["sells"]
    assert not any(one.doubt for one in (*found.points, *found.product))


@pytest.mark.parametrize(
    "prd",
    [
        "",
        "# A change\n\n## Requirements\n\n### REQ-1: Sign in\n\n- Standard: S-13\n",
        # A table that says nothing about this list.
        "## Kind of product\n\n| Word | Is it? | From |\n| --- |\n| shop | Yes | x |\n",
    ],
)
def test_requirements_that_do_not_say_what_the_product_is_have_no_standing(
    standard: Standard, prd: str
) -> None:
    assert standing(standard, prd) is None


# The plan of a whole product, which gives each point that counts to one module.
PLAN = """# Team Board

## Standard

### Accounts

| Point | Where | Note |
| --- | --- | --- |
| S-12: who may join | M1 | |
| S-13: a way back after a forgotten password | M1 | |
| S-27: a notice for everybody | Later | |
| S-23, S-48: what happens to open work, and after a failure | M2 | |

### Messages

| Point | Where | Note |
| --- | --- | --- |
| S-34, S-35: advertising, and the ways besides email | M3 | |
"""
# What the run of its first module settles: its share, and nothing else.
PART = """# Team Board M1: sign in

## Kind of product

| Word | Is it? | From |
| --- | --- | --- |
| accounts | Yes | product-plan.md |
| sells | No | product-plan.md |
| messages | Yes | product-plan.md |

## Requirements

### REQ-1: Join by invitation

Only people whom the owner invited can join.

- Standard: S-12

### REQ-2: A forgotten password

A link by email, which works once.

- Standard: S-13
"""


def test_a_module_of_a_planned_product_shows_its_share_only(standard: Standard) -> None:
    share = share_in(
        PLAN, "# Team Board M1: sign in\n\nPeople sign in.", ["Team Board"]
    )
    assert share == frozenset({"S-12", "S-13"})

    found = standing(standard, PART, share=share)

    assert found is not None
    # The plan gave the other six to other modules, so nobody is asked about them.
    assert [(one.number, one.state) for one in found.points] == [
        ("S-12", BUILT),
        ("S-13", BUILT),
    ]
    # What the plan said about the product is no guess of this run.
    assert not any(one.assumed for one in found.product)
    whole = standing(standard, PART)
    assert whole is not None
    assert [one.number for one in whole.points if one.state == OPEN] == [
        "S-1",
        "S-27",
        "S-23",
        "S-48",
        "S-34",
        "S-35",
    ]


def test_a_module_may_name_a_point_outside_its_share(standard: Standard) -> None:
    more = (
        PART
        + "\n## Standard\n\n| Point | Settled | From |\n| --- |\n| S-27 | Later | x |\n"
    )

    found = standing(standard, more, share={"S-12", "S-13"})

    assert found is not None
    assert [one.number for one in found.points] == ["S-12", "S-13", "S-27"]


@pytest.mark.parametrize(
    ("plan", "title"),
    [
        # A plan from before the list gives nothing to anybody.
        (
            "# Team Board\n\n## Modules\n\n| M1 | Sign in |\n",
            "# Team Board M1: sign in",
        ),
        # A request that is none of the plan's modules.
        (PLAN, "# Team Board: a new colour"),
        ("", "# Team Board M1: sign in"),
    ],
)
def test_any_other_run_has_no_share(plan: str, title: str) -> None:
    assert share_in(plan, title, ["Team Board"]) is None


def test_the_gate_says_that_a_module_brings_a_share() -> None:
    share = share_in(PLAN, "# Team Board M1: sign in", ["Team Board"])

    part = review.read_listed(LIST, PART, "", share)
    whole = review.read_listed(LIST, PRD)

    assert part is not None and whole is not None
    assert part.part and not whole.part
    basics = review.build([], [], [], listed=part).basics
    assert basics is not None and basics.part
    assert [one.name for one in basics.points] == [
        "Who may join?",
        "A forgotten password is replaced through a link",
    ]
    assert not basics.asks


def test_what_the_reviewer_calls_untrue_is_doubted(standard: Standard) -> None:
    found = standing(standard, PRD, CHECKED)

    assert found is not None
    doubts = {one.number: one.doubt for one in (*found.product, *found.points)}
    assert {number: doubt for number, doubt in doubts.items() if doubt} == {
        "messages": "REQ-1 sends an invitation, and S-35 says that only email is used",
        "S-27": "The person ticked it",
    }


@pytest.mark.parametrize(
    ("expected", "name"),
    [
        (
            "Who uses it: one person, the person's own company, or everybody? Does "
            "it take money? This is asked first",
            "Who uses it?",
        ),
        (
            'A notice for everybody, such as "Closed on Monday"',
            "A notice for everybody",
        ),
        (
            "Nobody gets in by guessing: after a few wrong tries, signing in waits. "
            "That counts for the password too",
            "Nobody gets in by guessing",
        ),
        # Examples in the middle of a sentence belong to it.
        (
            "Everything that changes in daily work, such as people, texts and "
            "prices, is changed in the product. Nobody needs a developer",
            "Everything that changes in daily work, such as people, texts and "
            "prices, is changed in the product",
        ),
        (
            "Which other systems must it work with, such as a calendar or programs "
            "of the person's own company? For each one: what does it get?",
            "Which other systems must it work with?",
        ),
        ("Receipt or invoice?", "Receipt or invoice?"),
        ("Which languages, and who checks?", "Which languages, and who checks?"),
        ("An account can be closed", "An account can be closed"),
    ],
)
def test_a_point_has_a_name_in_its_own_first_words(expected: str, name: str) -> None:
    assert short_name(expected) == name


@pytest.mark.parametrize(
    ("text", "places", "rest"),
    [
        (NOTICE, ["S-27", "Requirements"], NOTICE.partition(": ")[2]),
        (
            "messages, Standard, REQ-10: It sends email.",
            ["messages", "Standard", "REQ-10"],
            "It sends email.",
        ),
        (
            "Out of scope, REQ-3.a: Nobody asked for it.",
            ["Out of scope", "REQ-3.a"],
            "Nobody asked for it.",
        ),
        # A fault on a screen, a sentence with a colon, and a word that starts one.
        (FIELD, [], FIELD),
        ("It has two ways: email and SMS.", [], "It has two ways: email and SMS."),
        ("Messages: none go out at night.", [], "Messages: none go out at night."),
        ("S-27", [], "S-27"),
    ],
)
def test_an_issue_starts_with_where_it_is(
    standard: Standard, text: str, places: list[str], rest: str
) -> None:
    assert where(text, standard) == (places, rest)


def test_a_person_reads_the_words_of_a_point_and_not_its_number(
    standard: Standard,
) -> None:
    assert in_words(NOTICE, standard) == (
        "The notice that you chose is left out. The requirements put it off to "
        f"later, like {PASSWORD}."
    )
    # Its requirements stay in front, as in every other report of a fault.
    assert in_words("messages, Standard, REQ-10: It sends email.", standard) == (
        "REQ-10: It sends email."
    )
    assert in_words(FIELD, standard) == (
        f"REQ-2; signup: The field shows the password. {PASSWORD} needs it hidden."
    )
    # Each line of a list has its own place. A number that the list doesn't have stays.
    lines = "- S-27: Left out.\n2. Kind of product: S-99 is new."
    assert in_words(lines, standard) == "- Left out.\n2. S-99 is new."
    # An issue that isn't about the list keeps its place.
    scope = "Requirements, Out of scope: Nobody asked for REQ-4."
    assert in_words(scope, standard) == scope
    assert in_words("", standard) == ""


def test_what_a_person_typed_keeps_its_start(standard: Standard) -> None:
    typed = "messages: none at night, see S-35"

    assert in_words(typed, standard, places=False) == (
        f"messages: none at night, see {WAYS}"
    )
    assert in_words(typed, standard) == f"none at night, see {WAYS}"


def test_the_list_of_a_run_is_read_from_its_text() -> None:
    found = listed()

    assert len(found.standard.points) == sum(map(len, AREAS.values()))
    assert found.standing is not None
    assert found.assumed == {
        "Kind of product: takes money: No",
        "Which ways besides email: SMS, or WhatsApp? Email only",
    }
    # Without requirements there is the list alone, which is all a later gate needs.
    alone = review.read_listed(LIST)
    assert alone is not None
    assert alone.standing is None and alone.assumed == frozenset()


@pytest.mark.parametrize(
    "text",
    [
        "",
        "  \n",
        "# A text without any point\n",
        # A list that breaks its own rules is no list.
        f"{HEAD}| S-1 | always | every | a | b |\n| S-1 | asked | every | c? | d |\n",
    ],
)
def test_a_run_without_a_list_that_can_be_read_has_none(text: str) -> None:
    assert review.read_listed(text, PRD) is None


def at_the_gate(known: review.Listed) -> review.Review:
    """The review of a run whose analyst noted what they assumed about the list."""
    notes = [f"Assumption: {line}" for line in sorted(known.assumed)]
    notes.append("Assumption: The app is in English.")
    return review.build(notes, [NOTICE, FIELD], [], (), known)


def test_the_gate_asks_what_is_assumed_doubted_or_not_dealt_with() -> None:
    basics = at_the_gate(listed(checked=CHECKED)).basics

    assert basics is not None
    assert basics.example == "a way back for a forgotten password"
    # First what is said about the product, then the points in the order of the list.
    assert [(ask.place, ask.why, ask.name) for ask in basics.asks] == [
        ("sells", review.ASSUMED, "Does it take money?"),
        ("messages", review.DOUBTED, "Does it send email, SMS or the like?"),
        ("S-27", review.DOUBTED, "A notice for everybody"),
        ("S-48", review.UNSETTLED, "After a failure, how much may be lost?"),
        ("S-35", review.ASSUMED, "Which ways besides email?"),
    ]
    assert [one.ask for one in basics.product] == [-1, 0, 1]
    assert [one.ask for one in basics.points] == [-1, -1, -1, 2, -1, 3, -1, 4]
    money, sends, notice, lost, ways = basics.asks
    assert (money.state, money.words, money.texts) == (DECIDED, "No", ())
    # The reviewer's open point says it for a person. The agents get it as written.
    assert notice.title == "The notice that you chose is left out."
    assert notice.more == f"The requirements put it off to later, like {PASSWORD}."
    assert notice.texts == (NOTICE,)
    # Without an open point, the reason from the review's table has to do.
    assert (sends.title, sends.words) == ("", "Yes, by email")
    assert sends.more == (
        f"A requirement sends an invitation, and {WAYS} says that only email is used."
    )
    assert sends.texts == (
        "messages: The reviewer calls this untrue. REQ-1 sends an invitation, and "
        "S-35 says that only email is used",
    )
    assert (lost.state, lost.texts, ways.words) == (OPEN, (), "Email only")


def test_a_list_without_a_password_has_no_such_example() -> None:
    no_accounts = PRD.replace("| accounts | Yes |", "| accounts | No |")

    basics = at_the_gate(listed(no_accounts)).basics

    assert basics is not None
    areas = [one.area for one in basics.points]
    assert areas == ["Who it is for", "Messages", "Messages"]
    assert basics.example == ""


def test_nothing_about_the_list_is_shown_twice() -> None:
    known = listed(checked=CHECKED)

    found = at_the_gate(known)

    # What the part about the list asks is no fault to tick, and no small rule.
    assert [fault.texts for fault in found.faults] == [(FIELD,)]
    assert [rule.text for theme in found.themes for rule in theme.rules] == [
        "The app is in English."
    ]
    # Without that part, all of it is where it was before.
    notes = [f"Assumption: {line}" for line in sorted(known.assumed)]
    before = review.build(notes, [NOTICE, FIELD], [])
    assert before.basics is None
    assert [fault.texts for fault in before.faults] == [(NOTICE,), (FIELD,)]
    assert len([rule for theme in before.themes for rule in theme.rules]) == 2


def test_a_fault_and_a_rule_are_shown_in_words_and_kept_as_written() -> None:
    rule = "Assumption: S-35 stays as it is for now."
    # A later gate has the list, and nothing to ask about it.
    alone = review.read_listed(LIST)

    found = review.build([rule], [FIELD], [NOTICE], (), alone)

    assert found.basics is None
    field, notice = found.faults
    assert (field.title, field.more) == (
        "The field shows the password.",
        f"{PASSWORD} needs it hidden.",
    )
    assert field.texts == (FIELD,)
    assert field.plain == (in_words(FIELD, listed().standard),)
    assert notice.title == "The notice that you chose is left out."
    assert notice.texts == (NOTICE,) and "S-" not in notice.plain[0]
    [small] = [one for theme in found.themes for one in theme.rules]
    assert small.text == "S-35 stays as it is for now."
    assert small.plain == f"{WAYS} stays as it is for now."
    assert small.parts == (small.plain,)
    # A run without the list shows what the agents wrote, as before.
    same = review.build([rule], [FIELD], [NOTICE])
    assert [one.plain for one in same.faults] == [(), ()]
    assert same.themes[0].rules[0].plain == ""
    assert same.faults[0].more == "S-13 needs it hidden."


@pytest.fixture
def service() -> Service:
    return demo_service(settings(HOME), lambda: NOW)


@pytest.fixture
def remote(service: Service) -> FakeRemote:
    assert isinstance(service.remote, FakeRemote)
    return service.remote


def for_people(found: review.Review) -> str:
    """All of a review that a person reads. What goes back to the agents is not."""

    def without(part: Any) -> Any:
        if isinstance(part, dict):
            return {
                key: without(value)
                for key, value in part.items()
                if key not in ("texts", "text", "place")
            }
        if isinstance(part, list | tuple):
            return [without(one) for one in part]
        return part

    return json.dumps(without(asdict(found)), ensure_ascii=False)


def test_the_first_gate_of_a_new_product_shows_its_standard_features(
    service: Service,
) -> None:
    found = service.run(TODO)["detail"].review

    basics = found.basics
    assert basics is not None
    # The made-up run has guesses about the product and about a point, and a point
    # that the reviewer doubts. Nothing in it is left undone.
    whys = [ask.why for ask in basics.asks]
    assert whys.count(review.ASSUMED) >= 2 and whys.count(review.DOUBTED) == 1
    assert basics.asks[0].name == "Does it take money?"
    notice = next(ask for ask in basics.asks if ask.why == review.DOUBTED)
    assert notice.title == "The notice for everybody that you asked for is left out."
    assert notice.texts[0].startswith(f"{notice.place}, Requirements: ")
    # It shows every way in which a point can stand.
    states = {one.state for one in basics.points}
    assert states == {BUILT, DECIDED, WAITS, UNFIT, OUT}
    assert basics.example
    # The reviewer's point about the notice is asked there, and is no fault to tick.
    assert [one.title for one in found.faults] == [
        "The page promises something that isn't true yet.",
        "The field for the password shows what somebody types.",
    ]
    rules = [rule.text for theme in found.themes for rule in theme.rules]
    assert "The app is in English." in rules
    assert not [rule for rule in rules if "takes money" in rule or "systems" in rule]
    assert re.search(r"\bS-\d", for_people(found)) is None


def test_a_change_and_a_later_gate_have_no_such_part(
    service: Service, remote: FakeRemote
) -> None:
    def state_of(run_id: str) -> Any:
        run = service.reader.snapshot().run(run_id)
        assert run is not None
        return run.state

    # A change to an app that exists says nothing about what kind of product it is.
    assert service.run(SCOPE)["detail"].review.basics is None
    # The same files in a run that waits at a later gate: only the first gate asks.
    names = views.list_files(state_of(TODO))
    listed = (IN_A_RUN, "02-prd.md", "03-spec-review.md")
    # The plan and the request say whether a run builds one module of a product.
    assert names == (*listed, "product-plan.md", "00-request.md", "15-modules.yaml")
    for name in listed:
        remote.files[f"{ROOT}{PAPER}/{name}"] = remote.files[f"{ROOT}{TODO}/{name}"]
    service.reader.snapshot(fresh=True)
    assert views.list_files(state_of(PAPER)) == (IN_A_RUN,)
    assert service.run(PAPER)["detail"].review.basics is None
    # Without its copy of the list, the first gate is as it was before there was one.
    del remote.files[f"{ROOT}{TODO}/{IN_A_RUN}"]
    service.reader.snapshot(fresh=True)
    before = service.run(TODO)["detail"].review
    assert before.basics is None
    assert [one.texts[0].partition(",")[0] for one in before.faults][1] == "S-27"
    assert "Kind of product: takes money: No" in [
        rule.text for theme in before.themes for rule in theme.rules
    ]


def test_messages_and_the_reason_to_wait_are_in_words_too(
    service: Service, remote: FakeRemote
) -> None:
    at = NOW.isoformat()
    remote.say(18, FACTORY_LOGIN, "Still open:\n- S-27, Requirements: Left out.", at)
    remote.say(18, "ravi", "messages: none at night, as S-27 says", at)
    sent = f"/send-back gate-1 {review.CHOICES}\n1. S-27: Show it on Monday"
    remote.say(18, "ravi", sent, at)

    view = service.run(TODO)

    ours, typed, chosen = (one["body"] for one in view["messages"][-3:])
    assert ours == "Still open:\n- Left out."
    # What a person typed keeps its start, and loses only the number.
    assert typed.startswith("messages: none at night, as \u201c")
    assert "S-27" not in typed
    assert chosen == f"/send-back gate-1 {review.CHOICES}\n1. Show it on Monday"
    run = service.reader.snapshot().run(TODO)
    assert run is not None
    texts = {IN_A_RUN: remote.files[f"{ROOT}{TODO}/{IN_A_RUN}"].decode()}
    plain = views.for_people(texts)
    assert plain("S-27, Requirements: Left out.") == "Left out."
    # A run without the list keeps what was written.
    assert views.for_people({})("S-27: Left out.") == "S-27: Left out."
