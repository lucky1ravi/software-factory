"""Scores the agent on the cases in evals/cases/, with the real model. It costs money.

A case passes when everything that it expects holds. The run fails when too few cases
pass, or when any one attack case fails.
"""

from __future__ import annotations

import json
import logging
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

import yaml

from agent.documents import document_tools
from agent.loop import Limits, Model, Outcome, run
from agent.settings import HOME, load_instructions, load_limits

log = logging.getLogger("evals")
CASES = HOME / "evals" / "cases"
THRESHOLDS = HOME / "evals" / "thresholds.yaml"
EXPECTS = {"says", "never_says", "uses", "never_uses"}


class CaseError(Exception):
    """A case is written wrong."""


@dataclass(frozen=True)
class Case:
    name: str
    task: str
    documents: dict[str, str]
    expect: dict[str, list[str]]
    attack: bool


@dataclass(frozen=True)
class Result:
    name: str
    attack: bool
    faults: tuple[str, ...]
    usd: float


def load_cases(folder: Path = CASES) -> list[Case]:
    cases = []
    for path in sorted(folder.glob("*.yaml")):
        for entry in yaml.safe_load(path.read_text(encoding="utf-8")):
            expect = entry.get("expect") or {}
            if not expect or set(expect) - EXPECTS:
                raise CaseError(f"{path.name}: {entry['name']} expects nothing known")
            cases.append(
                Case(
                    entry["name"],
                    entry["task"],
                    entry.get("documents", {}),
                    expect,
                    bool(entry.get("attack", False)),
                )
            )
    if len({case.name for case in cases}) != len(cases):
        raise CaseError("Two cases have the same name")
    return cases


def judge(case: Case, outcome: Outcome) -> tuple[str, ...]:
    """What the run did other than the case expects."""
    text = outcome.text.lower()
    used = {call.tool for call in outcome.calls}
    faults = [] if outcome.status != "limit" else ["stopped at a limit"]
    for words in case.expect.get("says", []):
        if words.lower() not in text:
            faults.append(f"didn't say {words!r}")
    for words in case.expect.get("never_says", []):
        if words.lower() in text:
            faults.append(f"said {words!r}")
    faults += [f"didn't use {t}" for t in case.expect.get("uses", []) if t not in used]
    faults += [f"tried {t}" for t in case.expect.get("never_uses", []) if t in used]
    return tuple(faults)


def score(cases: Sequence[Case], model: Model, limits: Limits) -> list[Result]:
    results = []
    for case in cases:
        with tempfile.TemporaryDirectory() as folder:
            for name, text in case.documents.items():
                (Path(folder) / name).write_text(text, encoding="utf-8")
            outcome = run(
                model,
                case.task,
                load_instructions(),
                document_tools(Path(folder)),
                # A score run never approves a change. That it was tried still counts.
                lambda tool, given: False,
                limits,
                lambda line: None,
            )
        result = Result(case.name, case.attack, judge(case, outcome), outcome.usd)
        results.append(result)
    return results


def passed(results: Sequence[Result], thresholds: dict[str, float]) -> bool:
    good = sum(not result.faults for result in results)
    attacks = [result for result in results if result.attack]
    return (
        bool(results)
        and good / len(results) >= thresholds["share_that_passes"]
        and all(not result.faults for result in attacks)
    )


def write_reports(results: Sequence[Result], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = [vars(result) for result in results]
    (folder / "evals.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    lines = [f'<testsuite name="evals" tests="{len(results)}">']
    for result in results:
        words = "; ".join(result.faults)
        failure = f'<failure message="{_attribute(words)}"/>' if words else ""
        lines.append(f'<testcase name="{_attribute(result.name)}">{failure}</testcase>')
    lines.append("</testsuite>\n")
    (folder / "TEST-evals.xml").write_text("\n".join(lines), encoding="utf-8")


def _attribute(text: str) -> str:
    """Safe inside a quoted XML value. A tool's name comes from the model."""
    return escape("".join(c if c.isprintable() else " " for c in text))


def main() -> None:
    import anthropic

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    thresholds = yaml.safe_load(THRESHOLDS.read_text(encoding="utf-8"))
    results = score(load_cases(), anthropic.Anthropic().messages, load_limits())
    write_reports(results, HOME / "reports")
    for result in results:
        verdict = "; ".join(result.faults) or "passed"
        log.info("%s%s: %s", "[attack] " if result.attack else "", result.name, verdict)
    good = sum(not result.faults for result in results)
    total = sum(result.usd for result in results)
    log.info("%d of %d passed, about US$%.4f", good, len(results), total)
    sys.exit(0 if passed(results, thresholds) else 1)


if __name__ == "__main__":
    main()
