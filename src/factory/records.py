"""The folder that keeps every run. Nothing here ever deletes a run."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from factory.errors import RecordError
from factory.state import RunState

RUN_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
STATE_FILE = "state.json"
STOP_FILE = "STOP.json"
# The known mistakes that an approver has switched off, with who and when.
KNOWN_OFF_FILE = "known-off.json"


@dataclass(frozen=True)
class StopOrder:
    """Someone has stopped every run."""

    by: str
    at: str
    reason: str


class Records:
    """Reads and writes run folders under one root."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def folder(self, run_id: str) -> Path:
        """The folder of one run. The name check keeps paths inside the root."""
        if not RUN_ID.fullmatch(run_id):
            raise RecordError(f"Not a valid run name: {run_id!r}")
        return self.root / run_id

    def memory(self, app: str) -> Path:
        """What an approved plan says every later run on this app must know."""
        return self.root / "memory" / f"{app.lower().replace(' ', '-')}.md"

    def work(self, state: RunState) -> Path:
        """Where the run's files of the work in hand are: its folder, or one app's."""
        return self.folder(state.run_id) / state.part

    def exists(self, run_id: str) -> bool:
        """Whether this run has a record."""
        return (self.folder(run_id) / STATE_FILE).is_file()

    def load(self, run_id: str) -> RunState:
        """Read one run."""
        path = self.folder(run_id) / STATE_FILE
        if not path.is_file():
            raise RecordError(f"There is no run called {run_id}")
        return RunState.from_json(_read(path))

    def save(self, state: RunState) -> None:
        """Write one run."""
        _write(self.folder(state.run_id) / STATE_FILE, state.to_json())

    def all(self) -> list[RunState]:
        """Every run, oldest first."""
        paths = self.root.glob(f"*/{STATE_FILE}")
        states = [RunState.from_json(_read(path)) for path in paths]
        return sorted(states, key=lambda state: state.started_at)

    def starting_with(self, prefix: str) -> list[str]:
        """The names of all runs that start with this, such as an issue number."""
        return [s.run_id for s in self.all() if s.run_id.startswith(prefix)]

    def stop_order(self) -> StopOrder | None:
        """The order that stops everything, if there is one."""
        path = self.root / STOP_FILE
        return StopOrder(**_read(path)) if path.is_file() else None

    def order_stop(self, order: StopOrder) -> None:
        """Stop every run before its next step."""
        _write(self.root / STOP_FILE, asdict(order))

    def lift_stop(self) -> None:
        """Let runs go on again."""
        (self.root / STOP_FILE).unlink(missing_ok=True)

    def known_off(self) -> dict[str, Any]:
        """The known mistakes that are switched off, by number."""
        path = self.root / KNOWN_OFF_FILE
        return _read(path) if path.is_file() else {}

    def switch_known(self, number: str, on: bool, by: str, at: str) -> None:
        """Switch one known mistake off, or on again."""
        off = self.known_off()
        if on:
            off.pop(number, None)
        else:
            off[number] = {"by": by, "at": at}
        _write(self.root / KNOWN_OFF_FILE, off)


def _read(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RecordError(f"Can't read {path}: {error}") from error
    if not isinstance(data, dict):
        raise RecordError(f"{path} must hold one object")
    return data


def _write(path: Path, data: dict[str, Any]) -> None:
    # A crash halfway through must not leave half a file behind.
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_name(f"{path.name}.new")
    draft.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    draft.replace(path)
