"""The agent: ask the model, run the tools that it names, and stop at the limits.

The rules that matter are kept by this program, not by the model: which tools exist,
that a person approves a change, and how long and how dear a run may get.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from agent.tools import Tool, ToolError


class Model(Protocol):
    """`anthropic.Anthropic().messages`, or a stand-in for tests."""

    @property
    def create(self) -> Callable[..., Any]: ...


@dataclass(frozen=True)
class Limits:
    model: str
    input_usd_per_million: float
    output_usd_per_million: float
    turns: int
    usd: float
    reply_tokens: int
    result_characters: int


@dataclass(frozen=True)
class Call:
    tool: str
    approved: bool
    failed: bool


@dataclass(frozen=True)
class Outcome:
    status: str  # done, refused or limit
    text: str
    calls: tuple[Call, ...]
    usd: float


Approve = Callable[[str, Mapping[str, Any]], bool]
# What happened, without the words of the task or of any document.
Record = Callable[[Mapping[str, Any]], None]


def run(
    model: Model,
    task: str,
    instructions: str,
    tools: Sequence[Tool],
    approve: Approve,
    limits: Limits,
    record: Record,
) -> Outcome:
    named = {tool.name: tool for tool in tools}
    messages: list[dict[str, Any]] = [{"role": "user", "content": task}]
    calls: list[Call] = []
    spent = 0.0
    text = ""
    # The money limit is checked before each call, so a run can pass it by one call.
    for _ in range(limits.turns):
        if spent >= limits.usd:
            break
        reply = model.create(
            model=limits.model,
            max_tokens=limits.reply_tokens,
            system=instructions,
            tools=[tool.offer() for tool in tools],
            messages=list(messages),
        )
        spent += _cost(reply.usage, limits)
        record({"event": "reply", "stop": reply.stop_reason, "usd": round(spent, 6)})
        text = "".join(block.text for block in reply.content if block.type == "text")
        if reply.stop_reason == "refusal":
            return Outcome("refused", text, tuple(calls), spent)
        if reply.stop_reason != "tool_use":
            status = "done" if reply.stop_reason == "end_turn" else "limit"
            return Outcome(status, text, tuple(calls), spent)
        results = []
        for block in reply.content:
            if block.type != "tool_use":
                continue
            call, answer = _use(block, named, approve, limits)
            calls.append(call)
            record({"event": "tool", **vars(call)})
            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": answer,
                    "is_error": call.failed,
                }
            )
        # The reply goes back exactly as it came: the model needs it unchanged.
        messages.append({"role": "assistant", "content": reply.content})
        messages.append({"role": "user", "content": results})
    return Outcome("limit", text, tuple(calls), spent)


def _cost(usage: Any, limits: Limits) -> float:
    return (
        float(
            usage.input_tokens * limits.input_usd_per_million
            + usage.output_tokens * limits.output_usd_per_million
        )
        / 1_000_000
    )


def _use(
    block: Any, named: Mapping[str, Tool], approve: Approve, limits: Limits
) -> tuple[Call, str]:
    tool = named.get(block.name)
    if tool is None:
        return Call(block.name, False, True), "There is no such tool."
    if tool.changes and not approve(tool.name, block.input):
        words = "A person didn't approve this. Don't try it again."
        return Call(tool.name, False, True), words
    try:
        answer = tool.run(block.input)
    except (ToolError, OSError) as error:
        return Call(tool.name, True, True), str(error)
    if len(answer) > limits.result_characters:
        answer = answer[: limits.result_characters] + "\n[Cut here: too long.]"
    return Call(tool.name, True, False), answer
