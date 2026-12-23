"""What people taught the factory. A lesson counts only after a person approved it."""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Literal

from factory.errors import NotAllowedError, RecordError

LESSONS_FILE = "lessons.json"
LONGEST_RULE = 600
# More rules than this would bury each other. A person has to make room first.
MOST_PER_AGENT = 30

Kind = Literal["avoid", "keep"]
Status = Literal["waiting", "approved", "rejected"]


@dataclass(frozen=True)
class Lesson:
    """One thing that an agent should do, or keep doing."""

    id: str
    agent: str
    app: str | None  # None means every app.
    kind: Kind
    text: str
    said: str  # The person's own words, which never change.
    by: str
    at: str
    run_id: str
    status: Status = "waiting"
    decided_by: str | None = None

    def applies(self, agent: str, app: str | None) -> bool:
        """Whether this agent has to read it in a run on this app."""
        return (
            self.status == "approved"
            and self.agent == agent
            and self.app in (None, app)
        )


class LessonBook:
    """The list of lessons, kept beside the runs."""

    def __init__(self, root: Path) -> None:
        self.path = root / LESSONS_FILE

    def all(self) -> list[Lesson]:
        """Every lesson, oldest first."""
        if not self.path.is_file():
            return []
        return read_lessons(self.path.read_bytes())

    def get(self, lesson_id: str) -> Lesson:
        """One lesson by its number, such as L3."""
        for lesson in self.all():
            if lesson.id.casefold() == lesson_id.casefold():
                return lesson
        raise NotAllowedError(f"There is no lesson {lesson_id}.")

    def add(
        self,
        *,
        agent: str,
        app: str | None,
        kind: Kind,
        said: str,
        by: str,
        at: str,
        run_id: str,
    ) -> Lesson:
        """Note what was said. It waits until somebody approves it.

        The same words about the same work are noted only once.
        """
        lessons = self.all()
        words = " ".join(said.split())
        for known in lessons:
            same = (known.agent, known.app, known.kind) == (agent, app, kind)
            alive = known.status != "rejected"
            if same and alive and " ".join(known.said.split()) == words:
                return known
        lesson = Lesson(
            f"L{len(lessons) + 1}",
            agent,
            app,
            kind,
            words[:LONGEST_RULE],
            said.strip(),
            by,
            at,
            run_id,
        )
        self._write([*lessons, lesson])
        return lesson

    def reword(self, lesson_id: str, text: str) -> None:
        """A clearer wording, while nobody has decided about the lesson."""
        lesson = self.get(lesson_id)
        words = " ".join(text.split())[:LONGEST_RULE]
        if lesson.status == "waiting" and words:
            self._replace(replace(lesson, text=words))

    def approve(
        self, lesson_id: str, by: str, text: str = "", everywhere: bool = False
    ) -> Lesson:
        """From now on the agent reads it, in the person's wording if there is one."""
        lesson = self.get(lesson_id)
        others = [
            one
            for one in self.all()
            if one.status == "approved"
            and one.agent == lesson.agent
            and one.id != lesson.id
        ]
        if len(others) >= MOST_PER_AGENT:
            raise NotAllowedError(
                f"{lesson.agent} already has {MOST_PER_AGENT} lessons. "
                "Reject one that matters less first."
            )
        words = " ".join(text.split())
        if len(words) > LONGEST_RULE:
            raise NotAllowedError(
                f"A lesson can have {LONGEST_RULE} characters at most."
            )
        approved = replace(
            lesson,
            status="approved",
            text=words or lesson.text,
            app=None if everywhere else lesson.app,
            decided_by=by,
        )
        self._replace(approved)
        return approved

    def reject(self, lesson_id: str, by: str) -> Lesson:
        """The agent won't read it. The record stays."""
        rejected = replace(self.get(lesson_id), status="rejected", decided_by=by)
        self._replace(rejected)
        return rejected

    def _replace(self, changed: Lesson) -> None:
        self._write([changed if one.id == changed.id else one for one in self.all()])

    def _write(self, lessons: Sequence[Lesson]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {"lessons": [asdict(lesson) for lesson in lessons]}
        draft = self.path.with_name(f"{self.path.name}.new")
        draft.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        draft.replace(self.path)


def read_lessons(data: bytes) -> list[Lesson]:
    """Turn the file into lessons, and refuse one that is damaged."""
    try:
        return [Lesson(**item) for item in json.loads(data)["lessons"]]
    except (ValueError, KeyError, TypeError) as error:
        raise RecordError(f"{LESSONS_FILE} is damaged: {error}") from error


def read_as(agent: str) -> str:
    """Where a run keeps what this agent was told, which stays as a record."""
    return f"lessons/{agent}.md"


def for_agent(lessons: Sequence[Lesson], agent: str, app: str | None) -> str:
    """The text that an agent reads before its work. Empty if there is nothing."""
    mine = [lesson for lesson in lessons if lesson.applies(agent, app)]
    if not mine:
        return ""
    parts = [
        "# Lessons from people\n\nA person taught us these. They come before your "
        "usual habits. Never repeat a mistake that is listed here.\n"
    ]
    for title, kind in (("Do this", "avoid"), ("People liked this", "keep")):
        rules = [f"- {one.id}: {one.text}" for one in mine if one.kind == kind]
        if rules:
            parts.append(f"## {title}\n\n" + "\n".join(rules) + "\n")
    return "\n".join(parts)
