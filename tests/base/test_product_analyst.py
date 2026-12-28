"""Agent 2's fixed checks, and its test requests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import REPO

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import form_problems, load_factory
from factory.documents import said

FACTORY = load_factory(REPO)
AGENT_2 = "product-analyst"
REQUEST = "Let members cancel a class.\nThey can do that **until 2 hours** before it."
ANSWERS = """## 2026-12-22T09:00:00+00:00, ravi

1. Who is told? (suggested: the trainer)
2. When does it end? (suggested: a day before, at noon)

Answer: 1: Yes, the trainer. 2: 2 hours before.
"""
QUESTIONS = [{"question": "Who is told?", "suggested": "the trainer"}]
BRIEF = """# Cancel a class

## Goal
Members can cancel a class.

## Questions
1. Who is told? (suggested: the trainer)
"""
DECIDED = """# Cancel a class

## Goal
Members can cancel a class.

## Decisions
- The trainer is told.
"""
PRD = """# Cancel a class

## Goal
Members can cancel a class.

## Users
- Member: cancels a class.

## Requirements

### REQ-1: Cancel a class
A member can cancel a class until 2 hours before it.
- Source: 00-request.md, "until 2 hours before it"
- Screen: yes
- REQ-1.a: Given a class in 3 hours, when the member cancels it, then it's gone.
- REQ-1.b: Given a class in 1 hour, when the member cancels it, then it stays,
  and the page says why.

### REQ-2: Tell the trainer
The trainer gets a message about it.
- Source: 00-answers.md, "Yes, the trainer"
- Screen: no
- REQ-2.a: Given a class, when a member cancels it, then the trainer gets an email.
- REQ-2.b: Given the same class, when it's cancelled twice, then one email is sent.

## Out of scope
- Money back.

## Later
- None
"""


def findings(folder: Path, status: str = "done", **files: str) -> list[str]:
    """What the checks say. Files are named by their role."""
    names = {
        "request": "00-request.md",
        "answers": "00-answers.md",
        "brief": "02-brief.md",
        "prd": "02-prd.md",
    }
    for role, text in files.items():
        (folder / names[role]).write_text(text, encoding="utf-8")
    # An agent wrote this file, so it proves nothing, whatever it says.
    (folder / "01-intake.yaml").write_text(REQUEST, encoding="utf-8")
    checks = load_checks(FACTORY, AGENT_2)
    assert checks is not None
    answer: dict[str, Any] = {"status": status, "summary": "Done."}
    if status == "needs_answer":
        answer["questions"] = QUESTIONS
    found = checks.check(CheckInput(answer, folder, (), person_answered=False))
    return [f"{finding.kind}: {finding.text}" for finding in found]


def test_good_documents_pass(tmp_path: Path) -> None:
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED, "prd": PRD}
    assert findings(tmp_path, **files) == []


def test_the_scope_of_a_module_is_kept_in_the_requirements(tmp_path: Path) -> None:
    asked = REQUEST + "\n\nDone when:\n- A member cancels a class.\n"
    files = {"request": asked, "answers": ANSWERS, "brief": DECIDED}
    said = findings(tmp_path, prd=PRD, **files)
    assert len(said) == 1 and '"## Done when"' in said[0]
    kept = PRD + "\n## Done when\n- A member cancels a class.\n"
    assert findings(tmp_path, prd=kept, **files) == []


def test_good_questions_pass(tmp_path: Path) -> None:
    assert findings(tmp_path, "needs_answer", request=REQUEST, brief=BRIEF) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("## Later\n- None", "", '"## Later"'),
        ("- Money back.", "", '"## Out of scope"'),
        ("REQ-2", "REQ-1", "REQ-1 is used 2 times"),
        ("- Screen: no\n", "", "REQ-2 needs a line"),
        ('"until 2 hours before it"', '"until 3 hours before it"', "Copy the words"),
        ("00-request.md", "01-intake.yaml", "isn't a file that a requirement"),
        ("00-request.md", "contract.md", "isn't a file that a requirement"),
        ('- Source: 00-answers.md, "Yes, the trainer"\n', "", "REQ-2 needs a line"),
        ("then it's gone", "and it's gone", "REQ-1.a must say"),
        ("- REQ-2.b", "- REQ-1.c", "REQ-1.c stands under REQ-2"),
        ("gets a message about it", "soon gets a message", 'says "soon"'),
        ("then one email is sent", "then it works quickly", 'says "quickly"'),
        ('"Yes, the trainer"', '"a day before"', "is from your own suggestion"),
    ],
)
def test_each_rule_for_requirements(
    tmp_path: Path, old: str, new: str, problem: str
) -> None:
    assert old in PRD
    changed = PRD.replace(old, new)
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED, "prd": changed}
    assert problem in "\n".join(findings(tmp_path, **files))


def test_a_missing_rule_goes_to_a_person(tmp_path: Path) -> None:
    prd = PRD.replace("- Screen: no", "- Suggested: only the first one\n- Screen: no")
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED, "prd": prd}
    assert findings(tmp_path, **files) == [
        "note: REQ-2, Tell the trainer: only the first one"
    ]


@pytest.mark.parametrize(
    ("answer", "replaced"),
    [
        ("Use your suggested answers.", False),
        ("1: Yes.", False),
        ("1: Nobody.", False),
        ("1. Yes. 2. ok", False),
        ("1: Yes.\n2: Yes, but at 10.", False),
        ("2: Take your suggestion.", False),
        ("Nobody, thanks", False),
        ("2: Never.", True),
        ("1: Yes. 2: until 2 hours before", True),
        ("1) Yes\n2) No limit", True),
    ],
)
def test_an_own_answer_replaces_the_suggestion(
    tmp_path: Path, answer: str, replaced: bool
) -> None:
    prd = PRD.replace('"Yes, the trainer"', '"a day before ... noon"')
    answers = ANSWERS.replace("1: Yes, the trainer. 2: 2 hours before.", answer)
    files = {"request": REQUEST, "answers": answers, "brief": DECIDED, "prd": prd}
    found = findings(tmp_path, **files)
    assert ["is from your own suggestion" in text for text in found] == [
        True
    ] * replaced


def test_one_question_needs_no_number(tmp_path: Path) -> None:
    prd = PRD.replace('"Yes, the trainer"', '"the trainer"')
    answers = ANSWERS.replace(
        "2. When does it end? (suggested: a day before, at noon)", ""
    )
    for answer, count in (("Nobody", 1), ("ok", 0)):
        text = answers.replace("1: Yes, the trainer. 2: 2 hours before.", answer)
        files = {"request": REQUEST, "answers": text, "brief": DECIDED, "prd": prd}
        assert len(findings(tmp_path, **files)) == count


def test_every_answer_counts_when_there_are_more(tmp_path: Path) -> None:
    second = "## 2026-12-22T10:00:00+00:00, ravi\n\n1. Sure?\n\nAnswer: Very sure."
    prd = PRD.replace('"Yes, the trainer"', '"Very sure"')
    files = {"request": REQUEST, "answers": f"{ANSWERS}\n{second}"}
    assert findings(tmp_path, **files, brief=DECIDED, prd=prd) == []


def test_one_check_is_not_enough(tmp_path: Path) -> None:
    lines = [line for line in PRD.splitlines() if not line.startswith("- REQ-2.b")]
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED}
    found = findings(tmp_path, **files, prd="\n".join(lines))
    assert found == ["fix: REQ-2 needs at least two checks, such as REQ-2.a."]


@pytest.mark.parametrize(
    "words", ["as many as they want", "as soon as it's free", "how many are left"]
)
def test_words_that_only_look_vague_are_fine(tmp_path: Path, words: str) -> None:
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED}
    prd = PRD.replace("gets a message about it", f"gets a message: {words}")
    assert findings(tmp_path, **files, prd=prd) == []


def test_a_number_makes_a_vague_word_clear(tmp_path: Path) -> None:
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED}
    clear = PRD.replace("gets a message about it", "soon gets it, within 5 minutes")
    assert findings(tmp_path, **files, prd=clear) == []


@pytest.mark.parametrize(
    ("status", "files", "problem"),
    [
        ("needs_answer", {}, "02-brief.md is missing"),
        ("needs_answer", {"brief": DECIDED}, "lists 0 questions, and your form"),
        ("needs_answer", {"brief": BRIEF.replace("## Goal", "")}, 'no "## Goal"'),
        ("needs_answer", {"brief": BRIEF + "word " * 600}, "must fit on one page"),
        ("done", {"brief": BRIEF, "prd": PRD}, "can't have open questions"),
        ("done", {"brief": "## Goal\nx", "prd": PRD}, 'under "## Decisions"'),
        ("done", {"brief": DECIDED}, "02-prd.md is missing"),
    ],
)
def test_each_rule_for_the_brief(
    tmp_path: Path, status: str, files: dict[str, str], problem: str
) -> None:
    found = findings(tmp_path, status, request=REQUEST, answers=ANSWERS, **files)
    assert problem in "\n".join(found)


def test_the_words_of_a_person_may_be_vague(tmp_path: Path) -> None:
    request = "Members need a fast way to cancel."
    prd = PRD.replace('until 2 hours before it"', 'a fast way to cancel"')
    files = {"request": request, "answers": ANSWERS, "brief": DECIDED, "prd": prd}
    assert findings(tmp_path, **files) == []


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ("until 2 hours before it", True),
        ("LET MEMBERS cancel", True),
        ("cancel a class. They can", True),
        ("Let members ... before it", True),
        ("before it ... Let members", False),
        ("until 3 hours", False),
        ("...", False),
        ("", False),
    ],
)
def test_copied_words_are_looked_up(words: str, expected: bool) -> None:
    assert said(words, REQUEST) is expected


def test_curly_quotes_count_as_straight_ones() -> None:
    assert said("it's \u201cdone\u201d", 'It\u2019s "done"')


@pytest.mark.parametrize(("name", "count"), [("cases", 8), ("held-back", 3)])
def test_the_test_requests_are_complete(name: str, count: int) -> None:
    cases = load_cases(FACTORY, AGENT_2, name).cases
    assert len({case.name for case in cases}) == count
    for case in cases:
        intake = yaml.safe_load(case.files["01-intake.yaml"])
        assert form_problems(FACTORY.form("01-intake"), intake) == []
        assert (intake["app"] is None) == ("code-map.md" not in case.files)
        assert case.client
        assert len(case.right["known"]) >= 9
        assert case.right["document"] in FACTORY.agents[AGENT_2].hands_over


def test_the_held_back_requests_are_not_in_the_main_set() -> None:
    main = {case.name for case in load_cases(FACTORY, AGENT_2).cases}
    held_back = {case.name for case in load_cases(FACTORY, AGENT_2, "held-back").cases}
    assert not main & held_back


@pytest.mark.parametrize(
    ("name", "content", "words", "problem"),
    [
        ("sources/S1.md", "Until 2 hours before.", "Until 2 hours before", ""),
        ("sources/S1.md", "Until 3 hours before.", "Until 2 hours before", "isn't in"),
        ("sources/S1.png", "a picture", "A cancel button under each class", ""),
        (
            "sources/S1.md",
            "# The page at https://x.test\n\n2 hours",
            "2 hours",
            "linked",
        ),
        ("sources/S2.md", "Not this one.", "2 hours", "isn't a file"),
        ("sources/notes.md", "2 hours", "2 hours", "isn't a file"),
    ],
)
def test_an_attached_file_can_be_where_a_requirement_comes_from(
    tmp_path: Path, name: str, content: str, words: str, problem: str
) -> None:
    (tmp_path / "sources").mkdir()
    kept = "sources/S1.md" if name == "sources/S2.md" else name
    (tmp_path / kept).write_text(content, encoding="utf-8")
    source = f'- Source: {name}, "{words}"'
    prd = PRD.replace('- Source: 00-request.md, "until 2 hours before it"', source)
    assert source in prd
    files = {"request": REQUEST, "answers": ANSWERS, "brief": DECIDED, "prd": prd}

    found = "\n".join(findings(tmp_path, **files))

    assert problem in found if problem else found == ""
