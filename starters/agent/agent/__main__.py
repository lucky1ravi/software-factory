"""Ask the agent: python -m agent "How many days of leave?" --documents folder"""

from __future__ import annotations

import argparse
import json
import logging
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import anthropic

from agent.documents import document_tools
from agent.loop import run
from agent.settings import load_instructions, load_limits

log = logging.getLogger("agent")


def _ask(tool: str, given: Mapping[str, Any]) -> bool:
    log.info("\nThe agent wants to use %s with:\n%s", tool, json.dumps(given, indent=2))
    return input("Allow it? [y/N] ").strip().lower() == "y"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    parser = argparse.ArgumentParser(prog="agent")
    parser.add_argument("task")
    parser.add_argument("--documents", type=Path, required=True)
    parser.add_argument("--record", type=Path, default=Path("record.jsonl"))
    options = parser.parse_args()
    with options.record.open("a", encoding="utf-8") as file:

        def record(line: Mapping[str, Any]) -> None:
            now = datetime.now(UTC).isoformat()
            file.write(json.dumps({"time": now, **line}) + "\n")

        outcome = run(
            anthropic.Anthropic().messages,
            options.task,
            load_instructions(),
            document_tools(options.documents),
            _ask,
            load_limits(),
            record,
        )
    log.info("\n%s\n\n(%s, about US$%.4f)", outcome.text, outcome.status, outcome.usd)


if __name__ == "__main__":
    main()
