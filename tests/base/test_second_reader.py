"""The design documents are read by somebody who didn't write them, and corrected."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
from conftest import Bench

from factory import second_reader, workbench
from factory.claude import Question
from factory.papers import files, problems
from factory.stepfolder import AgentResult, StepFolder
from factory.workbench import improve, looks_again, run_agent

WRITER = "design-writer"


class Reader:
    """Answers every question of the second reader with the next list of points."""

    def __init__(self, *rounds: list[dict[str, str]]) -> None:
        self.rounds = rounds
        self.asked: list[Question] = []

    def ask(self, question: Question) -> AgentResult:
        points = self.rounds[len(self.asked) // len(files())]
        self.asked.append(question)
        return AgentResult(ok=True, answer={"points": points}, usd=1.0, turns=1)

    def run(self, folder: StepFolder) -> AgentResult:
        raise NotImplementedError


def write(folder: Path) -> str:
    """Four small documents. Returns words that all of them have."""
    for name in files():
        path = folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("# One\n\nSix **rules** hold.\nAlways.\n", encoding="utf-8")
    return "six rules hold. always."


def test_each_document_is_read_against_the_others(tmp_path: Path) -> None:
    words = write(tmp_path)
    invented = {"words": "Nobody wrote this.", "wrong": "Bad."}
    found = [{"words": words, "wrong": "There are five."}, invented]
    reader = Reader(found)
    reading = second_reader.read(reader, tmp_path, "a-model")
    assert len(reader.asked) == 4
    for question in reader.asked:
        assert all(f'<file name="{name}">' in question.text for name in files())
    # A point about words that aren't there helps nobody.
    assert len(reading.points) == 4
    assert reading.usd == 4.0
    assert "There are five." in reading.prompt
    # What a program measured goes along, also when the reader found nothing.
    both = reading.task(["the drawing needs a title"])
    assert "There are five." in both and "- the drawing needs a title" in both
    nothing = second_reader.Reading((), 0.0, 0, ())
    assert nothing.task() == ""
    alone = nothing.task(["the drawing needs a title"])
    assert "A program has measured" in alone and "can't be relied on" not in alone


def start(bench: Bench, moves: list[dict[str, Any]]) -> StepFolder:
    """The Design Writer's step, after its first session."""
    bench.play({WRITER: moves}, type="document", changes=["data_model"])
    bench.start()
    while bench.go().step.name != "gate-1":
        pass
    bench.approve("gate-1")
    while bench.state().step.name != WRITER:
        bench.one_step()
    folder = bench.plan().folder
    assert folder is not None
    run_agent(bench.claude, folder)
    return folder


def reads(monkeypatch: pytest.MonkeyPatch, *rounds: tuple[str, ...]) -> list[int]:
    """What the second reader finds each time. Returns how often it has read."""
    count: list[int] = []

    def read(*_: Any) -> second_reader.Reading:
        count.append(1)
        return second_reader.Reading(rounds[len(count) - 1], 1.0, 1, ("reader",))

    monkeypatch.setattr(workbench, "read", read)
    return count


def test_the_writer_corrects_what_was_found(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = start(bench, [{}, {}])
    assert looks_again(folder)
    before = folder.result()
    count = reads(monkeypatch, ("documents/architecture.md: five, not six",), ())
    after = improve(bench.claude, folder)
    assert before is not None and after is not None
    assert len(count) == 2
    assert "five, not six" in bench.last_seen(WRITER)["prompt"]
    assert "reader" in after.models
    # Two readings and one more session.
    assert after.usd == pytest.approx(before.usd + 2.0 + 0.1)
    assert problems(folder.work) == []


def test_what_a_program_measures_goes_to_the_writer_with_the_readers_points(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A drawing without a title would otherwise cost a whole try of the step."""
    folder = start(bench, [{}, {}])
    path = folder.work / files()[1]
    text = path.read_text(encoding="utf-8")
    path.write_text(re.sub(r"\n +accTitle:[^\n]*", "", text), encoding="utf-8")
    measured = [one.text for one in problems(folder.work)]
    assert measured and all("needs a title" in one for one in measured)
    count = reads(monkeypatch, (), ())
    result = improve(bench.claude, folder)
    assert result is not None and result.ok
    prompt = bench.last_seen(WRITER)["prompt"]
    assert "A program has measured the documents" in prompt
    assert all(f"- {one}" in prompt for one in measured)
    # The writer wrote them again, so nothing is left and nobody has to read twice more.
    assert problems(folder.work) == []
    assert len(count) == 2


def test_the_documents_are_read_a_few_times_and_no_more(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    rounds = workbench.READINGS
    folder = start(bench, [{}] * (rounds + 1))
    count = reads(monkeypatch, *[("documents/architecture.md: still wrong",)] * rounds)
    result = improve(bench.claude, folder)
    assert result is not None and result.ok
    assert len(count) == rounds == 4


def test_without_a_fault_the_writer_is_left_alone(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = start(bench, [{}])
    count = reads(monkeypatch, ())
    result = improve(bench.claude, folder)
    assert result is not None and result.ok
    assert len(count) == 1


def test_a_correction_that_fails_leaves_the_documents(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    rounds = workbench.READINGS
    folder = start(bench, [{}, *[{"crash": True}] * rounds])
    text = (folder.work / files()[0]).read_text(encoding="utf-8")
    reads(monkeypatch, *[("a",)] * rounds)
    result = improve(bench.claude, folder)
    assert result is not None and result.ok
    assert (folder.work / files()[0]).read_text(encoding="utf-8") == text
