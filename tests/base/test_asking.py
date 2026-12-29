"""An agent's questions, written for people and read back for the app."""

from __future__ import annotations

from typing import Any

from factory import asking
from factory.documents import was_replaced
from factory.messages import numbered

FORM: list[dict[str, Any]] = [
    {
        "question": "Who sees it?",
        "suggested": "Staff",
        "choices": ["Staff", "Everyone"],
    },
    {
        "question": "How is the\ncustomer told?",
        "suggested": "Email; SMS",
        "choices": ["Email", "SMS", "A | B"],
        "many": True,
    },
    {"question": "What if it fails (twice)?", "suggested": "Try again (once)"},
]


def test_questions_are_read_back_as_they_were_asked() -> None:
    first, second, third = asking.read(numbered([asking.line(q) for q in FORM]))

    assert first == asking.Asked(1, "Who sees it?", "Staff", ("Staff", "Everyone"))
    assert second.question == "How is the customer told?"
    assert second.choices == ("Email", "SMS", "A / B") and second.many
    assert third == asking.Asked(3, "What if it fails (twice)?", "Try again (once)")


def test_text_that_is_not_a_list_of_questions_gets_one_box() -> None:
    assert asking.read("The settings are missing.") == ()
    assert asking.read("1. See these:\nfirst the log") == ()
    assert asking.read("2. Starts in the middle") == ()


def test_sixty_questions_keep_their_numbers_and_answers() -> None:
    form = [{"question": f"Point {n}?", "suggested": f"rule {n}"} for n in range(60)]
    note = numbered([asking.line(q) for q in form])
    asked = asking.read(note)
    assert [one.number for one in asked] == list(range(1, 61))
    answers = f"## 2026-12-24T10:00:00, me\n\n{note}\n\nAnswer: 57: My choice: no\n"
    assert was_replaced("rule 56", answers)
    assert not was_replaced("rule 55", answers)


def test_picking_yes_over_a_suggested_no_does_not_accept_the_suggestion() -> None:
    note = numbered(["Send a text? (suggested: No, email only)"])
    answers = f"## 2026-12-24T10:00:00, me\n\n{note}\n\nAnswer: 1: My choice: Yes\n\n"

    assert was_replaced("email only", answers)
