"""Lessons: what people say is kept, and counts only once it is approved."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from conftest import RAVI, RUN, Bench

from factory.commands import Command, carry_out, read_command
from factory.errors import NotAllowedError, RecordError
from factory.learning import show_examples
from factory.lessons import (
    MOST_PER_AGENT,
    LessonBook,
    broken_checks,
    doubts,
    for_agent,
)
from factory.review import CHOICES, OWN_WORDS

NOW = "2026-12-23T10:00:00+00:00"


def note(
    book: LessonBook,
    said: str = "Use our date format.",
    app: str | None = "queue",
    client: bool = False,
    key: str = "",
) -> str:
    return book.add(
        agent="builder",
        app=app,
        kind="avoid",
        said=said,
        by="me",
        at=NOW,
        run_id="0001-x",
        client=client,
        key=key,
    ).id


def told(book: LessonBook, agent: str, app: str | None, run_id: str = "9-z") -> str:
    return for_agent(book.all(), agent, app, run_id)


def test_an_agent_reads_only_approved_lessons_of_its_app(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first = note(book)
    assert told(book, "builder", "queue") == ""
    book.approve(first, "me", NOW)
    assert "L1: Use our date format." in told(book, "builder", "queue")
    assert told(book, "builder", "other") == ""
    assert told(book, "verifier", "queue") == ""
    book.approve(first, "me", NOW, "Write dates as 23 Dec 2026.", everywhere=True)
    assert "23 Dec 2026" in told(book, "builder", "other")
    book.reject(first, "me", NOW)
    assert told(book, "builder", "queue") == ""


def test_a_new_products_lesson_stays_in_its_run_until_it_is_an_app(
    tmp_path: Path,
) -> None:
    book = LessonBook(tmp_path)
    book.approve(note(book, app=None), "me", NOW)
    assert "L1" in told(book, "builder", None, "0001-x")
    assert told(book, "builder", None, "0002-y") == ""
    assert told(book, "builder", "queue", "0002-y") == ""
    book.claim("0001-x", "queue")
    assert "L1" in told(book, "builder", "queue", "0002-y")
    assert told(book, "builder", "other", "0002-y") == ""


def test_a_clients_words_dont_travel_as_they_are(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first = note(book, "Acme wants blue.", client=True)
    for words in ("", "Acme wants blue."):
        with pytest.raises(NotAllowedError, match="client work"):
            book.approve(first, "me", NOW, words, everywhere=True)
    book.approve(first, "me", NOW)
    book.approve(first, "me", NOW, "Ask for the brand colour.", everywhere=True)
    assert "brand colour" in told(book, "builder", "other")


def test_a_checking_agent_reads_the_makers_lessons(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    book.approve(note(book), "me", NOW)
    text = for_agent(book.all(), "verifier", "queue", "9-z", reviews="builder")
    assert "Check the builder against these" in text and "L1:" in text


def test_the_same_words_are_noted_once_and_counted(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    assert note(book) == note(book, "Use our  date format.")
    assert len(book.all()) == 1 and book.get("L1").repeats == 0
    book.approve("L1", "me", NOW)
    assert note(book) == "L1" and book.get("L1").repeats == 1


def test_a_rejected_finding_of_a_program_is_not_proposed_again(
    tmp_path: Path,
) -> None:
    book = LessonBook(tmp_path)
    first = note(book, "Row 3 has no test.", key="row # has no test.")
    book.reject(first, "me", NOW)
    assert note(book, "Row 9 has no test.", key="row # has no test.") == first
    assert len(book.all()) == 1


def test_a_clearer_wording_counts_only_while_nobody_decided(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first = note(book)
    book.reword(first, "Write every date like 23 Dec 2026.")
    assert book.get("l1").text == "Write every date like 23 Dec 2026."
    assert book.get(first).said == "Use our date format."
    book.approve(first, "me", NOW)
    book.reword(first, "Something else")
    assert book.get(first).text == "Write every date like 23 Dec 2026."


def test_too_many_lessons_for_one_agent_are_refused(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    for number in range(MOST_PER_AGENT):
        book.approve(note(book, f"Rule {number}"), "me", NOW)
    with pytest.raises(NotAllowedError, match="already has"):
        book.approve(note(book, "One more"), "me", NOW)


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
    assert f"{told} holds lessons and known mistakes" in seen["prompt"]
    folder = bench.records.folder("0002-next")
    assert better in (folder / told).read_text(encoding="utf-8")


def test_choices_from_a_review_are_no_lesson(bench: Bench) -> None:
    """They say how this app should be, and not what an agent did wrong."""
    written = Path(__file__).parents[2] / "web/src/features/review/picked.ts"
    for words in (CHOICES, OWN_WORDS):
        assert f'"{words}"' in written.read_text(encoding="utf-8")
    bench.play({})
    bench.start()
    bench.go()
    choices = f"{CHOICES} Everything else stays as it is.\n1. Who can join? My team."
    said = command(bench, f"/send-back gate-1 product-analyst: {choices}")
    assert said.startswith("Sent back to agent 2") and "lesson" not in said
    assert bench.people.lessons.all() == []
    bench.go()
    comment = bench.records.folder(RUN) / "comments/gate-1-1.md"
    assert choices in comment.read_text(encoding="utf-8")


def test_own_words_in_a_review_are_a_lesson(bench: Bench) -> None:
    bench.play({})
    bench.start()
    bench.go()
    choices = (
        f"{CHOICES} Everything else stays as it is.\n1. Who can join? My team.\n"
        f"2. {OWN_WORDS} You forgot people who can't see.\n\nThink of them always."
        "\n\nThis is decided, so don't bring it up again:\n- Who can join? My team"
    )
    said = command(bench, f"/send-back gate-1 product-analyst:\n{choices}")
    assert said.startswith("Sent back to agent 2") and "lesson L1" in said
    lesson = bench.people.lessons.get("L1")
    assert lesson.said == "You forgot people who can't see.\n\nThink of them always."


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
    assert bench.people.lessons.get("L2").everywhere


def test_the_wording_of_an_approval_and_all_apps(bench: Bench) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: too long")
    command(bench, "/lesson approve L1 --all Keep each requirement to one sentence.")
    lesson = bench.people.lessons.get("L1")
    assert lesson.everywhere and lesson.decided_at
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


def test_an_approval_is_in_the_runs_log(bench: Bench) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: too long")
    command(bench, "/lesson approve L1")
    command(bench, "/lesson reject L1")
    done = [line.what for line in bench.state().log]
    assert "approved lesson L1: too long" in done and "rejected lesson L1" in done


def test_saying_it_again_after_approval_is_a_warning(bench: Bench) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: too long")
    command(bench, "/lesson approve L1")
    said = command(bench, "/wrong product-analyst: too long")
    assert "happened again (1 times)" in said


def test_a_password_never_becomes_a_lesson(bench: Bench) -> None:
    bench.start()
    bench.go()
    key = "AKIA" + "ABCDEFGHIJKLMNOP"
    said = command(bench, f"/wrong product-analyst: use {key}")
    assert "didn't note" in said and bench.people.lessons.all() == []


def test_a_check_that_fails_in_a_second_run_is_proposed(bench: Bench) -> None:
    bench.play({"product-analyst": [{"writes": False}, {}, {"writes": False}]})
    bench.start()
    bench.go()
    assert bench.people.lessons.all() == []
    bench.start("0002-next")
    bench.go("0002-next")
    lesson = bench.people.lessons.get("L1")
    assert (lesson.agent, lesson.by) == ("product-analyst", "the program's check")
    assert lesson.status == "waiting" and "None of its files" in lesson.said


def test_the_checker_of_an_agent_is_given_its_lessons(bench: Bench) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: say who may see it")
    command(bench, "/lesson approve L1")
    bench.start("0002-next")
    bench.go("0002-next")
    told = bench.records.folder("0002-next") / "lessons/spec-critic.md"
    assert "Check the product-analyst against these" in told.read_text("utf-8")


def test_a_lesson_with_a_check_stops_the_same_mistake(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    bench.people.feedback(RUN, RAVI, "avoid", "builder", "No menu word, please")
    reply = command(bench, "/lesson approve L1 No menu word\nnever: menu")
    assert "Lesson L1 counts now" in reply
    lesson = bench.engine.lessons.get("L1")
    assert (lesson.text, lesson.never) == ("No menu word", "menu")
    said = broken_checks([lesson], {"a.txt": "The MENU"}, True)
    assert said == ['Lesson L1: never write "menu". It is in a.txt.']
    wanted = replace(lesson, never="", always="Out of scope")
    assert broken_checks([wanted], {"a.md": "## out of SCOPE"}, True) == []
    assert broken_checks([wanted], {"a.md": "x"}, True)
    assert not broken_checks([wanted], {"a.md": "x"}, False)
    # The next run's Builder is held to it: its build log says "It was missing".
    command(bench, "/lesson approve L1 No excuses\nnever: it was missing")
    bench.play({}, type="small_fix")
    bench.start("0043-again")
    state = bench.go("0043-again")
    said = [p for a in state.attempts for p in a.problems if "Lesson L1" in p]
    assert said and state.step.name == "builder"
    assert state.waiting is not None and state.waiting.kind == "decision"


def test_the_same_mistake_in_other_words_is_pointed_out(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first = note(book, "Write every date as day, month name and year.")
    second = note(book, "Dates were not written with the month name and year.")
    assert second != first and book.get(second).like == first
    assert book.get(note(book, "Show a filter on long lists.")).like == ""
    elsewhere = book.add(
        agent="builder",
        app="other",
        kind="avoid",
        said="Date month name year",
        by="me",
        at=NOW,
        run_id="0002-y",
    )
    assert elsewhere.like == ""
    book.approve(first, "me", NOW)
    book.same(second, first, "me", NOW)
    assert book.get(second).status == "rejected"
    assert book.get(first).repeats == 1
    for wrong in (first, second):
        with pytest.raises(NotAllowedError):
            book.same(first, wrong, "me", NOW)


def test_lessons_that_cant_both_be_kept_are_refused(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    first, second = note(book, "No beta label."), note(book, "Name the release.")
    with pytest.raises(NotAllowedError, match="can't be kept together with L1"):
        book.approve(first, "me", NOW, never="beta", always="Beta release")
    book.approve(first, "me", NOW, never="beta")
    with pytest.raises(NotAllowedError, match="together with L1"):
        book.approve(second, "me", NOW, always="Beta release")
    book.reject(first, "me", NOW)
    book.approve(second, "me", NOW, always="Beta release")


def test_what_needs_a_second_look_is_said(tmp_path: Path) -> None:
    book = LessonBook(tmp_path)
    fault = note(book, "Long tables need a search box.")
    praise = book.add(
        agent="builder",
        app="queue",
        kind="keep",
        said="The long tables had a search box, good.",
        by="me",
        at=NOW,
        run_id="0001-x",
    ).id
    book.approve(fault, "me", NOW)
    book.approve(praise, "me", NOW)
    lesson = book.get(fault)
    soon = datetime.fromisoformat(NOW) + timedelta(days=1)
    assert doubts(lesson, book.all(), soon) == [
        f"It may disagree with {praise}: one is praise, the other a fault."
    ]
    later = soon + timedelta(days=200)
    assert "6 months" in doubts(lesson, book.all(), later)[-1]


def test_two_lessons_are_joined_on_the_issue(bench: Bench) -> None:
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: say who may see each list")
    command(bench, "/lesson approve L1")
    said = command(bench, "/wrong product-analyst: you must say who sees the list")
    assert "looks like lesson L1" in said and "/lesson same L2 L1" in said
    assert "stays" in command(bench, "/lesson same L2 L1")
    assert bench.people.lessons.get("L1").repeats == 1
    with pytest.raises(NotAllowedError):
        command(bench, "/lesson same L2 L1", "stranger")


def test_a_checker_that_names_a_lesson_counts_it_again(bench: Bench) -> None:
    fault = {"where": "REQ-1", "what": "breaks L1 again"}
    verdict = {
        "status": "done",
        "summary": "A fault.",
        "verdict": "fix",
        "issues": [fault],
    }
    bench.play({"spec-critic": [{}, {"answer": verdict}]})
    bench.start()
    bench.go()
    command(bench, "/wrong product-analyst: say who may see it")
    command(bench, "/lesson approve L1")
    bench.start("0002-next")
    bench.go("0002-next")
    assert [(x.id, x.repeats) for x in bench.people.lessons.all()] == [("L1", 1)]


def test_liked_work_is_shown_again_on_the_same_app_only(bench: Bench) -> None:
    bench.play({})
    bench.start()
    bench.go()
    said = command(bench, "/good product-analyst: the brief is short and clear")
    assert "kept a copy of that work" in said
    command(bench, "/lesson approve L1")
    kept = bench.people.lessons.get("L1")
    assert "examples/L1/02-brief.md" in kept.examples

    bench.start("0002-next")
    bench.go("0002-next")
    seen = bench.last_seen("product-analyst")["files"]
    assert "lessons/product-analyst-example-L1-02-brief.md" in seen
    told = bench.records.folder("0002-next") / "lessons" / "product-analyst.md"
    assert "Work that people liked" in told.read_text(encoding="utf-8")


def test_an_example_never_goes_to_another_app(tmp_path: Path) -> None:
    book = LessonBook(tmp_path / "records")
    lesson = book.add(
        agent="builder",
        app="queue",
        kind="keep",
        said="Small clear functions",
        by="me",
        at=NOW,
        run_id="0001-x",
    )
    source = book.path.parent / "examples" / lesson.id / "09-build-log.md"
    source.parent.mkdir(parents=True)
    source.write_text("About the queue app.", encoding="utf-8")
    book.keep_examples(lesson.id, ["examples/L1/09-build-log.md"], "queue", "0001-x")
    book.approve(lesson.id, "me", NOW, "Write small functions.", everywhere=True)
    run = tmp_path / "run"

    def shown(app: str) -> list[str]:
        return show_examples(
            book.path.parent, run, book.all(), "builder", app, "0009-z"
        )

    assert shown("queue") == ["L1"]
    assert shown("other") == []
    assert not list(run.rglob("*-example-*"))


def test_what_agent_12_proposes_waits_as_a_lesson(bench: Bench) -> None:
    proposed = (
        "### 1. Name the date format\n"
        "- Where: `skills/test-designer/SKILL.md`\n"
        "- Change: Test every date as day, month name and year.\n"
        "- Because: a date came back.\n"
        "### 2. A limit\n"
        "- Where: `.factory/standards.md`\n"
        "- Change: Give more money.\n"
        "- Because: it ran out.\n"
    )
    home = bench.engine.factory.home
    for name in ("skills/test-designer/SKILL.md", ".factory/standards.md"):
        (home / name).parent.mkdir(parents=True, exist_ok=True)
        (home / name).write_text("Ours.\n", encoding="utf-8")
    bench.play({"handover-learning": [{"proposed": proposed}]})
    bench.start()
    for gate in ("gate-1", "gate-3", "gate-3", "gate-4"):
        bench.go()
        bench.approve(gate)
    bench.go()
    (lesson,) = bench.people.lessons.all()
    assert (lesson.agent, lesson.status) == ("test-designer", "waiting")
    assert lesson.text == "Test every date as day, month name and year."
    assert lesson.by == "handover-learning"
