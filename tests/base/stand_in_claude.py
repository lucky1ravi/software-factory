"""Plays Claude Code in the tests: reads the same options, writes the same report.

A scenario file says what each agent does on its first, second and later sessions.
Agents that it doesn't mention do good work.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

FILES = {
    "product-analyst": ["02-brief.md", "02-prd.md"],
    "spec-critic": ["03-spec-review.md"],
    "prototype-builder": ["prototype/index.html", "04-prototype-notes.md"],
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


def main() -> int:
    """Do one session."""
    scenario = Path(sys.argv[1])
    agent = option("--agent").split(":")[1]
    move, session = next_move(scenario, agent)
    seen = {
        "agent": agent,
        "options": sys.argv[2:],
        "prompt": option("-p"),
        "files": sorted(p.as_posix() for p in Path().rglob("*") if p.is_file()),
        "environment": sorted(os.environ),
    }
    with scenario.with_suffix(".seen").open("a", encoding="utf-8") as file:
        file.write(json.dumps(seen) + "\n")

    time.sleep(move.get("sleep", 0))
    if move.get("crash"):
        sys.stderr.write("Segmentation fault\n")
        return 1
    for name in FILES.get(agent, []) if move.get("writes", True) else []:
        write(name, f"{agent}, session {session}\n")
    if agent == "task-planner":
        write("08-tasks.yaml", move.get("tasks", TASKS))
    for name in move.get("also_writes", []):
        write(name, "not on the list\n")
    if "link" in move:
        Path(move["link"]).symlink_to("/etc/hostname")

    answer = {"status": "done", "summary": f"{agent} did its work."}
    if agent in REVIEWERS:
        answer["verdict"] = "pass"
    report = {
        "type": "result",
        "subtype": move.get("ending", "success"),
        "is_error": "ending" in move,
        "total_cost_usd": move.get("usd", 0.1),
        "num_turns": 3,
        "session_id": f"{agent}-{session}",
        "structured_output": move.get("answer", answer | move.get("note", {})),
        **move.get("report", {}),
    }
    sys.stdout.write(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
