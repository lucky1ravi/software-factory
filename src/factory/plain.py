"""Why a run waits, and what each button does, in words for the person who decides.

A failed check is written for the agent that has to mend it. This says the same to
a person who never saw the code.
"""

from __future__ import annotations

from dataclasses import dataclass

from factory.findings import HIDDEN_FAILS
from factory.state import RunState

# What a check says, and what that means. The first few that fit are shown.
MEANINGS = (
    (
        HIDDEN_FAILS,
        "A held-back test fails. The Builder never sees these tests, so they show "
        "whether the change really works, and not only for the tests it saw.",
    ),
    (
        "isn't in the plan for this task",
        "A file was changed that the task didn't list.",
    ),
    ("This is a big change", "The change is too big to review well."),
    ("security check fails", "A security check found a serious weakness."),
    (
        "tests didn't run to the end",
        "The app's tests couldn't finish, so nothing is proved either way.",
    ),
    (" fails: ", "A test fails: the change doesn't do yet what it should."),
    (
        "more tests fail",
        "Several tests fail: the change doesn't do yet what it should.",
    ),
)
MOST_MEANINGS = 3
# How a check or a review says why it stopped, and the same for a person.
REASONS = (
    (
        "The same failure came back",
        "The {agent}'s work was turned down twice for the same reason, so the factory "
        "stopped instead of paying for the same try again.",
    ),
    (
        "It used all its tries",
        "The {agent} tried several times, and its work still doesn't pass the checks.",
    ),
    (
        "All rounds are used",
        "The {agent}'s work went to its reviewer and back as often as it may, and "
        "is still not accepted.",
    ),
    (
        "08-tasks.yaml can't be used",
        "The list of tasks can't be read, so nothing can be built from it.",
    ),
)
BROKEN = "The {agent} stopped before it handed over its work."

APPROVE = {
    "gate-0": "The first project is merged into the new app, and the work goes on.",
    "gate-1": "You agree on what will be built. No code is written before this.",
    "gate-2": "You agree on how it is built and what it may cost to run.",
    "gate-3": "This change is merged into your app, and the work goes on.",
    "gate-4": "The release plan and the last changes are merged. Nothing is put "
    "online: releasing is a separate step that you start yourself.",
}


@dataclass(frozen=True)
class Choice:
    """One button, and what happens when you press it."""

    name: str
    does: str


@dataclass(frozen=True)
class Why:
    """What happened, and what you can do about it."""

    happened: str
    choices: tuple[Choice, ...] = ()
    # Everyday work, such as a gate, needs no explaining unless somebody asks for it.
    routine: bool = False


def decision(agent: str, note: str) -> str:
    """What happened when a run stops for a decision, in one or two sentences."""
    said = next((text for start, text in REASONS if note.startswith(start)), BROKEN)
    meant = [meaning for sign, meaning in MEANINGS if sign in note]
    return " ".join([said.format(agent=agent), *meant[:MOST_MEANINGS]])


def happened(state: RunState, agent: str) -> str:
    """Why the run doesn't go on. `agent` names the one that it is about."""
    if state.status == "stopped":
        return "This run is stopped. Nothing more happens until you continue it."
    waiting = state.waiting
    if state.status != "waiting" or waiting is None:
        return ""
    match waiting.kind:
        case "gate":
            return "The work so far is ready. Nothing goes on until you approve it."
        case "answer" if waiting.what == "builder":
            return (
                f"The {agent} can't go on well without your answer. It can't change "
                "tests or the plan of tasks. If a test is wrong, change the request."
            )
        case "answer":
            return f"The {agent} can't go on well without your answer."
        case "decision":
            return decision(agent, waiting.note)
        case "plan":
            return "Your Claude plan is used up for now, so no agent can work."
        case "code" if state.app is None and waiting.note:
            return (
                "The last try to make this product's app failed. The reason is above."
            )
        case "code" if state.app is None:
            return "This is a new product, and it has no app for its code yet."
        case "code":
            return f"The factory doesn't know where the code of {state.app} is."
        case "agent":
            return f"The next agent, the {agent}, isn't built yet."
        case "earlier":
            return (
                "The design is ready. Tests and tasks wait until the milestone "
                "before this one is finished, so that they fit what was really built."
            )


def why(state: RunState, agent: str, may: frozenset[str]) -> Why | None:
    """The same, with what each thing that this person may do leads to."""
    said = happened(state, agent)
    if not said:
        return None
    kind = state.waiting.kind if state.status == "waiting" and state.waiting else ""
    choices: list[Choice] = []
    if "approve" in may:
        number = state.step.name.removeprefix("gate-")
        does = APPROVE.get(state.step.name, "The work goes on.")
        choices.append(Choice(f"Approve gate {number}", does))
        back = "You say what to change, and the agent that you pick does it again."
        choices.append(Choice("Send back", back))
    if "answer" in may:
        does = "Your answers count as decided, and the work goes on with them."
        choices.append(Choice("Answer", does))
    if "again" in may and kind == "plan":
        does = "Looks now whether the limit is free. You don't have to: it does itself."
        choices.append(Choice("Try now", does))
    elif "again" in may:
        how = (
            "It starts the same step again."
            if state.last_broke
            else f"The {agent} does it once more, with what you write as advice."
        )
        choices.append(Choice("Try again", f"{how} It costs part of the run's money."))
    if "create_app" in may:
        does = "Makes the app's repository, connects it, and the work goes on."
        choices.append(Choice("Create the app", does))
    if "resume" in may:
        does = "The run goes on from the step where it is."
        choices.append(Choice("Continue the run", does))
    if "change" in may:
        does = "The requirements change first, then everything after them is redone."
        choices.append(Choice("Change the request", does))
    if "limit" in may and "limit" in (state.stop_reason or ""):
        does = "Sets how much money this run may use. Then continue the run."
        choices.append(Choice("Set limit", does))
    if "stop" in may:
        does = "Nothing more is built. What is already merged stays."
        choices.append(Choice("Stop this run", does))
    asker = state.waiting.what if state.waiting else ""
    routine = kind == "gate" or (kind == "answer" and asker != "builder")
    return Why(said, tuple(choices), routine)
