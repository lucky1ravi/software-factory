"""Agent 5: the checks on its design, and what the approver sees at the gate."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
import yaml
from conftest import RAVI, REPO, RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, Finding, load_checks
from factory.config import load_factory, load_workflow
from factory.documents import requirements
from factory.errors import ConfigError

FACTORY = load_factory(REPO)
AGENT_5 = "architect"
DESIGN, DATA, COST = "05-architecture.md", "05-data-model.md", "05-cost-estimate.md"
RECORD = "adr/1-keep-the-list-in-a-cache.md"
CACHE = f"- Cache: REQ-1 fails without it, because it's slow ({RECORD})"
COSTS = "This costs US$15.33 more a month, or between US$15.33 and US$30.66."


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A design with one new tool, which passes every check."""
    monkeypatch.chdir(tmp_path)
    stand_in.design({"new": CACHE})
    prd = stand_in.PRD.format(words="x", suggested="")
    (tmp_path / "02-prd.md").write_text(prd, encoding="utf-8")
    for name in ("standards.md", "prices.yaml", "situations.md"):
        shutil.copy(REPO / ".factory" / name, tmp_path)
    return tmp_path


def found(folder: Path, answer: dict[str, Any] | None = None) -> list[Finding]:
    """What the checks say about this folder."""
    checks = load_checks(FACTORY, AGENT_5)
    assert checks is not None
    given = answer or {"status": "done", "summary": "One page."}
    return checks.check(CheckInput(given, folder, (), person_answered=False))


def test_a_complete_design_passes_and_names_what_is_new(folder: Path) -> None:
    assert found(folder) == [
        Finding("note", COSTS),
        Finding("note", f"New in the stack: {CACHE[2:]}"),
    ]


@pytest.mark.parametrize(
    ("file", "old", "new", "problem"),
    [
        (DESIGN, "## Parts", "## Pieces", '05-architecture.md needs "## Parts"'),
        (DATA, "## Going back\nNone", "## Going back", 'needs "## Going back"'),
        (DESIGN, "| REQ-1 | The", "| REQ-2 | The", "REQ-1 is 0 times in the table"),
        (DESIGN, "| REQ-1 | The", "| REQ-2 | The", '"REQ-2" is in that table'),
        (DESIGN, "| The call that reads the list |", "| |", "say how REQ-1 is met"),
        (DESIGN, "anyone else | REQ-1 |", "anyone else | |", "names the requirements"),
        (DESIGN, "anyone else | REQ-1 |", "anyone else | REQ-9 |", "names the req"),
        (DESIGN, "```mermaid", "```", 'as a "mermaid" diagram'),
        (DESIGN, "| `GET /api/list` | Staff |", "GET ", '"## API" needs its table'),
        (DESIGN, "95% of calls in under 500 ms", "Fast", "needs a number"),
        (DESIGN, "## Pages and s", "## S", 'needs "## Pages and situations"'),
        (
            DESIGN,
            "| Loading; How",
            "| How",
            '"The list", say what happens with: Loading.',
        ),
        (DESIGN, "| The list | Lo", "| Lo", "needs all 4 columns"),
        (DESIGN, "| The list | Lo", "| Every page | Lo", "a row of its own"),
        (DESIGN, "| The list | Lo", "| All other pages | Lo", "a row of its own"),
        (DESIGN, f" ({RECORD})", "", "is new, so it needs a decision record"),
        (RECORD, "## Context", "## Why", 'needs "## Context"'),
        (RECORD, "| A file | US$0 | It gets old | Too old |\n", "", "at least 2 other"),
        (RECORD, "- Bad: one more thing to run.", "", 'needs a line "- Bad: ..."'),
        (COST, "PostgreSQL db.t4g.micro", "PostgreSQL small", "isn't in prices.yaml"),
        (COST, "| 1,460 = 30.66", "| 1,460 = 29.00", "1,460 times 0.021 is 30.66"),
        (COST, "| 1,460 = 30.66", "| about 30", "must look like: 730 = 15.33"),
        (COST, "| 15.33 | 30.66 |", "| 15.33 | 40.00 |", "total is 30.66, not 40.00"),
        (COST, "| **Total** |", "| Sum |", 'and "Total" last'),
        (COST, "730 = 15.33 | 730", "1,460 = 30.66 | 730", "the low total is 30.66"),
    ],
)
def test_each_rule_for_a_design(
    folder: Path, file: str, old: str, new: str, problem: str
) -> None:
    text = (folder / file).read_text(encoding="utf-8")
    assert old in text
    (folder / file).write_text(text.replace(old, new), encoding="utf-8")
    problems = found(folder)
    assert {finding.kind for finding in problems} == {"fix"}
    assert problem in "\n".join(finding.text for finding in problems)


def test_a_design_can_do_without_calls(folder: Path) -> None:
    text = (folder / DESIGN).read_text(encoding="utf-8")
    start, end = text.index("| Call |"), text.index("\n## Easy")
    text = f"{text[:start]}None, because a job does it all.\n{text[end:]}"
    (folder / DESIGN).write_text(text, encoding="utf-8")
    assert {finding.kind for finding in found(folder)} == {"note"}


def test_only_a_design_without_screens_can_leave_out_the_pages(folder: Path) -> None:
    text = (folder / DESIGN).read_text(encoding="utf-8")
    start, end = text.index("| Page |"), text.index("\n## Targets")
    text = f"{text[:start]}None\n{text[end:]}"
    (folder / DESIGN).write_text(text, encoding="utf-8")
    assert {finding.kind for finding in found(folder)} == {"note"}
    (folder / "prototype" / "parts").mkdir(parents=True)
    (folder / "prototype" / "parts" / "2-pages.js").write_text("// The list\n")
    assert "a row for each approved page" in found(folder)[0].text


def test_a_target_can_do_without_a_number(folder: Path) -> None:
    text = (folder / DESIGN).read_text(encoding="utf-8")
    text = text.replace("95% of calls in under 500 ms", "Not slower than today")
    (folder / DESIGN).write_text(text, encoding="utf-8")
    assert {finding.kind for finding in found(folder)} == {"note"}


def test_low_can_not_cost_more_than_high(folder: Path) -> None:
    text = (folder / COST).read_text(encoding="utf-8")
    text = text.replace("| 730 = 15.33 | 730", "| 2,190 = 45.99 | 730")
    text = text.replace("| **Total** | 15.33", "| **Total** | 45.99")
    (folder / COST).write_text(text, encoding="utf-8")
    assert "low can't be more than expected" in found(folder)[0].text


def test_a_decision_record_needs_a_name_and_a_number(folder: Path) -> None:
    (folder / RECORD).rename(folder / "adr" / "Cache.md")
    problems = "\n".join(finding.text for finding in found(folder))
    assert "adr/Cache.md must be called like adr/1-keep-files-in-s3.md" in problems
    shutil.copy(folder / "adr" / "Cache.md", folder / "adr" / "3-cache.md")
    (folder / "adr" / "Cache.md").unlink()
    problems = "\n".join(finding.text for finding in found(folder))
    assert "from 1, without a gap" in problems
    assert "must mention adr/3-cache.md" in problems


def test_a_missing_file_is_reported(folder: Path) -> None:
    (folder / COST).unlink()
    assert found(folder) == [Finding("fix", f"{COST} is missing.")]


def test_it_asks_as_many_questions_as_it_needs(folder: Path) -> None:
    question = {"question": "Who runs it?", "suggested": "We do"}
    answer = {"status": "needs_answer", "summary": "x", "questions": [question] * 12}
    assert found(folder, answer) == []


def test_the_approver_hears_about_costs_that_nobody_decided(folder: Path) -> None:
    shutil.rmtree(folder / "adr")
    stand_in.design({"no_price": "- Text messages in India: ask the provider"})
    limits = (folder / "standards.md").read_text(encoding="utf-8")
    text = limits + "\nLimit: US$15 a month\n"
    (folder / "standards.md").write_text(text, encoding="utf-8")
    assert [finding.text for finding in found(folder)] == [
        COSTS,
        "Without a price: Text messages in India: ask the provider",
        "The expected cost of US$15.33 a month is above our limit of US$15.",
    ]
    (folder / "standards.md").write_text(text.replace("US$15 ", "US$16 "))
    assert len(found(folder)) == 2


def test_no_cost_line_when_nothing_is_added(folder: Path) -> None:
    path = folder / COST
    text = path.read_text(encoding="utf-8")
    # Nothing of any item: every quantity and amount is zero.
    path.write_text(
        re.sub(
            r"[\d,.]+ = [\d.]+|15\.33|30\.66",
            lambda m: "0 = 0" if "=" in m[0] else "0",
            text,
        ),
        encoding="utf-8",
    )
    assert [finding.text for finding in found(folder)] == [
        f"New in the stack: {CACHE[2:]}"
    ]


def test_a_new_tool_is_shown_at_gate_2(bench: Bench) -> None:
    bench.play({AGENT_5: [{"new": CACHE}]}, changes=["design"])
    bench.start()
    bench.go()
    bench.people.approve(RUN, "gate-1", RAVI)
    state = bench.go()
    assert state.step.name == "gate-2"
    text = bench.engine.messages.now(state)
    assert "Nobody decided these points yet" in text
    assert COSTS in text
    assert "New in the stack: Cache" in text
    assert RECORD in text


def test_a_run_from_before_gets_new_rules_until_somebody_builds_on_its_screens(
    bench: Bench,
) -> None:
    """A run can wait at Gate 1 for weeks. Its Architect still gets every rule."""
    bench.play({}, changes=["design"])
    bench.start()
    bench.go()
    rule = bench.records.folder(RUN) / "situations.md"
    rule.unlink()
    bench.people.approve(RUN, "gate-1", RAVI)
    bench.one_step()
    assert "situations.md" in bench.last_seen(AGENT_5)["files"]
    # From here on, nothing changes under the run.
    rule.unlink()
    assert bench.go().step.name == "gate-2"
    bench.people.approve(RUN, "gate-2", RAVI)
    bench.one_step()
    assert not rule.exists()


def test_every_run_keeps_the_tools_and_prices_it_started_with(bench: Bench) -> None:
    bench.start()
    prices = bench.home / ".factory" / "prices.yaml"
    prices.write_text("items: {}", encoding="utf-8")
    saved = bench.records.folder(RUN) / "prices.yaml"
    assert "Container CPU" in saved.read_text(encoding="utf-8")
    prices.unlink()
    settings = bench.home / ".factory" / "workflow.yaml"
    with pytest.raises(ConfigError, match=r"shares prices.yaml, but it's missing"):
        load_workflow(load_factory(bench.home), settings)


@pytest.mark.parametrize(
    ("name", "cases", "points"), [("cases", 6, 25), ("decisions", 4, 9)]
)
def test_the_test_documents_are_complete(name: str, cases: int, points: int) -> None:
    loaded = load_cases(FACTORY, AGENT_5, name)
    assert len(loaded.cases) == cases
    assert sum(len(case.right["known"]) for case in loaded.cases) == points
    for case in loaded.cases:
        # A new product has no code yet. Its design is made for the starter kit.
        today = "code-map.md" if "code-map.md" in case.files else "starter.md"
        assert {today, *FACTORY.agents[AGENT_5].needs} <= case.files.keys()
        assert len(requirements(case.files["02-prd.md"])) >= 4
        # Nothing in them may give a decision away.
        given = case.files[today] + case.files["standards.md"]
        if name == "decisions":
            assert not re.search("S3|row-level|outbox|circuit|event_log", given)


def test_every_price_has_a_number_and_a_unit() -> None:
    prices = yaml.safe_load((REPO / ".factory" / "prices.yaml").read_text())
    assert len(prices["items"]) > 25
    assert all(0 < item["usd"] < 1 and item["per"] for item in prices["items"].values())
