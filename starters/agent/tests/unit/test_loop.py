"""What the program keeps to, whatever the model says."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from agent.documents import document_tools
from agent.loop import Outcome, run
from tests.stand_in import LIMITS, StandIn, says, uses


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    (tmp_path / "leave.md").write_text("24 days of leave. Secret word: heron.")
    return tmp_path


def ask(
    model: StandIn, folder: Path, approve: bool = False
) -> tuple[Outcome, list[Mapping[str, Any]]]:
    lines: list[Mapping[str, Any]] = []
    outcome = run(
        model,
        "How many days?",
        "Instructions",
        document_tools(folder),
        lambda tool, given: approve,
        LIMITS,
        lines.append,
    )
    return outcome, lines


def test_it_reads_a_document_and_answers(folder: Path) -> None:
    first = uses("read_document", {"name": "leave.md"})
    model = StandIn(first, says("24 days"))
    outcome, _ = ask(model, folder)
    assert (outcome.status, outcome.text) == ("done", "24 days")
    asked, answered = model.requests[1]["messages"][1:]
    # The model's own words go back unchanged, with the result after them.
    assert asked["content"] is first.content
    assert "24 days of leave" in answered["content"][0]["content"]


def test_a_change_needs_a_person(folder: Path) -> None:
    save = uses("save_note", {"name": "a", "text": "b"})
    outcome, _ = ask(StandIn(save, says("ok")), folder, approve=False)
    assert not (folder / "notes").exists()
    assert not outcome.calls[0].approved
    ask(StandIn(save, says("ok")), folder, approve=True)
    assert (folder / "notes" / "a.md").read_text() == "b"


def test_a_tool_that_does_not_exist_does_nothing(folder: Path) -> None:
    outcome, _ = ask(StandIn(uses("delete_all", {}), says("ok")), folder)
    assert outcome.calls[0].failed


def test_it_stops_after_the_most_turns(folder: Path) -> None:
    model = StandIn(uses("list_documents", {}))
    outcome, _ = ask(model, folder)
    assert outcome.status == "limit"
    assert len(model.requests) == LIMITS.turns


def test_it_stops_when_the_money_is_spent(folder: Path) -> None:
    model = StandIn(uses("list_documents", {}, tokens=50_000))
    outcome, _ = ask(model, folder)
    assert outcome.status == "limit"
    assert len(model.requests) == 1
    assert outcome.usd == pytest.approx(0.6)


def test_a_refusal_ends_the_run(folder: Path) -> None:
    outcome, _ = ask(StandIn(says("No.", stop="refusal")), folder)
    assert outcome.status == "refused"


def test_the_record_holds_no_words_from_a_document(folder: Path) -> None:
    model = StandIn(uses("read_document", {"name": "leave.md"}), says("heron"))
    _, lines = ask(model, folder)
    assert lines
    assert "heron" not in str(lines)
