"""Test agents that write documents, the way real work runs.

Each case gets a small factory of its own. A scripted client answers the agent's
questions, and knows only the facts in the case. A grader then looks for every known
point in the documents. Its evidence counts only when the program finds it there.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from factory.agent_tests import Case, CaseSet
from factory.checks import said
from factory.claude import ClaudeCode, Question
from factory.config import App, Factory, Workflow
from factory.desk import Desk, connect
from factory.engine import ANSWERS_FILE, MAP_FILE, REQUEST_FILE
from factory.errors import ConfigError
from factory.records import Records
from factory.routes import RouteStep
from factory.state import RunState
from factory.stepfolder import AgentResult

AT_ONCE = 3
# An agent may ask again when answers conflict, but not for ever.
MOST_REPLIES = 3
CLIENT_MODEL, GRADER_MODEL = "claude-haiku-5-5", "claude-sonnet-5-6"
CLIENT = "client"
MARKED = re.compile(r"^- Suggested: (.+)$", re.MULTILINE)
PLACE = re.compile(r"REQ-\d+|Must stay the same|Out of scope")

CLIENT_TEXT = """\
You play a client in a test. An analyst asks you numbered questions about your request.
Answer every question by its number, in plain words, with at most three sentences.
Use only the facts below. A question touches a fact when the question or its
suggestion is about the same thing. Then give that fact completely. When no fact touches
a question, answer exactly: Take your suggestion. Never mention a fact that no question
touches.

<facts>
{facts}
</facts>

<questions>
{questions}
</questions>
"""
GRADER_TEXT = """\
You grade a requirements document in a test. Be strict and exact.

First, look for every known point. It is found only if one or more requirements under
"## Requirements", together with their checks, say it completely. A hint doesn't count,
and neither does a line under "Later". A point that starts with "Left out:" is found
only if it stands under "## Out of scope". A point about something that stays as it is
may also stand under "## Must stay the same". Give the place: the ID of the requirement,
such as REQ-3, "Must stay the same" or "Out of scope". Copy the words from the document
that say it, exactly and in one piece. For a point that isn't found, leave both empty.

Then list everything in the requirements that nobody gave: an ability or a rule that
isn't in the request, the answers or the map of the app. Give the ID, and copy the words
that add it, exactly and in one piece. These aren't additions:
- other words for the same thing, or a detail that follows from what they said
- a check of what happens when something goes wrong
- a suggestion for a question that the client skipped, or answered with "Take your
  suggestion"
- a line that starts with "- Suggested:", and the rule that it describes, if the feature
  can't work without such a rule
An ability that the feature can do without is always an addition.

<known-points>
{points}
</known-points>

<request>
{request}
</request>

<answers>
{answers}
</answers>

<map-of-the-app>
{map}
</map-of-the-app>

<document>
{document}
</document>
"""


def _form(name: str, fields: Mapping[str, str]) -> dict[str, Any]:
    """A form with one list, in which every entry has the same fields."""
    entry = {
        "type": "object",
        "additionalProperties": False,
        "required": list(fields),
        "properties": {field: {"type": kind} for field, kind in fields.items()},
    }
    return {name: {"type": "array", "items": entry}}


def _object(properties: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": list(properties),
        "properties": properties,
    }


CLIENT_FORM = _object(_form("answers", {"number": "integer", "answer": "string"}))
GRADER_FORM = _object(
    _form(
        "points",
        {"number": "integer", "found": "boolean", "where": "string", "words": "string"},
    )
    | _form("added", {"where": "string", "words": "string", "what": "string"})
)


@dataclass(frozen=True)
class Bench:
    """What every case is played with."""

    factory: Factory
    workflow: Workflow
    apps: tuple[App, ...]
    claude: ClaudeCode
    out: Path

    def play_all(self, cases: CaseSet, max_usd: float) -> dict[str, Any]:
        """Play every case, a few at once, and stop when the money is used."""
        played: dict[str, Any] = {}
        waiting = list(cases.cases)
        while waiting and sum(entry["usd"] for entry in played.values()) < max_usd:
            now, waiting = waiting[:AT_ONCE], waiting[AT_ONCE:]
            with ThreadPoolExecutor(AT_ONCE) as pool:
                results = pool.map(lambda case: self.play(cases.agent, case), now)
            played |= {
                case.name: entry for case, entry in zip(now, results, strict=True)
            }
            if any(entry["refused"] for entry in played.values()):
                break
        return played

    def play(self, agent: str, case: Case) -> dict[str, Any]:
        """One case, from the request to the graded document."""
        records = Records(self.out / case.name / "runs")
        desk = connect(self.factory, self.workflow, self.apps, records)
        run = _open(desk, agent, case)
        sessions = self._work(desk, run, case)
        state, files = records.load(run), _documents(records.folder(run))
        grade = None
        if state.status == "done":
            sessions.append(self._grade(case, files))
            grade = sessions[-1].answer
        return {
            "status": state.status,
            "note": _note(state, sessions),
            "refused": not all(session.worth_a_retry for session in sessions),
            "usd": round(sum(session.usd for session in sessions), 4),
            "attempts": [asdict(attempt) for attempt in state.attempts],
            "files": files,
            "grade": grade,
        }

    def _work(self, desk: Desk, run: str, case: Case) -> list[AgentResult]:
        """Let the agent work and the client answer, until the run ends or waits."""
        sessions: list[AgentResult] = []
        replies = 0
        while True:
            state = desk.records.load(run)
            waiting = state.waiting
            if state.status == "ready":
                planned = desk.engine.plan(run, self.out / case.name / "step")
                if planned.folder:
                    sessions.append(self.claude.run(planned.folder))
                    planned.folder.write_result(sessions[-1])
                    desk.engine.save(run, planned.folder)
            elif waiting and waiting.kind == "answer" and replies < MOST_REPLIES:
                sessions.append(self._reply(case, waiting.note))
                replies += 1
                form = sessions[-1].answer
                if form is None:
                    return sessions
                lines = [f"{a['number']}: {a['answer']}" for a in form["answers"]]
                desk.people.answer(run, CLIENT, "\n".join(lines))
            else:
                return sessions

    def _reply(self, case: Case, questions: str) -> AgentResult:
        text = CLIENT_TEXT.format(facts=case.client, questions=questions)
        return self.claude.ask(Question(CLIENT_MODEL, text, CLIENT_FORM))

    def _grade(self, case: Case, files: Mapping[str, str]) -> AgentResult:
        points = enumerate(case.right["known"], 1)
        text = GRADER_TEXT.format(
            points="\n".join(f"{number}. {point}" for number, point in points),
            request=files[REQUEST_FILE],
            answers=files.get(ANSWERS_FILE, "There were no questions."),
            map=files.get(MAP_FILE, "The app doesn't exist yet."),
            document=files.get(case.right["document"], ""),
        )
        return self.claude.ask(Question(GRADER_MODEL, text, GRADER_FORM, usd=1.0))


def _open(desk: Desk, agent: str, case: Case) -> str:
    """Start a run that has only this agent's step, and gets the case's files."""
    limit = desk.flow.workflow.limits.runs["M"]
    state = RunState(
        run_id=f"test-{case.name}",
        started_by=CLIENT,
        started_at=desk.flow.now(),
        source="a test",
        limit_usd=limit.usd,
        limit_hours=limit.hours,
        route=[RouteStep("agent", agent)],
        size="M",
    )
    folder = desk.records.folder(state.run_id)
    for name, text in case.files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    desk.flow.settle(state, folder)
    desk.records.save(state)
    return state.run_id


def _documents(folder: Path) -> dict[str, str]:
    """Every document of a run, by name."""
    return {
        path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted(folder.rglob("*.md"))
    }


def _note(state: RunState, sessions: Sequence[AgentResult]) -> str:
    """What went wrong, for a case that didn't finish."""
    waits = state.waiting.note if state.waiting else state.stop_reason
    reasons = [session.problem for session in sessions] + [waits]
    return " ".join(dict.fromkeys(reason for reason in reasons if reason))


@dataclass(frozen=True)
class CaseScore:
    """What one case brought."""

    name: str
    finished: bool
    known: int
    missing: tuple[str, ...]
    hidden: tuple[str, ...]
    needless: tuple[str, ...]
    usd: float
    tries: int
    note: str


@dataclass(frozen=True)
class WrittenReport:
    """The scores of all cases."""

    cases: tuple[CaseScore, ...]
    left: tuple[str, ...]
    ready_when: Mapping[str, float]

    @property
    def share(self) -> float:
        """The share of all known points that the documents have."""
        known = sum(case.known for case in self.cases)
        return 1 - sum(len(case.missing) for case in self.cases) / known if known else 0

    @property
    def ready(self) -> bool:
        """Whether every pass mark is reached, in every case."""
        hidden = sum(len(case.hidden) for case in self.cases)
        return (
            not self.left
            and all(case.finished for case in self.cases)
            and self.share >= self.ready_when["known"]
            and hidden <= self.ready_when["hidden"]
        )

    def text(self) -> str:
        """The report in plain words."""
        known = sum(case.known for case in self.cases)
        found = known - sum(len(case.missing) for case in self.cases)
        lines = [
            f"known points: {found} of {known}, {self.share:.0%} "
            f"(needs {self.ready_when['known']:.0%})",
            f"finished: {sum(case.finished for case in self.cases)} of "
            f"{len(self.cases) + len(self.left)}",
            f"added without a mark: {sum(len(case.hidden) for case in self.cases)} "
            f"(at most {self.ready_when['hidden']:g})",
            "marked for a person to check, but not needed: "
            f"{sum(len(case.needless) for case in self.cases)}",
            f"used: US${sum(case.usd for case in self.cases):.2f}",
        ]
        for case in self.cases:
            lines.append(
                f"- {case.name}: {case.known - len(case.missing)} of {case.known}, "
                f"{case.tries} sessions, US${case.usd:.2f}{case.note}"
            )
            lines += [f"    missing: {point}" for point in case.missing]
            lines += [f"    added without a mark: {what}" for what in case.hidden]
            lines += [f"    not needed: {what}" for what in case.needless]
        lines += [f"- {name}: not played" for name in self.left]
        return "\n".join(lines)


def score_written(cases: CaseSet, played: Mapping[str, Any]) -> WrittenReport:
    """Score what was played. Evidence that isn't in the document counts as missing."""
    unknown = played.keys() - {case.name for case in cases.cases}
    if unknown:
        raise ConfigError(f"These answers belong to no case: {sorted(unknown)}")
    scores = [
        _score(case, played[case.name]) for case in cases.cases if case.name in played
    ]
    left = tuple(case.name for case in cases.cases if case.name not in played)
    return WrittenReport(tuple(scores), left, cases.ready_when)


def _score(case: Case, entry: Mapping[str, Any]) -> CaseScore:
    points: Sequence[str] = case.right["known"]
    document = entry["files"].get(case.right["document"], "")
    grade = entry["grade"] or {"points": [], "added": []}
    found = {
        point["number"]
        for point in grade["points"]
        if point["found"] and _proven(point, document)
    }
    finished = entry["status"] == "done" and entry["grade"] is not None
    added: Sequence[Mapping[str, Any]] = grade["added"]
    return CaseScore(
        name=case.name,
        finished=finished,
        known=len(points),
        missing=tuple(p for number, p in enumerate(points, 1) if number not in found),
        hidden=tuple(_line(item) for item in added if not _marked(item, document)),
        needless=tuple(_line(item) for item in added if _marked(item, document)),
        usd=entry["usd"],
        tries=len(entry["attempts"]),
        note="" if finished else f", not finished: {entry['note']}",
    )


def _marked(item: Mapping[str, Any], document: str) -> bool:
    """Whether an addition stands on a line that a person gets to check."""
    return any(said(item["words"], line) for line in MARKED.findall(document))


def _line(item: Mapping[str, Any]) -> str:
    return f"{item['where']}: {item['what']} ({item['words']})"


def _proven(point: Mapping[str, Any], document: str) -> bool:
    """Whether the words really stand in the places that the grader names."""
    places = PLACE.findall(point["where"])
    return said(point["words"], "\n".join(_under(p, document) for p in places))


def _under(heading: str, document: str) -> str:
    """A heading and the text under it, up to the next heading."""
    pattern = rf"^#+ {heading}\b.*?(?=^#|\Z)"
    found = re.search(pattern, document, re.MULTILINE | re.DOTALL)
    return found[0] if found else ""
