"""What a tool is. The agent can do nothing that no tool here offers."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any


class ToolError(Exception):
    """A tool can't do what it was asked. The model is told why."""


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    schema: Mapping[str, Any]
    run: Callable[[Mapping[str, Any]], str]
    # True for anything that changes something. A person approves every such call.
    changes: bool = False

    def offer(self) -> dict[str, Any]:
        """How the tool is described to the model."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": dict(self.schema),
        }
