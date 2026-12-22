"""Build each worker file from the agent's instructions, so there is one text."""

from __future__ import annotations

from pathlib import Path

import yaml

from factory.config import AgentSpec, Factory
from factory.errors import ConfigError


def split_skill(text: str) -> tuple[dict[str, str], str]:
    """Separate a SKILL.md file into its header and its instructions."""
    parts = text.split("---\n", 2)
    if len(parts) != 3 or parts[0].strip():
        raise ConfigError("SKILL.md must start with a header between --- lines")
    header = yaml.safe_load(parts[1])
    if not isinstance(header, dict) or {"name", "description"} - header.keys():
        raise ConfigError("The SKILL.md header needs a name and a description")
    return header, parts[2].strip() + "\n"


def worker_text(spec: AgentSpec, skill: str) -> str:
    """The worker file: the same instructions, plus model, tools and turns."""
    header, body = split_skill(skill)
    fields = {
        "name": spec.name,
        "description": header["description"],
        "model": spec.model,
        "tools": ", ".join(spec.tools),
        "maxTurns": spec.turns,
    }
    front = yaml.safe_dump(fields, sort_keys=False, width=10_000)
    return f"---\n{front}---\n\n{body}"


def worker_files(factory: Factory) -> dict[Path, str]:
    """What every worker file should say, for each agent with instructions."""
    files = {}
    for name, spec in factory.agents.items():
        skill = factory.home / "skills" / name / "SKILL.md"
        if skill.is_file():
            text = worker_text(spec, skill.read_text(encoding="utf-8"))
            files[factory.home / "agents" / f"{name}.md"] = text
    return files


def out_of_date(factory: Factory) -> list[Path]:
    """Worker files that don't match their instructions."""
    return [
        path
        for path, text in worker_files(factory).items()
        if not path.is_file() or path.read_text(encoding="utf-8") != text
    ]
