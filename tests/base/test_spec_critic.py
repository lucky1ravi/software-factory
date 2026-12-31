"""Agent 3's fixed checks, and its test documents."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import REPO

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import form_problems, load_factory
from factory.documents import POINT, part, requirements, table_rows
from factory.errors import ConfigError
from factory.standard import read_standard

FACTORY = load_factory(REPO)
AGENT_3 = "spec-critic"
REQUEST = "Let members cancel a class, so that somebody else can come."
ANSWERS = """## 2026-12-22T09:00:00+00:00, ravi

1. Until when? (suggested: a day before it starts)

Answer: 1: Until 2 hours before.
"""
PRD = """# Cancel a class

## Requirements

### REQ-1: Cancel a class
A member can cancel a class **until 1 hour** before it.

### REQ-2: Keep a waiting list
Members can wait for a free place.

## Out of scope
- Money back.
"""
REVIEW = """# Review of the requirements

## Issues

### 1. Blocker: Members can cancel too late
- About: REQ-1
- Line: 02-prd.md, "until 1 hour"
- Line: 00-answers.md, "Until 2 hours before"
- Problem: The person wants 2 hours.
- Fix: Change it to 2 hours,
  also in the checks.

### 2. Should fix: Nobody asked for a waiting list
- About: REQ-2, Out of scope
- Line: 02-prd.md, "Members can wait"
- Problem: It isn't in the request.
- Fix: Move it to "Later".

### 3. Suggestion: Say why it's refused
- About: REQ-1
- Line: 02-prd.md, "cancel a class"
- Problem: A member doesn't learn why.
- Fix: Add a message.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for it |
| REQ-2 | out | Nobody asked for it |
"""
CLEAN = """# Review

## Issues
None

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | Asked for |
| REQ-2 | in | Asked for |
"""
FORM: dict[str, Any] = {
    "status": "done",
    "summary": "Two issues.",
    "verdict": "fix",
    "decide": [],
    "issues": [
        {"where": "REQ-1", "what": "Change it to 2 hours."},
        {"where": "REQ-2, Out of scope", "what": "Take out the waiting list."},
    ],
}


def findings(folder: Path, review: str = REVIEW, **form: Any) -> list[str]:
    """What the checks say about a review and its form."""
    files = {"00-request.md": REQUEST, "00-answers.md": ANSWERS, "02-prd.md": PRD}
    # An agent wrote this file, so it proves nothing.
    files |= {"03-spec-review.md": review, "01-intake.yaml": REQUEST}
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")
    checks = load_checks(FACTORY, AGENT_3)
    assert checks is not None
    given = CheckInput({**FORM, **form}, folder, (), person_answered=False)
    return [f"{finding.kind}: {finding.text}" for finding in checks.check(given)]


def test_a_good_review_passes(tmp_path: Path) -> None:
    assert findings(tmp_path) == []


def test_a_review_without_issues_passes(tmp_path: Path) -> None:
    assert findings(tmp_path, CLEAN, verdict="pass", issues=[]) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("## Issues\n", "## Faults\n", 'needs "## Issues"'),
        ("## Scope\n", "## Contract\n", 'needs a table under "## Scope"'),
        ("### 1. Blocker:", "### Blocker 1:", "must look like: ### 1. Blocker"),
        ("### 1. Blocker:", "### 1. Problem:", "must look like: ### 1. Blocker"),
        ("- Problem: The person wants 2 hours.\n", "", 'line "- Problem: ..."'),
        ("- About: REQ-2, Out of scope\n", "", 'Issue 2 needs a line "- About: ..."'),
        ("REQ-2, Out of scope", "REQ-2, REQ-7", '"REQ-7" is neither'),
        ("REQ-2, Out of scope", "REQ-2, Money", '"Money" is neither'),
        ('- Line: 02-prd.md, "Members can wait"\n', "", "Issue 2 needs a line like"),
        ('"Members can wait"', '"Members may wait"', "Copy the words exactly"),
        ('02-prd.md, "Members', '01-intake.yaml, "Members', "a file that you can"),
        ('02-prd.md, "Members', 'contract.md, "Members', "a file that you can"),
        ('"Until 2 hours before"', '"a day before"', "is only a suggestion"),
        ("| REQ-2 | out | Nobody asked for it |\n", "", "REQ-2 is 0 times"),
        ("| REQ-2 | out |", "| REQ-1 | in |", "REQ-1 is 2 times"),
        ("| REQ-2 | out |", "| REQ-3 | in |", '"REQ-3" is in the table'),
        ("| REQ-2 | out |", "| REQ-2 | maybe |", "REQ-2 needs a scope"),
        ("| out | Nobody asked for it |", "| out | |", "REQ-2 needs a scope"),
        ("- About: REQ-2, Out of scope", "- About: Out of scope", 'REQ-2 is "out"'),
        ("### 2. Should fix:", "### 2. Suggestion:", 'REQ-2 is "out"'),
        ("### 3. Suggestion:", "### 3. Blocker:", "must list the same blockers"),
    ],
)
def test_each_rule_for_a_review(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    assert old in REVIEW
    assert problem in "\n".join(findings(tmp_path, REVIEW.replace(old, new)))


def test_an_unclear_requirement_needs_only_an_issue(tmp_path: Path) -> None:
    unclear = REVIEW.replace("| REQ-1 | in |", "| REQ-1 | unclear |")
    assert findings(tmp_path, unclear) == []


def test_only_the_best_suggestions_stay(tmp_path: Path) -> None:
    third = REVIEW.split("### 3. ")[1].split("## Scope")[0]
    more = "".join(f"### {number}. {third}" for number in range(3, 7))
    found = findings(tmp_path, REVIEW.replace(f"### 3. {third}", more))
    assert found == ["fix: 4 suggestions are too many. Keep 3."]


@pytest.mark.parametrize(
    ("review", "form", "problem"),
    [
        (REVIEW, {"verdict": "pass"}, 'The verdict must be "fix"'),
        (CLEAN, {"issues": []}, 'The verdict must be "pass"'),
        (REVIEW, {"issues": FORM["issues"][:1]}, "must list the same blockers"),
        (REVIEW, {"issues": FORM["issues"][::-1]}, "in the same order"),
        (CLEAN, {"verdict": "pass"}, "must list the same blockers"),
        (REVIEW, {"status": "needs_answer"}, "A review asks no questions"),
    ],
)
def test_the_form_says_the_same_as_the_review(
    tmp_path: Path, review: str, form: dict[str, Any], problem: str
) -> None:
    assert problem in "\n".join(findings(tmp_path, review, **form))


JOIN: dict[str, Any] = {
    "title": "Who can join?",
    "now": "Anyone can join.",
    "why": "You said 100 people.",
    "choices": [
        {"choice": "Anyone", "means": "As it is now", "change": ""},
        {"choice": "Only people I add", "means": "", "change": "Only added people."},
    ],
    "about": ["REQ-1", "Out of scope"],
}


@pytest.mark.parametrize(
    ("form", "problem"),
    [
        ({"decide": [JOIN]}, ""),
        ({"decide": [{**JOIN, "about": ["REQ-9"]}]}, '"REQ-9" is neither'),
        ({"decide": [{**JOIN, "about": ["Money"]}]}, '"Money" is neither'),
        ({"decide": [{**JOIN, "screen": "home"}]}, 'no screen with the id "home"'),
        (
            {
                "themes": [
                    THEME := {"title": "A", "about": "B", "requirements": ["REQ-1"]}
                ]
            },
            "",
        ),
        ({"themes": [THEME, THEME]}, "REQ-1 is in 2 themes"),
        ({"themes": [{**THEME, "requirements": ["REQ-9"]}]}, "no such requirement"),
    ],
)
def test_what_goes_to_a_person_is_really_there(
    tmp_path: Path, form: dict[str, Any], problem: str
) -> None:
    found = "\n".join(findings(tmp_path, **form))
    assert problem in found if problem else found == ""


def test_a_review_says_what_needs_a_person_or_that_nothing_does(tmp_path: Path) -> None:
    with pytest.MonkeyPatch.context() as patch:
        patch.delitem(FORM, "decide")
        assert "`decide` is missing" in "\n".join(findings(tmp_path))


PROTOTYPE_REVIEW = """# Review of the prototype

## Issues

### 1. Blocker: A late class can still be cancelled
- About: REQ-1
- Screen: my-classes
- Problem: The button stands next to a class that starts in 1 hour.
- Fix: Replace it by a sentence that says why.

### 2. Should fix: Reports that nobody asked for
- About: Requirements
- Screen: reports
- Problem: No requirement asks for reports.
- Fix: Take the screen out.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| my-classes | in | REQ-1 |
| reports | out | Nobody asked for it |
"""


def prototype_findings(folder: Path, review: str, **form: Any) -> list[str]:
    """What the checks say about the review of a prototype with two screens."""
    screens = [
        {"name": name, "title": name, "role": "Member", "tags": ["REQ-1"]}
        for name in ("my-classes", "reports")
    ]
    pages = {"screens": screens, "tags": ["REQ-1"], "paths": ["x"], "problems": []}
    (folder / "prototype").mkdir()
    (folder / "prototype" / "pages.json").write_text(json.dumps(pages))
    (folder / "02-prd.md").write_text(PRD, encoding="utf-8")
    (folder / "04-prototype-review.md").write_text(review, encoding="utf-8")
    checks = load_checks(FACTORY, AGENT_3)
    assert checks is not None
    issues = [
        {"where": "REQ-1, my-classes", "what": "Take out the button."},
        {"where": "Requirements, reports", "what": "Take out the screen."},
    ]
    answer = {**FORM, "issues": issues, **form}
    given = CheckInput(answer, folder, (), False, reviews="prototype-builder")
    return [finding.text for finding in checks.check(given)]


def test_a_good_review_of_a_prototype_passes(tmp_path: Path) -> None:
    assert prototype_findings(tmp_path, PROTOTYPE_REVIEW) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("- Screen: my-classes\n", "", 'Issue 1 needs a line "- Screen: ..."'),
        ("- Screen: my-classes", "- Screen: home", 'no screen with the id "home"'),
        ("- About: REQ-1", "- About: REQ-9", '"REQ-9" is neither a requirement'),
        ("- Fix: Take the screen out.\n", "", 'Issue 2 needs a line "- Fix: ..."'),
        ("| my-classes | in | REQ-1 |\n", "", "my-classes is 0 times in the table"),
        ("| my-classes |", "| home |", '"home" is in the table, but there is no such'),
        ("- Screen: reports", "- Screen: my-classes", 'reports is "out", so it needs'),
        ("## Screens", "## Scope", 'needs a table under "## Screens"'),
        ("### 2. Should fix", "### 2. Suggestion", "must list the same blockers"),
    ],
)
def test_each_rule_for_the_review_of_a_prototype(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    assert old in PROTOTYPE_REVIEW
    review = PROTOTYPE_REVIEW.replace(old, new)
    assert problem in "\n".join(prototype_findings(tmp_path, review))


SETTLED = """# A list for the team

## Kind of product

| Word | Is it? | From |
| --- | --- | --- |
| accounts | Yes | 00-request.md, "members" |
| messages | No | Assumed |

## Requirements

### REQ-1: Cancel a class
A member can cancel a class until 2 hours before it.

### REQ-2: A way back for a forgotten password
A link by email replaces a forgotten password. It works once, for 30 minutes.
- Standard: S-13

## Standard

| Point | Settled | From |
| --- | --- | --- |
| S-1 | For the members of one studio | 00-request.md, "members" |
| S-12 | Only by invitation | 00-answers.md, "Until 2 hours before" |
| S-50, S-51 | Later | Question 4 |
"""
JUDGED = """# Review of the requirements

## Issues

### 1. Blocker: The product sends messages
- About: Kind of product
- Line: 02-prd.md, "A link by email replaces a forgotten password"
- Line: product-standard.md, "A forgotten password is replaced through a link"
- Problem: REQ-2 sends an email, so "No" for messages is wrong.
  The points for products that send messages are missing: S-31 to S-34.
- Fix: Write "Yes", and settle those points.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for it |
| REQ-2 | in | S-13 of the list |

## Standard

| Row | True | Why |
| --- | --- | --- |
| accounts | yes | Members sign in |
| messages | no | REQ-2 sends an email |
| S-1 | yes | The request says members |
| S-12 | yes | Their answer |
| S-50 | yes | Not chosen |
| S-51 | yes | Not chosen |
"""
ONE_ISSUE = [{"where": "Kind of product", "what": "It sends messages."}]


def settled(
    folder: Path, review: str = JUDGED, listed: bool = True, **more: Any
) -> list[str]:
    """What the checks say about the review of a product that settles the list."""
    files = {"00-request.md": REQUEST, "00-answers.md": ANSWERS, "02-prd.md": SETTLED}
    files |= {"03-spec-review.md": review, "01-intake.yaml": REQUEST}
    if listed:
        standard = REPO / ".factory" / "product-standard.md"
        files["product-standard.md"] = standard.read_text(encoding="utf-8")
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")
    checks = load_checks(FACTORY, AGENT_3)
    assert checks is not None
    form = {**FORM, "issues": ONE_ISSUE, **more}
    given = CheckInput(form, folder, (), person_answered=False)
    return [finding.text for finding in checks.check(given)]


def test_a_review_judges_each_word_and_point_of_the_list(tmp_path: Path) -> None:
    assert settled(tmp_path) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("## Standard\n\n| Row", "## List\n\n| Row", 'table under "## Standard"'),
        ("| S-51 | yes | Not chosen |\n", "", "S-51 is 0 times in the table"),
        ("| S-51 | yes |", "| S-50 | yes |", "S-50 is 2 times in the table"),
        ("| S-51 | yes |", "| S-13 | yes |", '"S-13" is in the table'),
        ("| S-1 | yes |", "| S-1 | mostly |", 'S-1 under "## Standard" needs'),
        ("| S-1 | yes | The request says members |", "| S-1 | yes | |", "S-1 under"),
        ("| S-12 | yes |", "| S-12 | no |", 'S-12 is "no"'),
        # An issue about S-13 says nothing about S-1.
        ("| S-1 | yes |", "| S-1 | no |", 'S-1 is "no"'),
        ("### 1. Blocker:", "### 1. Suggestion:", 'messages is "no"'),
        ("| REQ-2 | in |", "| REQ-2 | out |", 'REQ-2 can\'t be "out": it names S-13'),
        ('"A forgotten password is', '"A lost password is', "Copy the words exactly"),
    ],
)
def test_each_rule_for_the_review_of_a_settled_list(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    assert old in JUDGED
    assert problem in "\n".join(settled(tmp_path, JUDGED.replace(old, new)))


@pytest.mark.parametrize(
    ("place", "problem"),
    [
        # A row of the two tables can need a person: a word, or a point.
        ("messages", ""),
        ("S-12", ""),
        ("S-51", ""),
        # A point that a requirement meets is there as well.
        ("S-13", ""),
        ("S-99", 'nor a row under "Kind of product" or "Standard".'),
    ],
)
def test_a_decision_can_be_about_a_point_of_the_list(
    tmp_path: Path, place: str, problem: str
) -> None:
    found = "\n".join(settled(tmp_path, decide=[{**JOIN, "about": [place]}]))
    assert problem in found
    assert bool(found) == bool(problem)


@pytest.mark.parametrize(
    ("place", "problem"),
    [
        ("Kind of product", ""),
        # A row is named by its word or its point.
        ("messages", ""),
        ("S-12", ""),
        ("REQ-2, S-12", ""),
        # The issue has to say which requirement it is about.
        ("S-13", '"S-13" has no row in 02-prd.md. It is met by REQ-2, so give the'),
        ("S-99", "neither a requirement nor a heading in 02-prd.md, nor a row under"),
        ("Money", '"Money" is neither a requirement nor a heading'),
    ],
)
def test_an_issue_can_be_about_a_row_of_the_list(
    tmp_path: Path, place: str, problem: str
) -> None:
    old = "- About: Kind of product"
    assert old in JUDGED
    review = JUDGED.replace(old, f"- About: {place}")
    form = [{**ONE_ISSUE[0], "where": place}]
    found = "\n".join(settled(tmp_path, review, issues=form))
    assert problem in found
    assert bool(found) == bool(problem)


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ('screens.md, "A row opens the thing itself."', ""),
        ('screens.md, "A row opens nothing."', "isn't in screens.md"),
        ('industry.md, "Anything."', "industry.md isn't a file that you can quote"),
    ],
)
def test_a_review_can_quote_how_screens_are_built(
    tmp_path: Path, line: str, problem: str
) -> None:
    screens = (REPO / ".factory" / "screens.md").read_text(encoding="utf-8")
    (tmp_path / "screens.md").write_text(screens, encoding="utf-8")
    (tmp_path / "industry.md").write_text("Anything.", encoding="utf-8")
    old = (
        '- Line: product-standard.md, "A forgotten password is replaced through a link"'
    )
    assert old in JUDGED
    found = "\n".join(settled(tmp_path, JUDGED.replace(old, f"- Line: {line}")))
    assert problem in found
    assert bool(found) == bool(problem)


def test_a_requirement_of_the_list_can_be_unclear(tmp_path: Path) -> None:
    unclear = JUDGED.replace("| REQ-2 | in |", "| REQ-2 | unclear |")
    unclear = unclear.replace(
        "- About: Kind of product", "- About: Kind of product, REQ-2"
    )
    found = settled(tmp_path, unclear)
    # Only the form is behind: it still names the issue without the requirement.
    assert found == [
        "Your form and your review must list the same blockers and "
        '"should fix" points, in the same order and with the same requirements.'
    ]


def test_a_run_without_the_list_is_reviewed_as_before(tmp_path: Path) -> None:
    quoted = '"A forgotten password is replaced through a link"'
    bare = JUDGED.split("## Standard")[0]
    bare = bare.replace(f"- Line: product-standard.md, {quoted}\n", "")
    assert settled(tmp_path, bare, listed=False) == []
    out = bare.replace("| REQ-2 | in |", "| REQ-2 | out |")
    assert "can't be" not in "\n".join(settled(tmp_path, out, listed=False))


def test_a_missing_review_goes_back(tmp_path: Path) -> None:
    checks = load_checks(FACTORY, AGENT_3)
    assert checks is not None
    given = CheckInput(FORM, tmp_path, (), person_answered=False)
    assert [f.text for f in checks.check(given)] == ["03-spec-review.md is missing."]


@pytest.mark.parametrize(
    ("name", "documents", "faults"),
    [("cases", 10, 14), ("held-back", 5, 6), ("prototypes", 6, 8)],
)
def test_the_test_documents_are_complete(
    name: str, documents: int, faults: int
) -> None:
    loaded = load_cases(FACTORY, AGENT_3, name)
    cases = loaded.cases
    # Each kind of review has its own instructions for the grader.
    assert f"`{cases[0].right['document']}`" in loaded.grader
    assert len(cases) == documents
    assert sum(len(case.right["known"]) for case in cases) == faults
    for case in cases:
        assert len(case.right["known"]) in (0, 2)
        assert requirements(case.files["02-prd.md"])
        intake = yaml.safe_load(case.files["01-intake.yaml"])
        assert form_problems(FACTORY.form("01-intake"), intake) == []


def test_the_documents_for_what_a_person_decides_are_complete() -> None:
    loaded = load_cases(FACTORY, AGENT_3, "decisions")
    points = {case.name: len(case.right["known"]) for case in loaded.cases}
    assert points == {
        "to-do-list": 5,
        "letting-agency-website": 2,
        "sign-in-details-by-email": 1,
        "name-of-a-button": 0,
    }
    assert "`decisions.md`" in loaded.grader
    for case in loaded.cases:
        assert case.right["document"] == "decisions.md"
        assert requirements(case.files["02-prd.md"])
        intake = yaml.safe_load(case.files["01-intake.yaml"])
        assert form_problems(FACTORY.form("01-intake"), intake) == []


def test_agent_2s_checks_find_none_of_the_faults(tmp_path: Path) -> None:
    checks = load_checks(FACTORY, "product-analyst")
    assert checks is not None
    for name in ("cases", "held-back"):
        for case in load_cases(FACTORY, AGENT_3, name).cases:
            folder = tmp_path / name / case.name
            for file, text in case.files.items():
                path = folder / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            brief = "## Goal\nx\n\n## Decisions\n- x\n"
            (folder / "02-brief.md").write_text(brief, encoding="utf-8")
            given = CheckInput({"status": "done"}, folder, (), person_answered=False)
            assert {finding.kind for finding in checks.check(given)} == {"note"}


GAPS = {
    "bill-splitter": 0,
    "to-do-list": 0,
    "letting-agency-website": 0,
    "bill-splitter-gaps": 1,
    "to-do-list-gaps-1": 2,
    "to-do-list-gaps-2": 2,
    "letting-agency-gaps-1": 2,
    "letting-agency-gaps-2": 3,
}


def test_the_documents_for_what_every_product_has_are_complete() -> None:
    loaded = load_cases(FACTORY, AGENT_3, "standard")
    assert {case.name: len(case.right["known"]) for case in loaded.cases} == GAPS
    # Nine of the ten gaps, and at most one wrong blocker in each document.
    assert loaded.ready_when == {"known": 0.9, "wrong": 1}
    assert "`03-spec-review.md`" in loaded.grader
    assert "`product-standard.md`" in loaded.grader
    # The documents keep the list that they were settled with, whatever it says today.
    kept = loaded.common / "standard" / "product-standard.md"
    assert len(read_standard(kept).points) == 74
    for case in loaded.cases:
        assert case.files["product-standard.md"] == kept.read_text(encoding="utf-8")
        assert requirements(case.files["02-prd.md"])
        intake = yaml.safe_load(case.files["01-intake.yaml"])
        assert form_problems(FACTORY.form("01-intake"), intake) == []
        assert intake["type"] == "new_product"


def plain_review(prd: str) -> str:
    """A review that finds nothing: every requirement is in, and every row is true."""
    scope = [f"| {item.name} | in | Wanted |" for item in requirements(prd)]
    words = [row[0] for row in table_rows(part(prd, "Kind of product") or "")]
    rows = table_rows(part(prd, "Standard") or "")
    points = [number for row in rows for number in POINT.findall(row[0])]
    true = [f"| {name} | yes | Checked |" for name in (*words, *points)]
    return "\n".join(
        [
            "# Review\n\n## Issues\nNone\n\n## Scope\n",
            "| Requirement | Scope | Why |\n| --- | --- | --- |",
            *scope,
            "\n## Standard\n\n| Row | True | Why |\n| --- | --- | --- |",
            *true,
            "",
        ]
    )


@pytest.mark.parametrize("name", list(GAPS))
def test_no_program_sees_a_gap_in_these_documents(tmp_path: Path, name: str) -> None:
    (case,) = load_cases(FACTORY, AGENT_3, "standard").only(name).cases
    for file, text in case.files.items():
        (tmp_path / file).write_text(text, encoding="utf-8")
    brief = "## Goal\nx\n\n## Decisions\n- x\n"
    (tmp_path / "02-brief.md").write_text(brief, encoding="utf-8")
    # Agent 2's own checks pass: what is planted here is left for the reviewer.
    analyst = load_checks(FACTORY, "product-analyst")
    assert analyst is not None
    given = CheckInput({"status": "done"}, tmp_path, (), person_answered=False)
    assert {finding.kind for finding in analyst.check(given)} == {"note"}
    # And agent 3's checks take a review that says "yes" to every row: they ask that
    # each word and point is judged, not how.
    review = plain_review(case.files["02-prd.md"])
    (tmp_path / "03-spec-review.md").write_text(review, encoding="utf-8")
    critic = load_checks(FACTORY, AGENT_3)
    assert critic is not None
    form = {**FORM, "verdict": "pass", "issues": [], "summary": "Nothing."}
    given = CheckInput(form, tmp_path, (), person_answered=False)
    assert [finding.text for finding in critic.check(given)] == []
    # Without the third table they send it back.
    (tmp_path / "03-spec-review.md").write_text(
        review.split("\n## Standard")[0], encoding="utf-8"
    )
    assert 'needs a table under "## Standard"' in critic.check(given)[0].text


def test_a_fault_must_fit_its_document_once(tmp_path: Path) -> None:
    home = tmp_path / "tests" / AGENT_3
    (home / "common" / "one").mkdir(parents=True)
    (home / "common" / "one" / "02-prd.md").write_text("Yes. Yes.", encoding="utf-8")
    change = {"old": "Yes", "new": "No"}
    planted = [{"fault": "It says no", "changes": [change]}]
    case = {"id": "one", "base": "one", "planted": planted}
    raw = {"ready_when": {}, "document": "02-prd.md", "cases": [case]}
    (home / "cases.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    factory = replace(FACTORY, home=tmp_path)
    with pytest.raises(ConfigError, match="must have this once: 'Yes'"):
        load_cases(factory, AGENT_3)
    change["old"] = "Yes. Yes"
    (home / "cases.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    (loaded,) = load_cases(factory, AGENT_3).cases
    assert loaded.files["02-prd.md"] == "No."
    assert loaded.right["known"] == ["It says no"]
