"""Turn what a person pressed into the command that the factory understands."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from factory import creating
from factory.commands import read_command
from factory.errors import NotAllowedError
from factory.lessons import LONGEST_RULE

Name = Literal[
    "approve",
    "send-back",
    "change",
    "answer",
    "again",
    "stop",
    "resume",
    "limit",
    "new-app",
    "documents",
]
# A comment on GitHub can hold 65,536 characters.
LONGEST = 20_000


class DecisionError(Exception):
    """Something is missing, or can't be sent."""


@dataclass(frozen=True)
class Decision:
    """What a person decided about one run."""

    command: Name
    text: str = ""
    gate: str = ""
    agent: str = ""


def command_line(decision: Decision) -> str:
    """The comment to write on the run's issue."""
    # Some people type the command into the box. Written twice, it isn't understood.
    typed = rf"\A(?:/{re.escape(decision.command)}(?=\s|\Z)\s*)+"
    text = re.sub(typed, "", decision.text.strip())
    if len(text) > LONGEST:
        raise DecisionError("That text is too long.")
    match decision.command:
        case "approve":
            line = f"/approve {_gate(decision.gate)} {' '.join(text.split())}".strip()
        case "send-back":
            if not text:
                raise DecisionError("Say what should change.")
            to = f"{decision.agent}: " if decision.agent else ""
            line = f"/send-back {_gate(decision.gate)} {to}{text}"
        case "change":
            if not text:
                raise DecisionError("Say what you want different.")
            line = f"/change {text}"
        case "answer":
            if not text:
                raise DecisionError("Write your answer first.")
            line = f"/answer {text}"
        case "again":
            line = f"/again {text}".strip()
        case "stop":
            # "/stop all ..." stops every run, so a reason must not start like that.
            if text.split(" ", 1)[0].lower() == "all":
                text = f"Reason: {text}"
            line = f"/stop {text}".strip()
        case "resume":
            if text and not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", text):
                raise DecisionError("That isn't an app's name.")
            if text.lower() == "all":
                raise DecisionError("That isn't an app's name.")
            line = f"/resume {text}".strip()
        case "new-app":
            try:
                app = creating.typed(text)
            except NotAllowedError as error:
                raise DecisionError(str(error)) from error
            line = f"/new-app {app.kind} {app.name}"
        case "documents":
            line = "/documents"
        case "limit":
            if not re.fullmatch(r"\d{1,5}(\.\d{1,2})?", text):
                raise DecisionError("Give the new limit as a number of US dollars.")
            line = f"/limit {text}"
    if read_command(line) is None:
        raise DecisionError("The factory wouldn't understand that.")
    return line


def feedback_line(good: bool, agent: str, text: str) -> str:
    """Praise or a fault about one agent's work."""
    words = " ".join(text.split())
    if not words:
        raise DecisionError("Say what was good or wrong.")
    if len(words) > LONGEST:
        raise DecisionError("That text is too long.")
    return f"/{'good' if good else 'wrong'} {agent}: {words}"


def lesson_line(
    lesson_id: str,
    approve: bool,
    text: str,
    everywhere: bool,
    never: str = "",
    always: str = "",
    same_as: str = "",
) -> str:
    """The decision about one lesson."""
    if same_as:
        return f"/lesson same {lesson_id} {same_as}"
    words = " ".join(text.split())
    if len(words) > LONGEST_RULE:
        raise DecisionError(f"A lesson can have {LONGEST_RULE} characters at most.")
    if not approve:
        return f"/lesson reject {lesson_id}"
    parts = [f"/lesson approve {lesson_id}", "--all" if everywhere else "", words]
    checks = [
        f"{name}: {' '.join(value.split())}"
        for name, value in (("never", never), ("always", always))
        if value.strip()
    ]
    return "\n".join([" ".join(filter(None, parts)), *checks])


def stop_all_line(reason: str) -> str:
    """The big stop button."""
    return f"/stop all {reason.strip()[:LONGEST]}".strip()


def _gate(word: str) -> str:
    if not re.fullmatch(r"gate-\d+", word):
        raise DecisionError("Which gate?")
    return word
