"""Plays Claude Code in the tests: reads the same options, writes the same report.

A scenario file says what each agent does on its first, second and later sessions.
Agents that it doesn't mention do good work. Without an agent, it plays the client and
the grader of the agent tests.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

FILES = {
    "architect": ["05-architecture.md", "adr/0001-first.md"],
    "security-reviewer": ["06-threat-model.md"],
    "test-designer": ["07-test-plan.md"],
    "builder": ["09-build-log.md"],
    "verifier": ["10-verification.json"],
    "release-engineer": ["11-release-plan.md"],
    "handover-learning": ["12-handover.md"],
}
TASKS = """tasks:
  - {id: T-002, depends_on: [T-001]}
  - {id: T-001, depends_on: []}
"""
PRD = """# Test

## Goal
A test.

## Users
- Staff: use the list.

## Requirements

### REQ-1: Do what was asked
Staff can do what was asked.
- Source: 00-request.md, "{words}"
{suggested}
- Screen: yes
- REQ-1.a: Given a list, when staff open it, then they see 3 lines.
- REQ-1.b: Given an empty list, when staff open it, then the page says so.

## Must stay the same
- The menu.

## Out of scope
- Everything else.

## Later
- None
"""
REVIEW = """# Review

## Issues

{issues}

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | They asked for it |
"""
ISSUE = """### {number}. Blocker: A fault
- About: {where}
- Line: 02-prd.md, "what was asked"
- Problem: {what}
- Fix: Correct it.
"""
PROTOTYPE_REVIEW = """# Review

## Issues

{issues}

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| list | in | REQ-1 |
"""
SCREENS = [{"id": "list", "title": "The list", "role": "Staff"}]
PATHS = [
    {"title": "Look", "start": "list", "steps": ["click: Refresh", "see: 3 lines"]}
]
PROTOTYPE = """<!doctype html>
<script type="application/json" id="screens">{contents}</script>
<p>Sample data</p>
<main data-screen="list" data-req="REQ-1">
  <button onclick="this.after('3 lines')">Refresh</button>
</main>
"""
PAGES = {
    "screens": [
        {"name": "list", "title": "The list", "role": "Staff", "tags": ["REQ-1"]}
    ],
    "tags": ["REQ-1"],
    "paths": ["Look: click: Refresh; see: 3 lines"],
    "problems": [],
}
NOTES = """# Notes

## What I chose
- A list.

## Not in the prototype
- None

## Changes
- First version.
"""
# Claude Code leaves these empty files behind on Linux.
LEFTOVERS = [".env", ".npmrc", "package.json"]
REVIEWERS = {"spec-critic", "security-reviewer", "verifier"}


def option(name: str) -> str:
    """The value after a command-line option."""
    return sys.argv[sys.argv.index(name) + 1]


def next_move(scenario: Path, agent: str) -> tuple[dict[str, Any], int]:
    """What this agent does in this session, and which session it is."""
    plan = json.loads(scenario.read_text(encoding="utf-8"))
    counts_file = scenario.with_suffix(".counts")
    counts = json.loads(counts_file.read_text()) if counts_file.exists() else {}
    session = counts.get(agent, 0)
    counts_file.write_text(json.dumps({**counts, agent: session + 1}))
    moves = plan["moves"].get(agent, [])
    move = moves[session] if session < len(moves) else {}
    if agent == "intake-router" and "answer" not in move:
        move = {**move, "answer": plan["intake"]}
    return move, session


def write(name: str, text: str) -> None:
    """Write one file in the work folder."""
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def analyze(questions: list[dict[str, str]], suggested: str) -> None:
    """Write what the Product Analyst's checks expect."""
    brief = "# Test\n\n## Goal\nA test.\n"
    if questions:
        asked = enumerate(questions, 1)
        lines = [
            f"{n}. {q['question']} (suggested: {q['suggested']})" for n, q in asked
        ]
        write("02-brief.md", brief + "\n## Questions\n" + "\n".join(lines) + "\n")
        return
    write("02-brief.md", brief + "\n## Decisions\n- The suggestion counts.\n")
    words = Path("00-request.md").read_text(encoding="utf-8").split()[-4:]
    write("02-prd.md", PRD.format(words=" ".join(words), suggested=suggested))


def criticize(issues: list[dict[str, str]], order: str) -> None:
    """Write what the Spec Critic's checks expect, for the work that it reviews."""
    found = [ISSUE.format(number=n, **issue) for n, issue in enumerate(issues, 1)]
    text = "\n".join(found) or "None"
    if "prototype-builder" in order:
        text = text.replace('- Line: 02-prd.md, "what was asked"', "- Screen: list")
        write("04-prototype-review.md", PROTOTYPE_REVIEW.format(issues=text))
    else:
        write("03-spec-review.md", REVIEW.format(issues=text))


def draw(pages: dict[str, Any]) -> None:
    """Write what the Prototype Builder's checks expect.

    The tests that need no browser take the report from here. A real one replaces it.
    """
    contents = json.dumps({"screens": SCREENS, "paths": PATHS})
    write("prototype/index.html", PROTOTYPE.format(contents=contents))
    write("prototype/pages.json", json.dumps(PAGES | pages))
    write("04-prototype-notes.md", NOTES)


def answer_question(scenario: Path, text: str) -> dict[str, Any]:
    """Play the client, who says yes to everything, or a grader who finds it all."""
    if "answers" in json.loads(option("--json-schema"))["properties"]:
        asked = text.split("<questions>")[1]
        numbers = re.findall(r"^(\d+)\. ", asked, re.MULTILINE)
        return {"answers": [{"number": int(n), "answer": "Yes."} for n in numbers]}
    grade = json.loads(scenario.read_text(encoding="utf-8")).get("grade", {})
    known = text.split("<points>")[1].split("</points>")[0]
    points = [
        {"number": int(n), "found": True, "where": "REQ-1", "words": "what was asked"}
        for n in re.findall(r"^(\d+)\. ", known, re.MULTILINE)
    ]
    return {"points": points, "wrong": [], **grade}


def report(answer: Any, move: dict[str, Any], session: str) -> str:
    """The same report that Claude Code prints."""
    return json.dumps(
        {
            "type": "result",
            "subtype": move.get("ending", "success"),
            "is_error": "ending" in move,
            "total_cost_usd": move.get("usd", 0.1),
            "num_turns": 3,
            "modelUsage": {option("--model"): {}},
            "session_id": session,
            "structured_output": answer,
            **move.get("report", {}),
        }
    )


def main() -> int:
    """Do one session."""
    scenario = Path(sys.argv[1])
    text = sys.stdin.read()
    agent = option("--agent").split(":")[1] if "--agent" in sys.argv else None
    seen = {
        "agent": agent,
        "options": sys.argv[2:],
        "prompt": option("-p"),
        "input": text,
        "folder": str(Path.cwd()),
        "files": sorted(p.as_posix() for p in Path().rglob("*") if p.is_file()),
        "environment": sorted(os.environ),
    }
    with scenario.with_suffix(".seen").open("a", encoding="utf-8") as file:
        file.write(json.dumps(seen) + "\n")
    for name in LEFTOVERS:
        Path(name).touch()
    if agent is None:
        sys.stdout.write(report(answer_question(scenario, text), {}, "question"))
        return 0

    move, session = next_move(scenario, agent)
    time.sleep(move.get("sleep", 0))
    if move.get("crash"):
        sys.stderr.write("Segmentation fault\n")
        return 1
    for name in FILES.get(agent, []) if move.get("writes", True) else []:
        write(name, f"{agent}, session {session}\n")
    answer = {"status": "done", "summary": f"{agent} did its work."}
    if agent in REVIEWERS:
        answer["verdict"] = "pass"
    answer = move.get("answer", answer | move.get("note", {}))
    if agent == "product-analyst" and move.get("writes", True):
        analyze(answer.get("questions", []), move.get("suggested", ""))
    if agent == "spec-critic" and move.get("writes", True):
        criticize(answer.get("issues", []), option("-p"))
    if agent == "prototype-builder" and move.get("writes", True):
        draw(move.get("pages", {}))
    if agent == "task-planner":
        write("08-tasks.yaml", move.get("tasks", TASKS))
    for name in move.get("also_writes", []):
        write(name, "not on the list\n")
    if "empties" in move:
        write(move["empties"], "")
    if "link" in move:
        Path(move["link"]).symlink_to("/etc/hostname")

    sys.stdout.write(report(answer, move, f"{agent}-{session}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
