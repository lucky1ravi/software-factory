"""Read the short commands that people type, such as `/approve gate-1`."""

from __future__ import annotations

import re
from dataclasses import dataclass

from factory.errors import NotAllowedError
from factory.lessons import Kind
from factory.people import People

NAMES = (
    "approve|send-back|change|answer|again|stop|resume|limit|good|wrong|lesson|known|"
    "new-app|documents"
)
COMMAND = re.compile(rf"\s*/({NAMES})\b[ \t]*(.*)", re.DOTALL)
HELP = (
    "Commands: `/approve gate-1`, `/send-back gate-1 what to change`, "
    "`/change what you want different now`, "
    "`/answer your answer`, `/again your advice`, `/stop`, `/stop all`, "
    "`/resume`, `/resume all`, `/new-app page Loan Calculator` "
    "(or `web`, `android` or `any`), "
    "`/documents` (writes the design documents of an earlier request), "
    "`/limit 60`, "
    "`/good builder: what you liked`, "
    "`/wrong builder: what was wrong`, `/lesson approve L1`, "
    "`/lesson reject L1`, `/lesson same L5 L1`, `/known off K5`, `/known on K5`."
)


@dataclass(frozen=True)
class Command:
    """A command and everything written after it."""

    name: str
    rest: str


def read_command(text: str) -> Command | None:
    """Find a command at the start of a comment. Other comments are just talk."""
    found = COMMAND.match(text)
    return Command(found[1], found[2].strip()) if found else None


def carry_out(people: People, run_id: str, by: str, command: Command) -> str:
    """Do what the command says, and return what to reply."""
    # What follows may also start on the next line.
    first, *more = command.rest.split(maxsplit=1) or [""]
    rest = "".join(more)
    match command.name:
        case "approve":
            return people.approve(run_id, _gate(first), by, rest)
        case "send-back":
            return people.send_back(run_id, _gate(first), by, rest)
        case "change":
            return people.change(run_id, by, command.rest)
        case "answer":
            return people.answer(run_id, by, command.rest)
        case "again":
            return people.again(run_id, by, command.rest)
        case "stop" if first == "all":
            return people.stop_all(by, rest)
        case "stop":
            return people.stop(run_id, by, command.rest)
        case "resume" if first == "all":
            return people.resume_all(by)
        case "resume":
            return people.resume(run_id, by, command.rest)
        case "new-app":
            return people.new_app(run_id, by, command.rest)
        case "documents":
            return people.write_documents(run_id, by)
        case "limit":
            return people.set_limit(run_id, by, _amount(first))
        case "good" | "wrong":
            agent, _, words = command.rest.partition(":")
            kind: Kind = "keep" if command.name == "good" else "avoid"
            return people.feedback(run_id, by, kind, agent.strip(), words.strip())
        case "lesson":
            return _lesson(people, run_id, by, first, rest.strip())
        case "known":
            number = rest.strip()
            if first not in ("on", "off") or not re.fullmatch(r"[Kk]\d+", number):
                raise NotAllowedError(f"Which known mistake? {HELP}")
            return people.switch_known(run_id, by, number.upper(), first == "on")
    raise NotAllowedError(HELP)


def _lesson(people: People, run_id: str, by: str, what: str, rest: str) -> str:
    """`approve L3 [--all] [new wording]`, `reject L3` or `same L5 L3`.

    --all means every app. `same` says that L5 is the same mistake as L3.

    Lines below, such as `never: TODO` and `always: Out of scope`, set what a program
    checks in the agent's work.
    """
    head, *more = rest.splitlines() or [""]
    checks = dict(
        (name.strip().lower(), value.strip())
        for name, _, value in (line.partition(":") for line in more)
    )
    lesson_id, _, words = head.partition(" ")
    if not re.fullmatch(r"[Ll]\d+", lesson_id):
        raise NotAllowedError(f"Which lesson? {HELP}")
    if what == "reject":
        return people.reject_lesson(run_id, by, lesson_id)
    if what == "same":
        return people.same_lesson(run_id, by, lesson_id, words.strip())
    if what != "approve":
        raise NotAllowedError(HELP)
    words = words.strip()
    first, _, others = words.partition(" ")
    everywhere = first == "--all"
    return people.approve_lesson(
        run_id,
        by,
        lesson_id,
        others.strip() if everywhere else words,
        everywhere,
        never=checks.get("never", ""),
        always=checks.get("always", ""),
    )


def _gate(word: str) -> str:
    if not re.fullmatch(r"gate-\d+", word):
        raise NotAllowedError(f"Which gate? {HELP}")
    return word


def _amount(word: str) -> float:
    try:
        return float(word.removeprefix("US").removeprefix("$"))
    except ValueError as error:
        raise NotAllowedError(f"Which amount in US dollars? {HELP}") from error
