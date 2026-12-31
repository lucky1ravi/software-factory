"""Reads limits.yaml: the model, its prices and where a run stops."""

from __future__ import annotations

from pathlib import Path

import yaml

from agent.loop import Limits

HOME = Path(__file__).resolve().parent.parent


def load_limits(path: Path = HOME / "limits.yaml") -> Limits:
    return Limits(**yaml.safe_load(path.read_text(encoding="utf-8")))


def load_instructions() -> str:
    return (HOME / "agent" / "instructions.md").read_text(encoding="utf-8")
