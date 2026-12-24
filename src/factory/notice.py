"""A short message for Teams when a run waits for a person.

It says which run waits and for what, with a link. Nothing else of the run goes out.
"""

from __future__ import annotations

from typing import Any

from factory.config import Workflow
from factory.state import RunState

CARD = "application/vnd.microsoft.card.adaptive"
WAITS_FOR = {
    "answer": "your answers to some questions",
    "decision": "your decision",
    "code": "you, to set up the app's code",
}


def teams_message(
    state: RunState, workflow: Workflow, link: str
) -> dict[str, Any] | None:
    """What to send to a Teams workflow, or None if nobody has to do anything."""
    waiting = state.waiting
    if state.status != "waiting" or waiting is None:
        return None
    if waiting.kind == "gate":
        wanted = f"your approval at {workflow.gates[waiting.what].title}"
    elif waiting.kind in WAITS_FOR:
        wanted = WAITS_FOR[waiting.kind]
    else:
        return None
    body = [
        {"type": "TextBlock", "weight": "Bolder", "text": "The factory waits for you"},
        {"type": "TextBlock", "wrap": True, "text": f"Run {state.run_id}: {wanted}."},
    ]
    open_it = {"type": "Action.OpenUrl", "title": "Open", "url": link}
    content = {"type": "AdaptiveCard", "version": "1.4", "body": body}
    content["actions"] = [open_it]
    return {
        "type": "message",
        "attachments": [{"contentType": CARD, "content": content}],
    }
