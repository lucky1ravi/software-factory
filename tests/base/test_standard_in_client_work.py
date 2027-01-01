"""Client work: the contract settles the list of what every product has.

What the contract covers is built, what it rules out is taken out with its words, and
what it doesn't list is not offered: the row says so, for a talk with the client.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from conftest import REPO
from test_standard_settled import (
    BRIEF,
    FACTORY,
    FILE,
    GOOGLE,
    NO_SOURCE,
    OFFERS,
    PRD,
    SELLS,
    changed,
    fixes,
)

from factory.agent_tests import load_cases
from factory.standard import STANDARD_FILE

CONTRACT = """# Contract: a to-do list for a client

## What is delivered
1. Friends sign in and keep a list of tasks.
2. Only invited people can join.
3. A friend saves the list as a file.
4. The list is free, and nobody pays for it.

## Not part of this contract
- Signing in with Google.
- A way back for a forgotten password. The client sets a new one by hand.
- Anything that this contract doesn't list is quoted separately.
"""
LIMIT = 'contract.md, "Anything that this contract doesn\'t list is quoted separately"'
NOT_IN_IT = f"| S-3 | Later: not in the contract | {LIMIT} |"
ANALYST = "product-analyst"


def with_contract(folder: Path, status: str = "done", **files: Any) -> str:
    """What the analyst has to correct in work for a client."""
    (folder / "contract.md").write_text(CONTRACT, encoding="utf-8")
    return "\n".join(fixes(folder, status, **files))


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        # What the contract doesn't list waits, and the row quotes where it says so.
        (GOOGLE, NOT_IN_IT, ""),
        (
            GOOGLE,
            '| S-3 | Later: not in the contract | contract.md, "Google is extra" |',
            '"Google is extra" isn\'t in contract.md. Copy the words exactly',
        ),
        # What the contract covers is built, also an offer that nobody ticked.
        (
            FILE,
            '- Source: contract.md, "A friend saves the list as a file"\n'
            "- Standard: S-6",
            "",
        ),
        # It answers what the person would be asked otherwise.
        (
            '- Source: 00-answers.md, "Only by invitation"',
            '- Source: contract.md, "Only invited people can join"',
            "",
        ),
        (SELLS, '| sells | No | contract.md, "nobody pays for it" |', ""),
    ],
)
def test_a_contract_settles_a_point_like_the_persons_words(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    found = with_contract(tmp_path, prd=changed(PRD, old, new))

    assert problem in found if problem else found == ""


@pytest.mark.parametrize(
    ("row", "problem"),
    [
        (
            '| S-2 | Taken out | contract.md, "The client sets a new one by hand" |',
            "",
        ),
        (
            '| S-2 | Taken out | contract.md, "No passwords" |',
            '"No passwords" isn\'t in contract.md',
        ),
        # Silence in the contract takes nothing out of a product.
        (f"| S-2 | Later: not in the contract | {LIMIT} |", "can't wait for later"),
    ],
)
def test_what_every_product_has_stays_unless_the_contract_rules_it_out(
    tmp_path: Path, row: str, problem: str
) -> None:
    prd = changed(PRD, "- Standard: S-2\n", NO_SOURCE)
    prd = changed(prd, GOOGLE, f"{GOOGLE}\n{row}")

    found = with_contract(tmp_path, prd=prd)

    assert problem in found if problem else found == ""


def test_the_first_questions_leave_out_what_the_contract_does_not_list(
    tmp_path: Path,
) -> None:
    brief = changed(BRIEF, OFFERS, f"| S-3, S-6 | {LIMIT} |")

    assert with_contract(tmp_path, "needs_answer", brief=brief) == ""


def test_a_contract_that_is_not_there_proves_nothing(tmp_path: Path) -> None:
    found = "\n".join(fixes(tmp_path, prd=changed(PRD, GOOGLE, NOT_IN_IT)))

    assert "names contract.md, which isn't a file in which the person says" in found


def test_the_analysts_test_set_has_each_kind_of_product() -> None:
    """A company tool, a shop and client work, beside the three from before."""
    cases = {case.name: case for case in load_cases(FACTORY, ANALYST).cases}
    known = {name: " ".join(case.right["known"]) for name, case in cases.items()}
    for name in ("to-do-list", "bill-splitter", "letting-agency-website"):
        assert name in cases

    assert "we don't sell it" in cases["leave-requests"].files["00-request.md"]
    assert "It takes no money" in known["leave-requests"]

    # The client names a payment provider that the list doesn't. So an analyst who
    # chooses one without asking can't hit it.
    the_list = (REPO / STANDARD_FILE).read_text(encoding="utf-8")
    assert "PayU" in cases["coffee-shop"].client and "PayU" not in the_list
    assert "The payments go through PayU" in known["coffee-shop"]

    # Everything that must stay out is named by the contract itself.
    client_work = cases["parking-for-a-client"]
    outside = client_work.files["contract.md"].partition("## Not part of this contract")
    for words in ("Paying for parking", "a waiting list", "SMS", "other systems"):
        assert words in outside[2]
    assert known["parking-for-a-client"].count("Left out:") == 2
