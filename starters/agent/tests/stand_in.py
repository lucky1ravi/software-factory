"""A stand-in for the model, so that tests need no key and cost nothing."""

from __future__ import annotations

from collections.abc import Mapping
from types import SimpleNamespace
from typing import Any

from agent.loop import Limits

LIMITS = Limits("stand-in", 2.0, 10.0, 5, 0.5, 1000, 200)


def says(text: str, stop: str = "end_turn", tokens: int = 100) -> SimpleNamespace:
    block = SimpleNamespace(type="text", text=text)
    return _reply([block], stop, tokens)


def uses(name: str, given: Mapping[str, Any], tokens: int = 100) -> SimpleNamespace:
    block = SimpleNamespace(type="tool_use", id=f"call-{name}", name=name, input=given)
    return _reply([block], "tool_use", tokens)


def _reply(content: list[Any], stop: str, tokens: int) -> SimpleNamespace:
    usage = SimpleNamespace(input_tokens=tokens, output_tokens=tokens)
    return SimpleNamespace(content=content, stop_reason=stop, usage=usage)


class StandIn:
    def __init__(self, *replies: SimpleNamespace) -> None:
        self.replies = list(replies)
        self.requests: list[dict[str, Any]] = []

    def create(self, **request: Any) -> SimpleNamespace:
        self.requests.append(request)
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
