"""Tests from mistakes: the files are kept, and the agent has to get it right."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from conftest import RAVI, RUN, Bench

from factory.claude import Question
from factory.cli import main
from factory.commands import Command, carry_out, read_command
from factory.errors import FactoryError
from factory.lesson_tests import (
    keep_outcomes,
    read_outcomes,
    try_lessons,
    write_outcomes,
)
from factory.stepfolder import AgentResult, StepFolder

ANALYST = "product-analyst"


class Fake:
    """Stands for Claude: the agent writes one file, and the judge says one thing."""

    def __init__(
        self, wrote: str = "A good brief.", repeats: bool = False, ok: bool = True
    ) -> None:
        self.wrote, self.repeats, self.ok = wrote, repeats, ok
        self.prompts: list[str] = []
        self.files: list[str] = []
        self.questions: list[str] = []

    def run(self, folder: StepFolder) -> AgentResult:
        self.prompts.append(folder.order().prompt)
        self.files = sorted(p.name for p in folder.work.rglob("*") if p.is_file())
        (folder.work / "02-brief.md").write_text(self.wrote, encoding="utf-8")
        answer = {"status": "done", "summary": "Done."}
        return AgentResult(self.ok, usd=0.2, answer=answer, problem=None)

    def ask(self, question: Question) -> AgentResult:
        self.questions.append(question.text)
        answer: dict[str, Any] = {"repeats": self.repeats, "why": "Judged."}
        return AgentResult(True, usd=0.05, answer=answer)


def say(bench: Bench, line: str) -> str:
    found = read_command(line)
    assert isinstance(found, Command)
    return carry_out(bench.people, RUN, RAVI, found)


@pytest.fixture
def taught(bench: Bench) -> Bench:
    """A run in which a person found a fault of the analyst, and approved the rule."""
    bench.play({})
    bench.start()
    bench.go()
    say(bench, f"/wrong {ANALYST}: say who may see the list")
    say(bench, "/lesson approve L1")
    return bench


def test_a_mistake_keeps_what_the_agent_had(taught: Bench) -> None:
    lesson = taught.people.lessons.get("L1")
    assert (lesson.case, lesson.test) == ("lesson-tests/L1", "ready")
    kept = taught.records.root / lesson.case / "inputs"
    assert (kept / "00-request.md").is_file()
    # What the analyst wrote itself isn't given to it again.
    assert not (kept / "02-brief.md").exists()


def test_an_agent_that_works_with_code_has_no_test(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    say(bench, "/wrong builder: the names are unclear")
    lesson = bench.people.lessons.get("L1")
    assert (lesson.case, lesson.test) == ("", "")


def test_a_lesson_that_works_passes(taught: Bench) -> None:
    claude = Fake()
    factory, root = taught.engine.factory, taught.records.root
    (outcome,) = try_lessons(factory, root, claude, 2.0)  # type: ignore[arg-type]
    assert outcome.passed and outcome.usd == pytest.approx(0.25)
    assert "00-request.md" in claude.files
    assert "lessons/product-analyst.md holds" in claude.prompts[0]
    assert "say who may see the list" in claude.questions[0]
    assert keep_outcomes(root, [outcome]) == ["L1"]
    assert taught.people.lessons.get("L1").test == "passed"
    # Tried once, so it isn't tried again, unless it is named.
    assert try_lessons(factory, root, claude, 2.0) == []  # type: ignore[arg-type]
    assert try_lessons(factory, root, claude, 2.0, "l1")  # type: ignore[arg-type]


def test_new_words_have_to_prove_themselves_again(taught: Bench) -> None:
    root = taught.records.root
    claude = Fake(repeats=True)
    found = try_lessons(taught.engine.factory, root, claude, 2.0)  # type: ignore[arg-type]
    keep_outcomes(root, found)
    lesson = taught.people.lessons.get("L1")
    assert (lesson.test, lesson.test_note) == ("failed", "Judged.")
    say(bench=taught, line="/lesson approve L1")
    assert taught.people.lessons.get("L1").test == "failed"
    taught.people.approve_lesson(RUN, RAVI, "L1", "Name who sees it.", False)
    assert taught.people.lessons.get("L1").test == "ready"
    # A result for the old words no longer counts.
    assert keep_outcomes(root, found) == []


def test_the_programs_check_needs_no_judge(taught: Bench) -> None:
    taught.people.approve_lesson(RUN, RAVI, "L1", "", False, never="TODO")
    claude = Fake(wrote="TODO: decide")
    factory, root = taught.engine.factory, taught.records.root
    (outcome,) = try_lessons(factory, root, claude, 2.0)  # type: ignore[arg-type]
    assert not outcome.passed and 'never write "TODO"' in outcome.why
    assert claude.questions == []


def test_a_session_that_fails_leaves_the_lesson_untried(taught: Bench) -> None:
    factory, root = taught.engine.factory, taught.records.root
    with pytest.raises(FactoryError, match="couldn't be tried"):
        try_lessons(factory, root, Fake(ok=False), 2.0)  # type: ignore[arg-type]
    assert taught.people.lessons.get("L1").test == "ready"
    with pytest.raises(FactoryError, match="has no test"):
        try_lessons(factory, root, Fake(), 2.0, "L9")  # type: ignore[arg-type]


def test_the_results_travel_to_the_job_that_keeps_them(
    taught: Bench, tmp_path: Path
) -> None:
    root = taught.records.root
    found = try_lessons(taught.engine.factory, root, Fake(), 2.0)  # type: ignore[arg-type]
    path = tmp_path / "results.json"
    write_outcomes(path, found)
    assert read_outcomes(path) == found
    assert main(["--records", str(root), "lesson-test", "--apply", str(path)]) == 0
    assert taught.people.lessons.get("L1").test == "passed"
