"""The folder that one agent works in: only its own inputs, and nothing else."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from factory.errors import RecordError

LINK = "link"
EMPTY = hashlib.sha256(b"").hexdigest()


@dataclass(frozen=True)
class StepOrder:
    """Everything needed to start one agent, on this machine or another."""

    run_id: str
    agent: str
    token: str
    model: str
    turns: int
    usd: float
    seconds: int
    tools: tuple[str, ...]
    form: str
    prompt: str


@dataclass(frozen=True)
class AgentResult:
    """How one session ended."""

    ok: bool
    usd: float = 0.0
    turns: int = 0
    session: str | None = None
    answer: dict[str, Any] | None = None
    problem: str | None = None
    worth_a_retry: bool = True
    plan_used_up: bool = False
    links: tuple[str, ...] = ()
    models: tuple[str, ...] = ()


@dataclass(frozen=True)
class Changes:
    """What an agent did to the files in its folder."""

    written: tuple[str, ...]
    removed: tuple[str, ...]
    links: tuple[str, ...]
    new_and_empty: tuple[str, ...] = ()

    def inside(self, allowed: Iterable[str]) -> list[str]:
        """The new and changed files that are on the agent's list."""
        patterns = tuple(allowed)
        return [path for path in self.written if matches(path, patterns)]

    def outside(self, allowed: Iterable[str]) -> list[str]:
        """Every change that isn't on the agent's list. Links never are.

        New files without content don't count. On Linux, Claude Code itself leaves
        some behind when it protects its login, such as `.env` and `package.json`.
        """
        patterns = tuple(allowed)
        touched = (*self.written, *self.removed)
        strays = (path for path in touched if path not in self.new_and_empty)
        return [*self.links, *(p for p in strays if not matches(p, patterns))]


def matches(path: str, patterns: Iterable[str]) -> bool:
    """Match a path. One star stays in a folder, and two stars go deeper."""
    for pattern in patterns:
        parts = re.split(r"(\*\*|\*)", pattern)
        regex = "".join(
            {"**": ".*", "*": "[^/]*"}.get(part, re.escape(part)) for part in parts
        )
        if re.fullmatch(regex, path):
            return True
    return False


def snapshot(folder: Path) -> dict[str, str]:
    """A fingerprint of every file, so that any change shows up."""
    found = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder).as_posix()
        if path.is_symlink():
            found[name] = LINK
        elif path.is_file():
            found[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


class StepFolder:
    """One step on disk: the order, the work folder and the result."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.work = path / "work"

    def prepare(
        self,
        order: StepOrder,
        inputs: Mapping[str, Path],
        drafts: Mapping[str, Path] | None = None,
    ) -> None:
        """Start from an empty folder, with copies of the agent's inputs.

        `drafts` are its own files from a hand-over that failed. They come after the
        snapshot, so that they count as its work even if it leaves them as they are.
        """
        if self.path.exists():
            shutil.rmtree(self.path)
        self.work.mkdir(parents=True)
        self._copy(inputs)
        self._write("order.json", asdict(order))
        self._write("before.json", snapshot(self.work))
        self._copy(drafts or {})

    def order(self) -> StepOrder:
        """Read the order back."""
        data = self._read("order.json")
        try:
            return StepOrder(**{**data, "tools": tuple(data["tools"])})
        except (KeyError, TypeError) as error:
            raise RecordError(f"order.json is damaged: {error}") from error

    def write_result(self, result: AgentResult) -> None:
        """Keep how the session ended. Links are written down, then removed.

        Moving the folder to the next machine would follow a link, and bring back
        a file from outside the folder under an allowed name.
        """
        links = self._links()
        for name in links:
            (self.work / name).unlink()
        self._write("result.json", asdict(replace(result, links=links)))

    def result(self) -> AgentResult | None:
        """How the session ended, or None when it never reported back."""
        if not (self.path / "result.json").is_file():
            return None
        data = self._read("result.json")
        try:
            lists = {name: tuple(data[name]) for name in ("links", "models")}
            return AgentResult(**{**data, **lists})
        except (KeyError, TypeError) as error:
            raise RecordError(f"result.json is damaged: {error}") from error

    def changes(self) -> Changes:
        """Compare the work folder with how it started."""
        before, after = self._read("before.json"), snapshot(self.work)
        result = self.result()
        return Changes(
            written=tuple(
                name
                for name, mark in after.items()
                if mark != LINK and before.get(name) != mark
            ),
            removed=tuple(name for name in before if name not in after),
            links=(*(result.links if result else ()), *self._links()),
            new_and_empty=tuple(
                name
                for name, mark in after.items()
                if mark == EMPTY and name not in before
            ),
        )

    def fingerprints(self, names: Iterable[str]) -> dict[str, str]:
        """The fingerprints of these files as they are now."""
        marks = snapshot(self.work)
        return {name: marks[name] for name in names}

    def _copy(self, files: Mapping[str, Path]) -> None:
        for name, source in files.items():
            target = self.work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)

    def _links(self) -> tuple[str, ...]:
        return tuple(name for name, mark in snapshot(self.work).items() if mark == LINK)

    def _write(self, name: str, data: Mapping[str, Any]) -> None:
        text = json.dumps(data, indent=1) + "\n"
        (self.path / name).write_text(text, encoding="utf-8")

    def _read(self, name: str) -> dict[str, Any]:
        path = self.path / name
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise RecordError(f"Can't read {path}: {error}") from error
        if not isinstance(data, dict):
            raise RecordError(f"{path} must hold one object")
        return data
