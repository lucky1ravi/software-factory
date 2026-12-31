"""A new product settles every point of the list of what every product has."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from conftest import REPO

from factory.checks import CheckInput, load_checks
from factory.config import load_factory
from factory.documents import accepted, chosen, questions_named

FACTORY = load_factory(REPO)
# Small enough to read at a glance. The factory's own list has its own tests.
LIST = """# What every product has

| Word | The product | Always with |
| --- | --- | --- |
| every | whatever it is | |
| accounts | people sign in | |
| public | is open to everybody | accounts |
| sells | takes money | |

## 1. Accounts

| No. | Kind | Counts for | What is expected | How it is proved |
| --- | --- | --- | --- | --- |
| S-1 | asked | every | Who uses it? | The answer is written down |
| S-2 | always | accounts | A way back for a forgotten password | Tests |
| S-3 | offered | accounts | Sign in with Google | Clicked through |
| S-4 | asked | accounts | Who may join? | Clicked through |
| S-5 | always | sells | The price with tax is shown | Clicked through |
| S-6 | offered | accounts | Save a list as a file | A file is opened |
"""
REQUEST = "A to-do list for me and my friends. People sign in on any device."
ASKED = """1. Who uses it? (suggested: Everybody who wants to join)
   - Choose one: Only me | Everybody who wants to join
2. Does it take money? (suggested: No, it is free)
3. Who may join? (suggested: Everybody by themselves)
4. Which of these do you want? (suggested: Save a list as a file)
   - Choose any: Sign in with Google | Save a list as a file
5. How large is it? (suggested: 100 people)
"""
# The first was answered as suggested, the second and fifth were skipped, the third got
# another answer, and in the fourth one of two was chosen.
ANSWERS = f"""## 2026-12-31T09:00:00+00:00, ravi

{ASKED}
Answer: 1: Everybody who wants to join. 3: Only by invitation. 4: Save a list as a file.
"""
FORM = [{"question": f"Question {n}?", "suggested": "yes"} for n in range(1, 6)]
TOPICS = (
    "Users",
    "Busiest hour",
    "Growth",
    "Speed",
    "Downtime",
    "Personal data",
    "Kept for",
    "Laws",
    "Devices and browsers",
)
BRIEF = f"""# To-do

## Goal
Friends share a to-do list.

## Size and rules
| Topic | Where it is settled |
| --- | --- |
{chr(10).join(f"| {topic} | Question 5 |" for topic in TOPICS)}

## Kind of product
| Word | Is it? | Where it is settled |
| --- | --- | --- |
| accounts | Yes | 00-request.md, "People sign in on any device" |
| public | Yes | Question 1 |
| sells | No | Question 2 |

## Standard
| Point | Where it is settled |
| --- | --- |
| S-1 | Questions 1 and 2 |
| S-4 | Question 3 |
| S-3, S-6 | Question 4 |

## Questions
{ASKED}"""
DECIDED = "# To-do\n\n## Goal\nFriends share a to-do list.\n\n## Decisions\n- Free.\n"
ACCOUNTS = '| accounts | Yes | 00-request.md, "People sign in on any device" |'
PUBLIC = (
    "| public | Yes: everybody can join "
    '| 00-answers.md, "Everybody who wants to join" |'
)
SELLS = '| sells | No | 00-answers.md, "No, it is free" |'
WHO = (
    "| S-1 | Everybody who wants to join, free "
    '| 00-answers.md, "Everybody who wants to join" |'
)
GOOGLE = '| S-3 | Later | 00-answers.md, "Sign in with Google" |'
FILE = '- Source: 00-answers.md, "Save a list as a file"\n- Standard: S-6'
PRD = f"""# To-do

## Goal
Friends share a to-do list.

## Users
- Friend: keeps tasks.

## Kind of product
| Word | Is it? | From |
| --- | --- | --- |
{ACCOUNTS}
{PUBLIC}
{SELLS}

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
{chr(10).join(f"| {topic} | 5 of them | Count them | Assumed |" for topic in TOPICS)}

## Assumptions
{chr(10).join(f"- {topic}: 5 of them." for topic in TOPICS)}

## Requirements

### REQ-1: A to-do list
Friends keep a list of tasks.
- Source: 00-request.md, "A to-do list for me and my friends"
- Screen: yes
- REQ-1.a: Given a list, when a friend adds a task, then the list shows it.
- REQ-1.b: Given an empty title, when a friend adds it, then the page says why not.

### REQ-2: A forgotten password
A person who forgot the password gets a link that works once.
- Standard: S-2
- Screen: yes
- REQ-2.a: Given an account, when its owner asks for a link, then 1 email arrives.
- REQ-2.b: Given a used link, when somebody opens it, then the page says so.

### REQ-3: Join by invitation
Only invited people can join.
- Source: 00-answers.md, "Only by invitation"
- Standard: S-4
- Screen: yes
- REQ-3.a: Given an invitation, when its owner opens it, then they can join.
- REQ-3.b: Given no invitation, when somebody tries to join, then the page says no.

### REQ-4: Save the list as a file
A friend saves the list as a file.
{FILE}
- Screen: yes
- REQ-4.a: Given 3 tasks, when a friend saves the list, then the file has 3 lines.
- REQ-4.b: Given no tasks, when a friend saves the list, then the page says why not.

## Standard
| Point | Settled | From |
| --- | --- | --- |
{WHO}
{GOOGLE}

## Out of scope
- Sharing a list with strangers.

## Later
- None
"""
NAMES = {
    "request": "00-request.md",
    "answers": "00-answers.md",
    "brief": "02-brief.md",
    "prd": "02-prd.md",
    "intake": "01-intake.yaml",
    "standard": "product-standard.md",
}


def fixes(
    folder: Path, status: str = "done", kind: str = "fix", **files: Any
) -> list[str]:
    """What the analyst has to correct. A file is left out with None."""
    given = {"request": REQUEST, "intake": "type: new_product\n", "standard": LIST}
    if status == "done":
        given |= {"answers": ANSWERS, "brief": DECIDED, "prd": PRD}
    else:
        given |= {"brief": BRIEF}
    for role, text in (given | files).items():
        if text is not None:
            (folder / NAMES[role]).write_text(text, encoding="utf-8")
    checks = load_checks(FACTORY, "product-analyst")
    assert checks is not None
    answer: dict[str, Any] = {"status": status, "summary": "Done."}
    if status == "needs_answer":
        answer["questions"] = FORM
    found = checks.check(CheckInput(answer, folder, (), person_answered=False))
    return [finding.text for finding in found if finding.kind == kind]


def changed(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, old
    return text.replace(old, new)


def test_a_product_that_settles_every_point_passes(tmp_path: Path) -> None:
    assert fixes(tmp_path) == []


def test_questions_that_ask_every_open_point_pass(tmp_path: Path) -> None:
    assert fixes(tmp_path, "needs_answer") == []


NO_SOURCE = '- Source: 00-request.md, "People sign in"\n'
KIND_NOTE = "Assumption: Kind of product: "


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        # A gap: nothing says what happens to a point that counts.
        ("- Standard: S-2\n", NO_SOURCE, "aren't settled: S-2. For each one"),
        (f"{GOOGLE}\n", "", "aren't settled: S-3. For each one"),
        (f"{WHO}\n{GOOGLE}\n", "", "aren't settled: S-1, S-3. For each one"),
        # A point is built or it isn't.
        (
            "| S-3 | Later |",
            '| S-2 | Later | 00-request.md, "sign in" |\n| S-3 | Later |',
            'S-2 under "## Standard" says "Later", but REQ-2 builds it',
        ),
        # Later: it was offered, or the person said so.
        ('"Sign in with Google" |', '"Sign in with Apple" |', "Copy the words exactly"),
        (GOOGLE, "| S-3 | Later | - |", "If nobody was asked, ask now"),
        # Doesn't apply: with the reason.
        ("| S-3 | Later |", "| S-3 | Doesn't apply |", "needs the reason"),
        ("| S-3 | Later |", "| S-3 | Doesn't apply: no |", "needs the reason"),
        ("| S-3 | Later |", "| S-3 | Doesn't apply: they sign in at work |", ""),
        ("| S-3 | Later |", "| S-3 | Does not apply: they sign in at work |", ""),
        # An offer that nobody chose is no requirement.
        (
            FILE,
            '- Source: 00-answers.md, "Sign in with Google"\n- Standard: S-3, S-6',
            "REQ-4 builds S-3, which is only offered",
        ),
        # Neither is one that only the words of a skipped question name.
        (
            FILE,
            '- Source: 00-answers.md, "Does it take money"\n- Standard: S-6',
            "REQ-4 builds S-6, which is only offered",
        ),
        # A decision needs the person's word, or a suggestion that they accepted.
        (
            WHO,
            '| S-1 | Only me | 00-answers.md, "Only me" |',
            "the person didn't say or choose it",
        ),
        # Their answer didn't say it: the suggestion counts, and they get it to check.
        (WHO, "| S-1 | Everybody | Assumed |", ""),
        (SELLS, "| sells | No | Assumed. |", ""),
        (WHO, "| S-1 | Everybody | Surely |", "needs a file and the exact words"),
        # Each point that a requirement meets has a check of its own.
        (FILE, f"{FILE}, S-4", ""),
        (
            FILE,
            f"{FILE}, S-2, S-4",
            "REQ-4 meets 3 points of product-standard.md with 2 checks.",
        ),
        ("| S-1 | Everybody who wants to join, free |", "| S-1 |  |", "was decided"),
        # Numbers that fit nothing.
        ("- Standard: S-2\n", "- Standard: S-2, S-9\n", "REQ-2 names S-9, which"),
        ("- Standard: S-2\n", "- Standard: the way back\n", "needs the number"),
        (
            "- Standard: S-2\n",
            "- Standard: S-2, S-5\n",
            "REQ-2 names S-5, which counts only for a product that is: sells.",
        ),
        ("| S-3 | Later |", "| S-7 | Later |", '"## Standard" names S-7, which'),
        (GOOGLE, f"{GOOGLE}\n{GOOGLE}", "S-3 has two rows"),
        (GOOGLE, "| S-3 | Later |", "needs three cells"),
        # The kind of product.
        (f"{SELLS}\n", "", "for: sells (takes money)."),
        (SELLS, "| sells | No | Question 2 |", '"sells" under "## Kind of product"'),
        (
            SELLS,
            '| sells | Never | 00-answers.md, "No, it is free" |',
            'must start with "Yes" or "No"',
        ),
        ("| sells | No |", "| shops | No |", '"shops" doesn\'t fit'),
        (SELLS, f"{SELLS}\n{SELLS}", '"sells" under "## Kind of product" has two'),
        (
            "| accounts | Yes |",
            "| accounts | No |",
            'so "accounts" can\'t be "No": in such a product, people sign in.',
        ),
        (
            PUBLIC,
            '| public | Yes | 00-answers.md, "Everybody by themselves" |',
            "is from your own suggestion",
        ),
    ],
)
def test_each_rule_for_the_requirements(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    found = "\n".join(fixes(tmp_path, prd=changed(PRD, old, new)))

    assert problem in found if problem else found == ""


def test_nothing_is_assumed_before_the_person_was_asked(tmp_path: Path) -> None:
    """Without questions, no answer can have missed the point of one."""
    prd = changed(PRD, SELLS, "| sells | No | Assumed |")
    prd = changed(prd, WHO, "| S-1 | Everybody | Assumed |")

    found = "\n".join(fixes(tmp_path, prd=prd, answers=None))

    assert '"sells" under "## Kind of product" says "Assumed", but the person' in found
    assert 'S-1 under "## Standard" says "Assumed", but the person' in found


def test_only_what_is_asked_can_be_assumed(tmp_path: Path) -> None:
    """An offer waits for later, and what every product has needs no answer."""
    later = changed(PRD, GOOGLE, "| S-3 | Later | Assumed |")
    taken_out = changed(PRD, "- Standard: S-2\n", NO_SOURCE)
    taken_out = changed(taken_out, GOOGLE, f"{GOOGLE}\n| S-2 | Taken out | Assumed |")

    assert "If nobody was asked, ask now" in "\n".join(fixes(tmp_path, prd=later))
    assert "needs a file and the exact words" in "\n".join(
        fixes(tmp_path, prd=taken_out)
    )


def test_the_person_gets_what_was_assumed_about_the_list(tmp_path: Path) -> None:
    assert not [line for line in fixes(tmp_path, kind="note") if KIND_NOTE in line]
    prd = changed(PRD, SELLS, "| sells | No | Assumed |")
    prd = changed(prd, WHO, "| S-1 | Everybody who wants to join | Assumed |")

    found = fixes(tmp_path, kind="note", prd=prd)

    assert f"{KIND_NOTE}takes money: No" in found
    assert "Assumption: Who uses it? Everybody who wants to join" in found


def test_what_the_list_asks_for_needs_nobody_who_said_it(tmp_path: Path) -> None:
    """Only with the list, and only for what goes into every product."""
    assert "REQ-2 needs a line like: - Source" not in "\n".join(fixes(tmp_path))
    offered = changed(PRD, FILE, "- Standard: S-6")
    assert "REQ-4 needs a line like: - Source" in "\n".join(
        fixes(tmp_path, prd=offered)
    )


def test_a_run_from_before_the_list_goes_on_as_it_was(tmp_path: Path) -> None:
    without = changed(PRD, "- Standard: S-2\n", NO_SOURCE)
    for part in ("## Kind of product", "## Standard"):
        start = without.index(part)
        without = without[:start] + without[without.index("\n## ", start) + 1 :]
    assert "S-1" not in without

    assert fixes(tmp_path, prd=without, standard=None) == []


def test_only_a_new_product_settles_the_whole_list(tmp_path: Path) -> None:
    """An existing app gets nothing by itself."""
    without = changed(PRD, "- Standard: S-2\n", NO_SOURCE)

    assert fixes(tmp_path, prd=without, intake="type: change\n") == []


def test_a_change_asks_what_it_needs_and_no_more(tmp_path: Path) -> None:
    assert fixes(tmp_path, "needs_answer", brief=BARE, intake="type: change\n") == []


def test_without_the_kind_of_product_nothing_else_is_guessed(tmp_path: Path) -> None:
    start, end = PRD.index("## Kind of product"), PRD.index("## Targets")

    assert fixes(tmp_path, prd=PRD[:start] + PRD[end:]) == [
        '02-prd.md needs a table under "## Kind of product", with a row for each '
        'of: accounts, public, sells. Each row says "Yes" or "No", and where that is '
        "settled."
    ]


@pytest.mark.parametrize(
    ("row", "problem"),
    [
        ('| S-2 | Taken out | 00-answers.md, "Only by invitation" |', ""),
        (
            '| S-2 | Taken out | 00-answers.md, "No, it is free" |',
            "isn't in the person's own answer",
        ),
        ("| S-2 | Taken out | - |", "needs a file and the exact words"),
        (
            '| S-2 | Never | 00-answers.md, "Only by invitation" |',
            'S-2 under "## Standard" isn\'t a question for the person. Write',
        ),
        (
            '| S-2 | Later | 00-answers.md, "Only by invitation" |',
            "can't wait for later: it belongs to every product like this one",
        ),
    ],
)
def test_only_the_person_takes_out_what_every_product_has(
    tmp_path: Path, row: str, problem: str
) -> None:
    prd = changed(PRD, "- Standard: S-2\n", NO_SOURCE)
    prd = changed(prd, GOOGLE, f"{GOOGLE}\n{row}")

    found = "\n".join(fixes(tmp_path, prd=prd))

    assert problem in found if problem else found == ""


def test_an_offer_is_built_or_waits(tmp_path: Path) -> None:
    row = '| S-3 | With Google | 00-answers.md, "Sign in with Google" |'

    found = "\n".join(fixes(tmp_path, prd=changed(PRD, GOOGLE, row)))

    assert 'S-3 under "## Standard" is offered to the person.' in found


BARE = """# To-do

## Goal
Friends share a to-do list.

## Questions
1. Question 1? (suggested: yes)
2. Question 2? (suggested: yes)
3. Question 3? (suggested: yes)
4. Question 4? (suggested: yes)
5. Question 5? (suggested: yes)
"""
OFFERS = "| S-3, S-6 | Question 4 |"
FIRST = "| S-1 | Questions 1 and 2 |"


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        # Every point that the person decides is asked, or a file settles it.
        ("| S-4 | Question 3 |\n", "", "count for this product: S-4. Ask each one"),
        (OFFERS, "| S-3 | Question 4 |", "count for this product: S-6. Ask each"),
        ("| S-4 | Question 3 |", "| S-4 | Question 9 |", "names question 9, which"),
        ("| S-4 | Question 3 |", '| S-4 | 00-request.md, "sign in" |', ""),
        ("| S-4 | Question 3 |", '| S-4 | 00-request.md, "invited" |', "Copy the"),
        ("| S-4 | Question 3 |", "| S-4 | We will see |", 'such as "Question 3"'),
        # A question is named by its number, in whatever words.
        (FIRST, "| S-1 | Questions 1 to 2 |", ""),
        (FIRST, "| S-1 | Questions 1-2. |", ""),
        (FIRST, "| S-1 | Question 1, Question 2 |", ""),
        (FIRST, '| S-1 | Questions 1 and 2, as under "Kind of product" |', ""),
        (FIRST, "| S-1 | Questions 1 to 9 |", "names question 9, which"),
        (
            FIRST,
            '| S-1 | See "Kind of product" |',
            'says "See "Kind of product"". It needs a file and the exact words',
        ),
        (FIRST, "| S-1 | The same as the kind |", "also when another table names it"),
        # Words that somebody said name no question.
        (FIRST, '| S-1 | 00-request.md, "see question 9" |', "Copy the words"),
        ("| S-4 | Question 3 |", "| S-4 | Doesn't apply: no |", "needs the reason"),
        (OFFERS, "| S-3, S-6, S-9 | Question 4 |", "names S-9, which product-"),
        (OFFERS, "| S-3, S-5, S-6 | Question 4 |", "names S-5, which counts only"),
        (OFFERS, f"{OFFERS}\n| The offers | Question 4 |", "needs two cells"),
        # What goes into every product needs no question, and may have one.
        ("| S-4 | Question 3 |", "| S-2, S-4 | Question 3 |", ""),
        # The kind of product: asked, or said.
        ("| sells | No | Question 2 |\n", "", "for: sells (takes money)."),
        ("| sells | No | Question 2 |", "| sells | No | Question 7 |", "question 7"),
        ("| sells | No | Question 2 |", "| sells | No | Surely |", "needs a file"),
        ("| accounts | Yes |", "| accounts | No |", 'can\'t be "No"'),
    ],
)
def test_each_rule_for_the_first_questions(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    brief = changed(BRIEF, old, new)

    found = "\n".join(fixes(tmp_path, "needs_answer", brief=brief))

    assert problem in found if problem else found == ""


def test_what_always_goes_in_is_not_a_point_to_ask(tmp_path: Path) -> None:
    """A product that sells: the price with tax needs no question."""
    brief = changed(BRIEF, "| sells | No |", "| sells | Yes |")

    assert fixes(tmp_path, "needs_answer", brief=brief) == []


def test_later_questions_are_about_the_answers(tmp_path: Path) -> None:
    """Whatever they leave open shows in the requirements."""
    found = fixes(tmp_path, "needs_answer", brief=BARE, answers=ANSWERS)

    assert found == []


def test_the_tables_do_not_count_as_words_of_the_brief(tmp_path: Path) -> None:
    rows = "\n".join(f"| S-3 | Question 4 | {'word ' * 40}|" for _ in range(20))
    brief = changed(BRIEF, OFFERS, f"{OFFERS}\n{rows}")

    found = "\n".join(fixes(tmp_path, "needs_answer", brief=brief))

    assert "needs two cells" in found
    assert "must fit on one page" not in found


@pytest.mark.parametrize(
    ("cell", "numbers"),
    [
        ("Question 3", [3]),
        ("questions 3 and 4.", [3, 4]),
        ("Questions 1, 2, and 12", [1, 2, 12]),
        ("Questions 7 to 9", [7, 9]),
        ("Questions 7-9", [7, 9]),
        ("Questions 7 \u2013 9", [7, 9]),
        ("Question 1, Question 2", [1, 2]),
        ('00-request.md, "see question 5"', []),
        ("Doesn't apply: nobody signs in", []),
        ("3", []),
    ],
)
def test_the_questions_that_a_cell_names(cell: str, numbers: list[int]) -> None:
    assert questions_named(cell) == numbers


@pytest.mark.parametrize(
    ("words", "counts"),
    [
        ("Everybody who wants to join", True),
        ("Only by invitation", True),
        ("Save a list as a file", True),
        # A suggestion that was skipped counts as the answer.
        ("No, it is free", True),
        ("100 people", True),
        # Offered and not chosen, and a suggestion that got another answer.
        ("Sign in with Google", False),
        ("Only me", False),
        ("Everybody by themselves", False),
    ],
)
def test_what_a_person_said_or_accepted(words: str, counts: bool) -> None:
    assert accepted(words, ANSWERS) is counts


@pytest.mark.parametrize(
    ("words", "counts"),
    [
        ("Save a list as a file", True),
        ("No, it is free", True),
        ("Everybody who wants to join", True),
        ("Sign in with Google", False),
        # Whoever skips a question takes its suggestion, and not its other words.
        ("Does it take money", False),
        ("How large is it", False),
    ],
)
def test_what_a_person_picked_of_an_offer(words: str, counts: bool) -> None:
    assert chosen(words, ANSWERS) is counts
    # A decision may still quote the question that was accepted.
    assert accepted("Does it take money", ANSWERS)
