"""Lessons: what people say is kept, and counts only once it is approved."""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import RAVI, RUN, Bench

from factory.commands import Command, carry_out, read_command
from factory.errors import NotAllowedError, RecordError
from factory.lessons import MOST_PER_AGENT, LessonBook, for_agent


def note(book: LessonBook, said: str = "Use our date format.", **other: str) -> str:
    values = {"agent": "builder", "app": "queue", "by": "me", "run_id": "0001-x"}
    values |= other
    return book.add(
        agent=values["agent"],
        app=values["app"],
        kind="avoid",
        said=said,
        by=values["by"],
        at="2026-12-23T10:00:00+00:00",
        run_id=values["run_id"],
    ).id


def test_an_agent_reads_only_approved_lessons_of_its_app(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first = note(book)
    assert for_agent(book.all(), "builder", "queue") == ""
    book.approve(first, "me")
    assert "L1: Use our date format." in for_agent(book.all(), "builder", "queue")
    assert for_agent(book.all(), "builder", "other") == ""
    assert for_agent(book.all(), "verifier", "queue") == ""
    book.approve(first, "me", "Write dates as 23 Dec 2026.", everywhere=True)
    assert "23 Dec 2026" in for_agent(book.all(), "builder", "other")
    book.reject(first, "me")
    assert for_agent(book.all(), "builder", "queue") == ""


def test_the_same_words_are_noted_once(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    assert note(book) == note(book, "Use our  date format.")
    assert len(book.all()) == 1


def test_a_clearer_wording_counts_only_while_nobody_decided(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first = note(book)
    book.reword(first, "Write every date like 23 Dec 2026.")
    assert book.get("l1").text == "Write every date like 23 Dec 2026."
    assert book.get(first).said == "Use our date format."
    book.approve(first, "me")
    book.reword(first, "Something else")
    assert book.get(first).text == "Write every date like 23 Dec 2026."


def test_too_many_lessons_for_one_agent_are_refused(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    for number in range(MOST_PER_AGENT):
        book.approve(note(book, f"Rule {number}"), "me")
    with pytest.raises(NotAllowedError, match="already has"):
        book.approve(note(book, "One more"), "me")


def test_a_damaged_list_is_refused(tmp_path: Path) -> None:
    (tmp_path / "lessons.json").write_text("[]", encoding="utf-8")
    with pytest.raises(RecordError):
        LessonBook(tmp_path).all()


def command(bench: Bench, line: str, by: str = RAVI) -> str:
    found = read_command(line)
    assert isinstance(found, Command)
    return carry_out(bench.people, RUN, by, found)


def test_a_correction_becomes_a_lesson_that_the_next_run_reads(bench: Bench) -> None:
    better = "Offer a filter wherever a list can grow long."
    bench.play({"product-analyst": [{}, {"note": {"lesson": better}}]})
    bench.start()
    bench.go()
    said = command(bench, "/send-back gate-1 Add a parking filter.")
    assert "lesson L1" in said
    bench.go()
    assert (
        "lesson` on the hand-over form" in bench.last_seen("product-analyst")["prompt"]
    )
    lesson = bench.people.lessons.get("L1")
    assert (lesson.status, lesson.text) == ("waiting", better)
    assert lesson.said == "Add a parking filter."
    told = "lessons/product-analyst.md"
    assert told not in bench.last_seen("product-analyst")["files"]

    command(bench, "/lesson approve L1")
    bench.start("0002-next")
    bench.go("0002-next")
    seen = bench.last_seen("product-analyst")
    assert told in seen["files"]
    assert f"{told} holds what people taught us" in seen["prompt"]
    folder = bench.records.folder("0002-next")
    assert better in (folder / told).read_text(encoding="utf-8")


def test_an_answer_becomes_a_lesson_about_the_named_questions(bench: Bench) -> None:
    ask = [
        {"question": "Who sees the list?", "suggested": "Staff"},
        {"question": "Send a text message?", "suggested": "Yes"},
    ]
    asking = {"status": "needs_answer", "summary": "Two points.", "questions": ask}
    bench.play({"product-analyst": [{"answer": asking}]})
    bench.start()
    bench.go()
    command(bench, "/answer 2: never, messages cost money")
    said = bench.people.lessons.get("L1").said
    assert "Send a text message?" in said and "Who sees the list?" not in said
    bench.go()
    prompt = bench.last_seen("product-analyst")["prompt"]
    assert "<correction>\nAsked: 2. Send a text message?" in prompt


def test_praise_and_faults_change_nothing_in_the_run(bench: Bench) -> None:
    bench.start()
    bench.go()
    before = bench.state().step.name
    command(bench, "/good product-analyst: the examples were clear")
    command(bench, "/wrong intake-router: it was a small fix")
    assert bench.state().step.name == before and bench.state().learning == []
    kinds = [(x.agent, x.kind, x.app) for x in bench.people.lessons.all()]
    assert kinds[0][:2] == ("product-analyst", "keep")
    assert kinds[1] == ("intake-router", "avoid", None)


def test_the_wording_of_an_approval_and_all_apps(bench: Bench) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: too long")
    command(bench, "/lesson approve L1 --all Keep each requirement to one sentence.")
    lesson = bench.people.lessons.get("L1")
    assert lesson.app is None
    assert lesson.text == "Keep each requirement to one sentence."


@pytest.mark.parametrize(
    "line",
    ["/lesson approve L1", "/lesson reject L1", "/wrong product-analyst: bad"],
)
def test_a_stranger_teaches_nothing(bench: Bench, line: str) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: too long")
    with pytest.raises(NotAllowedError):
        command(bench, line, "stranger")
    assert [x.status for x in bench.people.lessons.all()] == ["waiting"]


def test_what_a_checking_agent_finds_is_proposed(bench: Bench) -> None:
    fault = {"where": "REQ-1", "what": "no empty state"}
    verdict = {
        "status": "done",
        "summary": "A fault.",
        "verdict": "fix",
        "issues": [fault],
    }
    bench.play({"spec-critic": [{"answer": verdict}]})
    bench.start()
    bench.go()
    lesson = bench.people.lessons.get("L1")
    assert (lesson.agent, lesson.by) == ("product-analyst", "spec-critic")
    assert lesson.status == "waiting" and "no empty state" in lesson.said
