"""Read the short commands that people type, such as `/approve gate-1`."""

from __future__ import annotations

import re
from dataclasses import dataclass

from factory.errors import NotAllowedError
from factory.people import People

NAMES = "approve|send-back|answer|again|stop|resume|limit"
COMMAND = re.compile(rf"\s*/({NAMES})\b[ \t]*(.*)", re.DOTALL)
HELP = (
    "Commands: `/approve gate-1`, `/send-back gate-1 what to change`, "
    "`/answer your answer`, `/again your advice`, `/stop`, `/stop all`, "
    "`/resume`, `/resume all`, `/limit 60`."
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
    first, _, rest = command.rest.partition(" ")
    match command.name:
        case "approve":
            return people.approve(run_id, _gate(first), by)
        case "send-back":
            return people.send_back(run_id, _gate(first), by, rest)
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
        case "limit":
            return people.set_limit(run_id, by, _amount(first))
    raise NotAllowedError(HELP)


def _gate(word: str) -> str:
    if not re.fullmatch(r"gate-\d+", word):
        raise NotAllowedError(f"Which gate? {HELP}")
    return word


def _amount(word: str) -> float:
    try:
        return float(word.removeprefix("US").removeprefix("$"))
    except ValueError as error:
        raise NotAllowedError(f"Which amount in US dollars? {HELP}") from error
