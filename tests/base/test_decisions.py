"""A design's open decisions are asked, and the documents follow the answer."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from conftest import RAVI, Bench
from papers_example import DECIDED, full_set
from test_papers import DESIGN
from test_people import say

from factory import asking, decisions
from factory.checks import CheckInput, Finding, load_checks
from factory.config import load_factory
from factory.decisions import NOT_YET, Decision, Said
from factory.messages import numbered
from factory.papers import read_design, standard
from factory.state import RunState
from factory.stepfolder import StepFolder

HOME = Path(__file__).parents[2]
WRITER = "design-writer"
SOLUTION, _, _, SECURITY = (one.file for one in standard())
SERVER = Decision(
    "D3",
    "Is one server with a nightly copy enough?",
    "After a lost database, a day is gone (R3)",
    "Yes for the start (adr/2)",
    "Client's management",
    "End of M3",
)
HISTORY = Decision("D5", "Shall resets be kept for good", "Nobody can look back", "")
# The one decision of the example documents, as a person is asked it.
ASKED = (
    "Decision Item 1: 1 of it. Why it matters: 2 of it. Who decides: 4 of it. "
    f"Needed by: 5 of it. (suggested: 3 of it)\n   - Choose one: {NOT_YET}"
)
WRITTEN_DOWN = f"Written down as your decision Item 1: {DECIDED}"
STILL_OPEN = (
    "Not decided yet (Item 1): 1 of it Until then the design follows the "
    "suggestion: 3 of it"
)


def entry(questions: list[str], answer: str) -> str:
    """One entry of the answers file, as the factory writes it."""
    asked = numbered(questions)
    return f"## 2027-03-14T10:00:00+05:30, ravi\n\n{asked}\n\nAnswer: {answer}\n\n"


def test_a_decision_is_asked_with_its_suggestion_and_can_be_left_open() -> None:
    (read,) = asking.read(numbered([decisions.question(SERVER)]))
    # The decision comes first, so that a screen can show it in large letters.
    assert read.question == (
        "Decision D3: Is one server with a nightly copy enough? Why it matters: "
        "After a lost database, a day is gone (R3). Who decides: Client's "
        "management. Needed by: End of M3."
    )
    assert read.suggested == "Yes for the start (adr/2)"
    assert read.choices == (NOT_YET,)
    (bare,) = asking.read(numbered([decisions.question(HISTORY)]))
    assert bare.question == (
        "Decision D5: Shall resets be kept for good. Why it matters: Nobody can "
        "look back."
    )
    assert (bare.suggested, bare.choices) == ("", (NOT_YET,))
    assert decisions.asked([decisions.question(SERVER), "Which app?"]) == {"D3"}


@pytest.mark.parametrize(
    ("answer", "server", "history"),
    [
        # The second decision has no suggestion, so nothing is decided about it.
        ("Use your suggested answers.", Said("suggested"), Said("open")),
        # The screens send only what differs from the suggestion.
        (f"2: My choice: {NOT_YET}", Said("suggested"), Said("open")),
        (
            "1: No, a managed database now.",
            Said("own", "No, a managed database now."),
            Said("open"),
        ),
        # On GitHub, several answers stand in one line.
        (
            "1: ok. 2: keep them 12 months",
            Said("suggested"),
            Said("own", "keep them 12 months"),
        ),
        (
            "1: Take your suggestion.\n2: at 10:30 each night, 3:1",
            Said("suggested"),
            Said("own", "at 10:30 each night, 3:1"),
        ),
        ("1: yes for the start (ADR/2).", Said("suggested"), Said("open")),
        # Nobody can tell which part of this means which decision.
        ("Take the database, and the rest as you say", Said("unread"), Said("unread")),
        ("1: ok 7: and this one?", Said("unread"), Said("unread")),
    ],
)
def test_the_answer_is_read_for_each_decision(
    answer: str, server: Said, history: Said
) -> None:
    asked = [decisions.question(SERVER), decisions.question(HISTORY)]
    text = entry(["Who may sign in? (suggested: everyone)"], "1: staff") + entry(
        asked, answer
    )
    assert decisions.said(text) == {"D3": server, "D5": history}


def test_a_later_answer_counts_and_the_writer_is_told_each_one() -> None:
    asked = [decisions.question(SERVER), decisions.question(HISTORY)]
    text = entry(asked, f"1: My choice: {NOT_YET}") + entry(asked[:1], "1: two servers")
    assert decisions.said(text) == {
        "D3": Said("own", "two servers"),
        "D5": Said("open"),
    }
    first, *lines = decisions.told(text)
    assert 'Follow "When a person has decided"' in first
    assert lines == [
        "- Decision D3: they answered in their own words: two servers",
        "- Decision D5: not decided yet. It stays open.",
    ]
    assert decisions.told(entry(["Who may sign in?"], "staff")) == []
    unread = decisions.told(entry(asked[1:], "as long as the law asks"))
    assert "- Decision D5: the answer is in their own words" in unread[1]


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A design with a full set of documents, whose one decision is made."""
    for name, text in DESIGN.items():
        _write(tmp_path, name, text)
    for name, text in full_set(read_design(tmp_path)).items():
        _write(tmp_path, name, text)
    return tmp_path


def _write(folder: Path, name: str, text: str) -> None:
    (folder / name).parent.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")


def _change(folder: Path, name: str, old: str, new: str) -> None:
    text = (folder / name).read_text(encoding="utf-8")
    assert old in text
    _write(folder, name, text.replace(old, new))


def _open(folder: Path, *names: str) -> None:
    for name in names or (SOLUTION, SECURITY):
        _change(folder, name, DECIDED, "Open")


def _check(folder: Path, *asked: str) -> list[Finding]:
    checks = load_checks(load_factory(HOME), WRITER)
    assert checks is not None
    answer = {"status": "done", "summary": "Written."}
    return checks.check(CheckInput(answer, folder, (), False, asked=asked))


def test_the_documents_say_which_decisions_are_open(folder: Path) -> None:
    assert decisions.open_in(folder) == []
    assert decisions.decided_in(folder) == {"Item 1": DECIDED}
    _open(folder)
    # Two documents list it, and it is one decision.
    (one,) = decisions.open_in(folder)
    assert (one.number, one.decision, one.suggestion) == (
        "Item 1",
        "1 of it",
        "3 of it",
    )
    assert decisions.decided_in(folder) == {}


def test_documents_from_before_have_no_state_and_their_decisions_are_open(
    folder: Path,
) -> None:
    for name in (SOLUTION, SECURITY):
        _change(folder, name, "| Needed by | State |", "| Needed by |")
        _change(
            folder,
            name,
            "| --- | --- | --- | --- | --- | --- | --- |\n| Item 1",
            "| --- | --- | --- | --- | --- | --- |\n| Item 1",
        )
        _change(folder, name, f"| 5 of it | {DECIDED} |", "| 5 of it |")
    assert [one.number for one in decisions.open_in(folder)] == ["Item 1"]


def test_an_open_decision_is_asked_once_and_then_stays_on_the_list(
    folder: Path,
) -> None:
    _open(folder)
    assert _check(folder) == [Finding("ask", ASKED)]
    assert _check(folder, ASKED) == [Finding("left", STILL_OPEN)]
    # At a later step nothing was asked yet, and the answer is known all the same.
    _write(folder, decisions.ANSWERS, entry([ASKED], f"1: My choice: {NOT_YET}"))
    assert _check(folder) == [Finding("left", STILL_OPEN)]


def test_a_decision_left_open_is_not_made_by_the_writer(folder: Path) -> None:
    _write(folder, decisions.ANSWERS, entry([ASKED], f"1: My choice: {NOT_YET}"))
    (back,) = _check(folder, ASKED)
    assert back.kind == "fix"
    assert back.text.startswith("Decision Item 1: a person left it open. Its row stays")
    # Later on, a comment of theirs may have settled it. They see how it was read.
    assert _check(folder) == [Finding("note", WRITTEN_DOWN)]


def test_a_person_sees_how_their_own_words_were_written_down(folder: Path) -> None:
    _write(folder, decisions.ANSWERS, entry([ASKED], "1: only with two servers"))
    assert _check(folder, ASKED) == [Finding("note", WRITTEN_DOWN)]
    # Once is enough: the next time the documents say it already.
    checks = load_checks(load_factory(HOME), WRITER)
    assert checks is not None
    answer = {"status": "done", "summary": "Written."}
    again = CheckInput(answer, folder, (), False, asked=(ASKED,), earlier=folder)
    assert checks.check(again) == []


def test_what_a_person_decided_has_to_be_in_the_documents(folder: Path) -> None:
    _write(folder, decisions.ANSWERS, entry([ASKED], "Use your suggested answers."))
    assert _check(folder, ASKED) == []
    # One document still lists it as open.
    _open(folder, SECURITY)
    (back,) = _check(folder, ASKED)
    assert back.kind == "fix"
    assert back.text.startswith(
        "Decision Item 1: a person decided it as you suggested. Its cell under "
        '"State" says "Decided on", the day of the answer'
    )


def test_a_chapter_that_was_thin_before_the_answer_does_not_go_back_again(
    folder: Path, tmp_path: Path
) -> None:
    _change(folder, SOLUTION, "### Part 4\n", "")
    run = tmp_path / "run"
    for path in folder.rglob("*.md"):
        if run not in path.parents:
            name = path.relative_to(folder).as_posix()
            _write(run, name, path.read_text(encoding="utf-8"))
    checks = load_checks(load_factory(HOME), WRITER)
    assert checks is not None
    answer = {"status": "done", "summary": "Written."}
    given = CheckInput(answer, folder, (), False, earlier=run)
    assert {one.kind for one in checks.check(given)} == {"left"}
    # What the writer makes thin now does go back.
    _change(folder, SOLUTION, "### Part 3\n", "")
    assert {one.kind for one in checks.check(given)} == {"fix"}


def test_the_documents_do_not_claim_who_decided(folder: Path) -> None:
    claim = "Decided on 1 March 2027 by the person who knows the law: as suggested"
    for name in (SOLUTION, SECURITY):
        _change(folder, name, DECIDED, claim)
    (found,) = _check(folder)
    assert found.kind == "fix"
    assert f'"{claim}" names who decided it, and nobody told you that' in found.text


def test_two_documents_cannot_differ_about_a_decision(folder: Path) -> None:
    _open(folder, SECURITY)
    (back,) = _check(folder)
    assert back.kind == "fix"
    assert "decided in one document and open in another" in back.text


def test_a_decision_that_was_answered_cannot_disappear(folder: Path) -> None:
    for name in (SOLUTION, SECURITY):
        _change(folder, name, "| Item 1 | 1 of it |", "| Item 9 | 1 of it |")
    for answer, says in (
        ("Use your suggested answers.", "a person decided it as you suggested"),
        (f"1: My choice: {NOT_YET}", "a person left it open. Its row stays"),
        ("1: only with two servers", 'a person answered "only with two servers"'),
    ):
        _write(folder, decisions.ANSWERS, entry([ASKED], answer))
        (back,) = _check(folder, ASKED)
        assert (back.kind, says in back.text) == ("fix", True)
    # What a program can't read is left to the writer.
    _write(folder, decisions.ANSWERS, entry([ASKED], "do what is usual"))
    assert "fix" not in {one.kind for one in _check(folder, ASKED)}


def test_an_answer_that_the_design_cannot_carry_is_shown_with_the_open_point(
    folder: Path,
) -> None:
    _open(folder)
    _write(folder, decisions.ANSWERS, entry([ASKED], "1: only with two servers"))
    assert _check(folder, ASKED) == [
        Finding("left", f'{STILL_OPEN} You answered: "only with two servers".')
    ]


def to_the_writer(bench: Bench, moves: list[dict[str, Any]]) -> str:
    """Play a run until its Design Writer has handed over. Returns what it waits for."""
    bench.play({WRITER: moves}, type="document", changes=["data_model"])
    bench.start()
    while bench.go().step.name != "gate-1":
        pass
    bench.approve("gate-1")
    state = bench.go()
    assert state.step.name == WRITER and state.waiting
    assert state.waiting.kind == "answer"
    return state.waiting.note


def test_a_person_decides_before_the_gate_and_the_writer_hears_it(bench: Bench) -> None:
    note = to_the_writer(bench, [{"open": True}, {}])
    assert note == f"1. {ASKED}"
    assert StepFolder(bench.step).order().readings == 0
    say(bench, RAVI, "/answer ok")
    state = bench.go()
    assert state.step.name == "gate-2"
    prompt = bench.last_seen(WRITER)["prompt"]
    assert "- Decision Item 1: decided, as you suggested." in prompt
    # A few places change, so one more reading is enough.
    assert StepFolder(bench.step).order().readings == 1
    assert state.left_over == []
    # It was theirs to decide, so there is nothing that the writer should have known.
    assert bench.people.lessons.all() == []


def test_a_bare_yes_to_one_decision_is_not_a_yes_to_the_suggestion(
    bench: Bench,
) -> None:
    """The suggestion may be "No", and then "yes" means the opposite of it."""
    to_the_writer(bench, [{"open": True}, {}])
    say(bench, RAVI, "/answer yes")
    state = bench.go()
    prompt = bench.last_seen(WRITER)["prompt"]
    assert "- Decision Item 1: the answer is in their own words" in prompt
    assert WRITTEN_DOWN in state.notes
    assert bench.people.lessons.all() == []
    two = numbered([ASKED, decisions.question(SERVER)])
    assert not decisions.is_plain_yes(two, "yes")
    assert not decisions.is_plain_yes("1. Which app is this about?", "yes")


def test_a_decision_left_open_goes_along_to_every_later_gate(bench: Bench) -> None:
    to_the_writer(bench, [{"open": True}, {"open": True}])
    say(bench, RAVI, f"/answer 1: My choice: {NOT_YET}")
    state = bench.go()
    # Nobody is asked twice.
    assert state.step.name == "gate-2"
    assert "- Decision Item 1: not decided yet. It stays open." in (
        bench.last_seen(WRITER)["prompt"]
    )
    assert state.left_over == [STILL_OPEN]
    bench.approve("gate-2")
    assert bench.go().left_over == [STILL_OPEN]


def test_a_writer_that_ignores_the_answer_gets_its_documents_back(bench: Bench) -> None:
    to_the_writer(bench, [{"open": True}, {"open": True}, {}])
    say(bench, RAVI, "/answer ok")
    said = bench.one_step()
    assert "Decision Item 1: a person decided it as you suggested." in said
    assert bench.go().step.name == "gate-2"


def to_the_first_merge(bench: Bench) -> int:
    """Play a change with a design up to its first merge.

    Returns how many sessions the writer of the documents had.
    """
    bench.play({}, type="migration")
    bench.start()
    for gate in ("gate-1", "gate-2"):
        bench.go()
        bench.approve(gate)
    assert bench.go().step.name == "gate-3"
    return _sessions(bench)


def _sessions(bench: Bench) -> int:
    return len([one for one in bench.seen() if one["agent"] == WRITER])


def to_the_last_gate(bench: Bench) -> RunState:
    for _ in range(2):
        assert bench.go().step.name == "gate-3"
        bench.approve("gate-3")
    return bench.go()


def test_what_a_person_says_during_the_build_reaches_the_documents(
    bench: Bench,
) -> None:
    before = to_the_first_merge(bench)
    say(bench, RAVI, "/send-back gate-3 The newest booking comes first in the list.")
    state = to_the_last_gate(bench)
    assert state.step.name == "gate-4"
    # One more step of the writer, and only one.
    assert _sessions(bench) == before + 1
    assert [step.name for step in state.route].count(WRITER) == 2
    assert state.route[state.position - 1].name == WRITER
    prompt = bench.last_seen(WRITER)["prompt"]
    assert 'Follow "When a person says more later" in your instructions.' in prompt
    assert "- comments/gate-3-1.md" in prompt
    assert StepFolder(bench.step).order().readings == 1
    assert "the design documents follow what was said" in [e.what for e in state.log]
    bench.approve("gate-4")
    assert bench.go().status == "done"


def test_a_decision_left_open_is_settled_by_a_later_comment(bench: Bench) -> None:
    moves = {WRITER: [{"open": True}, {"open": True}, {}]}
    bench.play(moves, type="migration")
    bench.start()
    bench.go()
    bench.approve("gate-1")
    bench.go()
    say(bench, RAVI, f"/answer 1: My choice: {NOT_YET}")
    assert bench.go().left_over == [STILL_OPEN]
    bench.approve("gate-2")
    assert bench.go().step.name == "gate-3"
    say(bench, RAVI, "/send-back gate-3 We take one server, as you suggest.")
    state = to_the_last_gate(bench)
    # Nobody was asked again, and the point has left the list.
    assert state.step.name == "gate-4"
    assert state.left_over == []
    assert WRITTEN_DOWN in state.notes


def test_a_decision_still_open_before_the_release_is_on_the_list_once(
    bench: Bench,
) -> None:
    bench.play({WRITER: [{"open": True}] * 3}, type="migration")
    bench.start()
    bench.go()
    bench.approve("gate-1")
    bench.go()
    say(bench, RAVI, f"/answer 1: My choice: {NOT_YET}")
    bench.go()
    bench.approve("gate-2")
    bench.go()
    say(bench, RAVI, "/send-back gate-3 The newest booking comes first in the list.")
    state = to_the_last_gate(bench)
    assert state.step.name == "gate-4"
    assert state.left_over == [STILL_OPEN]


def test_without_a_word_from_a_person_the_documents_are_left_alone(
    bench: Bench,
) -> None:
    before = to_the_first_merge(bench)
    state = to_the_last_gate(bench)
    assert state.step.name == "gate-4"
    assert _sessions(bench) == before
    assert [step.name for step in state.route].count(WRITER) == 1


def test_what_was_said_at_the_last_gate_counts_too(bench: Bench) -> None:
    before = to_the_first_merge(bench)
    assert to_the_last_gate(bench).step.name == "gate-4"
    say(bench, RAVI, "/send-back gate-4 Release it on a Sunday morning.")
    state = bench.go()
    assert state.step.name == "gate-4"
    assert _sessions(bench) == before + 1
    # The release engineer got its comment, and the writer came after it.
    agents = [one["agent"] for one in bench.seen()]
    assert agents.index(WRITER, agents.index("release-engineer")) > 0
    assert "- comments/gate-4-1.md" in bench.last_seen(WRITER)["prompt"]


def test_the_gate_names_the_chapters_that_changed(folder: Path, tmp_path: Path) -> None:
    earlier = tmp_path / "earlier"
    for name in (SOLUTION, SECURITY):
        _write(earlier, name, (folder / name).read_text(encoding="utf-8"))
    _change(folder, SOLUTION, "### Part 1\n", "### Part 1\n\nThe newest comes first.\n")
    checks = load_checks(load_factory(HOME), WRITER)
    assert checks is not None
    answer = {"status": "done", "summary": "Written."}
    given = CheckInput(answer, folder, (), False, earlier=earlier, passed_before=True)
    (note,) = checks.check(given)
    assert note.kind == "note"
    assert note.text.startswith('Changed in the design documents: Solution design: "')
    assert "Data protection" not in note.text
    # Before a gate has shown them, nobody knows the version from before.
    assert checks.check(replace(given, passed_before=False)) == []
    # A change that goes through the whole document is counted, not listed.
    text = (folder / SOLUTION).read_text(encoding="utf-8")
    everywhere = text.replace("This chapter says", "Now this chapter says")
    _write(folder, SOLUTION, everywhere)
    (note,) = checks.check(given)
    assert note.text.count('"') == 2 * 4
    assert note.text.endswith("more chapters.")
    # The first time there is nothing to compare with.
    first = CheckInput(answer, folder, (), False, earlier=tmp_path / "none")
    assert not [one for one in checks.check(first) if "Changed" in one.text]


def test_only_words_after_the_documents_count(tmp_path: Path) -> None:
    _write(tmp_path, decisions.ANSWERS, entry(["Who may sign in?"], "staff"))
    comment = "From ravi to the Builder, 2027-03-15T09:00:00+05:30\n\nNewest first.\n"
    _write(tmp_path, "comments/gate-3-1.md", comment)
    _write(tmp_path, "comments/again-2.md", "Somebody wrote this by hand.\n")
    assert decisions.said_since(tmp_path, "2027-03-14T09:00:00+05:30") == [
        "00-answers.md, the entry of 2027-03-14T10:00:00+05:30",
        "comments/gate-3-1.md",
    ]
    assert decisions.said_since(tmp_path, "2027-03-14T12:00:00+05:30") == [
        "comments/gate-3-1.md"
    ]
    # A person who only ticks off their errands says nothing about the design.
    errand = f"{decisions.ERRAND}, then say so: Order the domain."
    form = {"question": errand, "choices": ["It is done", "Not done yet"]}
    for answer, counts in (
        ("1: My choice: It is done", False),
        ("Use your suggested answers.", False),
        ("1: We use the hospital's own domain.", True),
        ("All done, but with another domain.", True),
    ):
        _write(tmp_path, decisions.ANSWERS, entry([asking.line(form)], answer))
        found = decisions.said_since(tmp_path, "2027-03-14T09:00:00+05:30")
        assert (len(found) == 2) is counts
    _write(tmp_path, decisions.ANSWERS, entry(["Who may sign in?"], "staff"))
    # The same moment in another time zone is not later.
    assert decisions.said_since(tmp_path, "2027-03-15T03:30:00+00:00") == []
    assert decisions.told_later([]) == []
