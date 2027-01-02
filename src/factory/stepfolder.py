"""The folder that one agent works in: only its own inputs, and nothing else."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from factory.code import CodeOrder, TestRun
from factory.errors import RecordError
from factory.infrastructure import ServerPlan
from factory.packages import safe_lock
from factory.scan import Scan, Scans, to_json
from factory.screens import ScreenLook

LINK = "link"
# The folder with the app's code, inside the agent's own folder.
APP = "app"
CHECKED = "checked.json"
EMPTY = hashlib.sha256(b"").hexdigest()


@dataclass(frozen=True)
class StepOrder:
    """Everything needed to start one agent, on this machine or another."""

    run_id: str
    agent: str
    token: str
    model: str
    usd: float
    # What the session counts as if it never says what it used.
    counts_usd: float
    seconds: int
    tools: tuple[str, ...]
    form: str
    prompt: str
    code: CodeOrder | None = None
    # What the agent is told when it is started once more, after a browser has looked at
    # its page. Empty for all others.
    again: str = ""
    # How often a second reader reads the documents. 0 is as often as usual.
    readings: int = 0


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
    # What it tried and wasn't allowed to do.
    denied: tuple[str, ...] = ()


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
            found[name] = fingerprint(path)
    return found


def fingerprint(path: Path) -> str:
    """A short text that changes whenever the file's content changes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


class StepFolder:
    """One step on disk: the order, the work folder and the result."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.work = path / "work"
        # The app's code as the step starts, and what the agent changed in it.
        self.archive = path / "code.tgz"
        self.app = self.work / APP
        self.patches = path / "patches"
        self.draft = path / "draft.patch"
        self.patch = path / "app.patch"
        # Goes to another machine than the agent's.
        self.hidden = path.with_name(f"{path.name}-hidden")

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
        for old in (self.path, self.hidden):
            shutil.rmtree(old, ignore_errors=True)
        self.work.mkdir(parents=True)
        self._copy(inputs)
        self._write("order.json", asdict(order))
        self._write("before.json", snapshot(self.work))
        self._copy(drafts or {})

    def order(self) -> StepOrder:
        """Read the order back."""
        data = self._read("order.json")
        try:
            code = CodeOrder.from_json(data["code"]) if data["code"] else None
            return StepOrder(**{**data, "tools": tuple(data["tools"]), "code": code})
        except (KeyError, TypeError) as error:
            raise RecordError(f"order.json is damaged: {error}") from error

    @contextmanager
    def ordered(self, order: StepOrder) -> Iterator[None]:
        """Give this order for one session, and then the first one again."""
        first = self.order()
        self._write("order.json", asdict(order))
        try:
            yield
        finally:
            self._write("order.json", asdict(first))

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
            lists = {name: tuple(data[name]) for name in ("links", "models", "denied")}
            return AgentResult(**{**data, **lists})
        except (KeyError, TypeError) as error:
            raise RecordError(f"result.json is damaged: {error}") from error

    def write_runs(
        self,
        runs: Iterable[TestRun],
        before: TestRun | None,
        scans: Scans | None = None,
        looked: ScreenLook | None = None,
        locks: Mapping[str, str] | None = None,
    ) -> None:
        """Keep what the tests and security checks said, before and after the change."""
        data = {"runs": [asdict(run) for run in runs]}
        data_before = asdict(before) if before else None
        checks = to_json(scans) if scans else None
        screens = looked.as_data() if looked else None
        checked = {**data, "before": data_before, "scans": checks, "screens": screens}
        checked["locks"] = dict(locks or {})
        self._write(CHECKED, checked)

    def locks(self) -> dict[str, str]:
        """The lock files to keep with a first project. Only safe ones count."""
        if not (self.path / CHECKED).is_file():
            return {}
        found = self._read(CHECKED).get("locks") or {}
        return {
            name: text
            for name, text in found.items()
            if isinstance(text, str) and safe_lock(name, text)
        }

    def screens(self) -> ScreenLook | None:
        """What a browser saw of the changed app, if it looked."""
        if not (self.path / CHECKED).is_file():
            return None
        found = self._read(CHECKED).get("screens")
        return ScreenLook.from_data(found) if found else None

    def scans(self) -> Scans | None:
        """What the security checks found, if they ran."""
        order = self.order().code
        if order is None or order.scan is None or not (self.path / CHECKED).is_file():
            return None
        found = self._read(CHECKED).get("scans")
        if not found:
            return None
        try:
            before, after = (Scan.from_json(found[s]) for s in ("before", "after"))
        except (KeyError, TypeError) as error:
            raise RecordError(f"{CHECKED} is damaged: {error}") from error
        return Scans(before, after, order.scan.accepted)

    def write_servers(self, plan: ServerPlan) -> None:
        """Keep what the change would do to the servers."""
        self._write(CHECKED, {"runs": [], "before": None, "servers": asdict(plan)})

    def servers(self) -> ServerPlan | None:
        """What the change would do to the servers, if that was found out."""
        if not (self.path / CHECKED).is_file():
            return None
        found = self._read(CHECKED).get("servers")
        return ServerPlan(*map(tuple, found.values())) if found else None

    def write_busy(self) -> None:
        """Say that a busy server kept the tests from running."""
        self._write(CHECKED, {"runs": [], "before": None, "busy": True})

    def busy(self) -> bool:
        """Whether a busy server kept the tests from running."""
        path = self.path / CHECKED
        return path.is_file() and bool(self._read(CHECKED).get("busy"))

    def keep_work(self, target: Path) -> None:
        """Copy what the agent made, so that it can be tested without the agent.

        Its cost and turns are counted already, so the copy has none.
        """
        result = self.result()
        if result is None:
            return
        for name in self.changes().written:
            (target / "work" / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.work / name, target / "work" / name)
        target.mkdir(parents=True, exist_ok=True)
        if self.patch.is_file():
            shutil.copyfile(self.patch, target / self.patch.name)
        free = asdict(replace(result, usd=0.0, turns=0, session=None))
        (target / "result.json").write_text(json.dumps(free), encoding="utf-8")

    def take_work(self, source: Path) -> None:
        """Put kept work into a prepared step, so that its agent has nothing to do."""
        shutil.copytree(source, self.path, dirs_exist_ok=True)

    def runs(self) -> tuple[TestRun, ...]:
        """What the tests said. Empty when they didn't run."""
        if not (self.path / CHECKED).is_file():
            return ()
        try:
            return tuple(TestRun.from_json(run) for run in self._read(CHECKED)["runs"])
        except (KeyError, TypeError) as error:
            raise RecordError(f"{CHECKED} is damaged: {error}") from error

    def run_before(self) -> TestRun | None:
        """What the tests said without the agent's change, if they ran."""
        if not (self.path / CHECKED).is_file():
            return None
        before = self._read(CHECKED)["before"]
        return TestRun.from_json(before) if before else None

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
