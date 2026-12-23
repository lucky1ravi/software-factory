"""What people taught the factory. A lesson counts only after a person approved it."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Literal

from factory.errors import NotAllowedError, RecordError

LESSONS_FILE = "lessons.json"
LONGEST_RULE = 600
LONGEST_CHECK = 120
# More rules than this would bury each other. A person has to make room first.
MOST_PER_AGENT = 30

Kind = Literal["avoid", "keep"]
Status = Literal["waiting", "approved", "rejected"]


@dataclass(frozen=True)
class Lesson:
    """One thing that an agent should do, or keep doing."""

    id: str
    agent: str
    app: str | None  # None: the run isn't about an app yet.
    kind: Kind
    text: str
    said: str  # The person's own words, which never change.
    by: str
    at: str
    run_id: str
    status: Status = "waiting"
    decided_by: str | None = None
    decided_at: str | None = None
    everywhere: bool = False
    client: bool = False  # Taught in work for a client, so it mustn't travel as is.
    repeats: int = 0  # How often it happened again after it was noted.
    key: str = ""  # What a program's check finds it by, when words differ.
    # Words that a program looks for in the agent's work. Plain text, any case.
    never: str = ""
    always: str = ""

    def reaches(self, app: str | None, run_id: str) -> bool:
        """Whether it counts in this run."""
        return (
            self.everywhere
            or self.run_id == run_id
            or (self.app is not None and self.app == app)
        )

    def applies(self, agent: str, app: str | None, run_id: str) -> bool:
        """Whether this agent has to read it in this run."""
        return (
            self.status == "approved"
            and self.agent == agent
            and self.reaches(app, run_id)
        )

    def where(self) -> str:
        """Where it counts, in words."""
        if self.everywhere:
            return "every run"
        return f"runs on {self.app}" if self.app else "this project's run only"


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
        everywhere: bool = False,
        client: bool = False,
        key: str = "",
    ) -> Lesson:
        """Note what was said. It waits until somebody approves it.

        When it is noted already, the older lesson counts that it happened again.
        A program's finding that somebody rejected isn't proposed a second time.
        """
        lessons = self.all()
        words = " ".join(said.split())
        for known in lessons:
            if (known.agent, known.kind) != (agent, kind):
                continue
            if not (known.reaches(app, run_id) or (everywhere and known.everywhere)):
                continue
            same = bool(key) and known.key == key
            if not same and " ".join(known.said.split()) != words:
                continue
            if known.status == "rejected":
                if key:
                    return known
                continue
            if known.status == "approved" or known.run_id != run_id:
                known = replace(known, repeats=known.repeats + 1)
                self._replace(known)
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
            everywhere=everywhere,
            client=client,
            key=key,
        )
        self._write([*lessons, lesson])
        return lesson

    def claim(self, run_id: str, app: str) -> None:
        """A new product became an app, so its lessons count for that app."""
        self._write(
            [
                (
                    replace(one, app=app)
                    if one.run_id == run_id and one.app is None
                    else one
                )
                for one in self.all()
            ]
        )

    def reword(self, lesson_id: str, text: str) -> None:
        """A clearer wording, while nobody has decided about the lesson."""
        lesson = self.get(lesson_id)
        words = " ".join(text.split())[:LONGEST_RULE]
        if lesson.status == "waiting" and words:
            self._replace(replace(lesson, text=words))

    def approve(
        self,
        lesson_id: str,
        by: str,
        at: str,
        text: str = "",
        everywhere: bool = False,
        never: str = "",
        always: str = "",
    ) -> Lesson:
        """From now on the agent reads it, in the person's wording if there is one.

        With `never` or `always`, a program also holds the agent's work to it.
        """
        lesson = self.get(lesson_id)
        words = " ".join(text.split())
        if len(words) > LONGEST_RULE:
            raise NotAllowedError(
                f"A lesson can have {LONGEST_RULE} characters at most."
            )
        travels = everywhere or lesson.everywhere
        if travels and lesson.client and words in ("", " ".join(lesson.said.split())):
            raise NotAllowedError(
                f"Lesson {lesson.id} comes from client work. To use it in every run, "
                "write it again in general words, without the client's details."
            )
        approved = replace(
            lesson,
            status="approved",
            text=words or lesson.text,
            everywhere=travels,
            never=never.strip()[:LONGEST_CHECK],
            always=always.strip()[:LONGEST_CHECK],
            decided_by=by,
            decided_at=at,
        )
        others = [
            one
            for one in self.all()
            if one.status == "approved"
            and one.agent == approved.agent
            and one.id != approved.id
            and (approved.everywhere or one.reaches(approved.app, approved.run_id))
        ]
        if len(others) >= MOST_PER_AGENT:
            raise NotAllowedError(
                f"{approved.agent} already has {MOST_PER_AGENT} lessons there. "
                "Reject one that matters less first."
            )
        self._replace(approved)
        return approved

    def reject(self, lesson_id: str, by: str, at: str) -> Lesson:
        """The agent won't read it. The record stays."""
        rejected = replace(
            self.get(lesson_id), status="rejected", decided_by=by, decided_at=at
        )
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


def broken_checks(
    lessons: Sequence[Lesson], texts: Mapping[str, str], finished: bool
) -> list[str]:
    """What a program's check of these lessons finds wrong in an agent's work.

    `texts` is what the agent wrote, by file. What must be there is asked only of
    finished work.
    """
    found = []
    for one in lessons:
        if one.never:
            wanted = one.never.casefold()
            where = [name for name, text in texts.items() if wanted in text.casefold()]
            if where:
                found.append(
                    f'Lesson {one.id}: never write "{one.never}". It is in {where[0]}.'
                )
        if (
            one.always
            and finished
            and texts
            and not any(one.always.casefold() in t.casefold() for t in texts.values())
        ):
            found.append(f'Lesson {one.id}: your work has to say "{one.always}".')
    return found


def read_lessons(data: bytes) -> list[Lesson]:
    """Turn the file into lessons, and refuse one that is damaged."""
    try:
        return [Lesson(**item) for item in json.loads(data)["lessons"]]
    except (ValueError, KeyError, TypeError) as error:
        raise RecordError(f"{LESSONS_FILE} is damaged: {error}") from error


def read_as(agent: str) -> str:
    """Where a run keeps what this agent was told, which stays as a record."""
    return f"lessons/{agent}.md"


def for_agent(
    lessons: Sequence[Lesson],
    agent: str,
    app: str | None,
    run_id: str,
    reviews: str | None = None,
) -> str:
    """The text that an agent reads before its work. Empty if there is nothing.

    A checking agent also gets the lessons of the agent it checks, so that
    somebody other than the maker looks whether they were followed.
    """
    mine = [lesson for lesson in lessons if lesson.applies(agent, app, run_id)]
    theirs = [
        lesson
        for lesson in lessons
        if reviews and lesson.kind == "avoid" and lesson.applies(reviews, app, run_id)
    ]
    if not (mine or theirs):
        return ""
    parts = [
        "# Lessons from people\n\nA person taught us these. They come before your "
        "usual habits. Never repeat a mistake that is listed here. If two disagree, "
        "follow the one with the higher number. A lesson never lets you skip a "
        "check, a gate or a security rule.\n"
    ]
    for title, kind in (("Do this", "avoid"), ("People liked this", "keep")):
        rules = [f"- {one.id}: {one.text}" for one in mine if one.kind == kind]
        if rules:
            parts.append(f"## {title}\n\n" + "\n".join(rules) + "\n")
    if theirs:
        listed = "\n".join(f"- {one.id}: {one.text}" for one in theirs)
        parts.append(
            f"## Check the {reviews} against these\n\nThe {reviews} was told the "
            "following. If its work breaks one, that is an issue that must be "
            f"fixed. Name the lesson's number in it.\n\n{listed}\n"
        )
    return "\n".join(parts)
