"""What else the factory learns from.

Work that a person liked is kept as an example. What agent 12 proposes and serious
faults in a running app become lessons that wait for a person.
"""

from __future__ import annotations

import re
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from factory.guards import secrets_in
from factory.lessons import Lesson
from factory.state import RunState

EXAMPLES = "examples"
# An example has to be short enough to read before the work.
MOST_EXAMPLE_CHARS = 20_000
MOST_EXAMPLES = 2
TEXT_FILES = (".md", ".yaml", ".yml", ".json", ".html", ".txt", ".sql", ".patch")
CUT = "\n[The example is cut here.]\n"

SERIOUS = ("S1", "S2")
TESTS_AGENT = "test-designer"
OURS = re.compile(r"(?:skills/([a-z-]+)/SKILL|agents/([a-z-]+))\.md")


def liked_work(records_root: Path, state: RunState, lesson: Lesson) -> list[str]:
    """Copy what the agent last handed over, and say where the copies are."""
    attempt = next(
        (
            one
            for one in reversed(state.attempts)
            if one.agent == lesson.agent and one.outcome == "passed" and one.files
        ),
        None,
    )
    if attempt is None:
        return []
    target = records_root / EXAMPLES / lesson.id
    shutil.rmtree(target, ignore_errors=True)
    kept: list[str] = []
    room = MOST_EXAMPLE_CHARS
    for name in attempt.files:
        source = records_root / state.run_id / name
        if room <= 0 or source.suffix not in TEXT_FILES or not source.is_file():
            continue
        text = source.read_text(encoding="utf-8", errors="ignore")
        if secrets_in({name: text}):
            continue
        if len(text) > room:
            text = text[:room] + CUT
        room -= len(text)
        copy = target / name.replace("/", "-")
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_text(text, encoding="utf-8")
        kept.append(copy.relative_to(records_root).as_posix())
    return kept


def show_examples(
    records_root: Path,
    run_folder: Path,
    lessons: Sequence[Lesson],
    agent: str,
    app: str | None,
    run_id: str,
) -> list[str]:
    """Put the liked work of this agent beside its lessons, and name the lessons.

    An example only goes to work on the app that it came from, because it holds
    that app's details.
    """
    for old in (run_folder / "lessons").glob(f"{agent}-example-*"):
        old.unlink()
    liked = [
        one
        for one in lessons
        if one.examples
        and one.applies(agent, app, run_id)
        and (one.example_run == run_id or (app and one.example_app == app))
    ]
    liked.sort(key=lambda one: one.decided_at or "")
    shown = []
    for one in liked[-MOST_EXAMPLES:]:
        for name in one.examples:
            source = records_root / name
            if not source.is_file():
                continue
            copy = run_folder / "lessons" / f"{agent}-example-{one.id}-{source.name}"
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copy)
            if one.id not in shown:
                shown.append(one.id)
    return shown


def proposed_rules(changes: Sequence[Mapping[str, str]]) -> list[tuple[str, str]]:
    """The proposals that change an agent's instructions, as (agent, new rule)."""
    found = []
    for one in changes:
        where = OURS.fullmatch(one.get("Where", "").strip())
        change = one.get("Change", "").strip()
        if where and change:
            found.append((where[1] or where[2], change))
    return found


def fault_rules(tickets: Sequence[Mapping[str, Any]]) -> list[tuple[str, str]]:
    """What the tests have to cover from now on, as (title of the fault, rule)."""
    return [
        (
            str(one["title"]),
            str(one.get("lesson") or "")
            or (
                f"A serious fault reached the running app: {one['title']}. "
                "Add a test for this kind of fault before a release."
            ),
        )
        for one in tickets
        if one.get("severity") in SERIOUS
    ]
