"""Read the runs from the branch that keeps them."""

from __future__ import annotations

import json
import re
import time
from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from factory.errors import RecordError
from factory.lessons import LESSONS_FILE, Lesson, read_lessons
from factory.records import KNOWN_OFF_FILE, RUN_ID, STATE_FILE, STOP_FILE
from factory.state import RunState
from factory.web.remote import Remote

ROOT = ".factory/runs/"
PLANS = ROOT + "memory/"
REQUEST_FILE = "00-request.md"
# Screens ask often. Within this time they get the same answer.
FRESH_SECONDS = 8.0
# A checksum of Git, which also names a file that is kept on this computer.
CHECKSUM = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
# Files asked from GitHub at the same time. It allows many more, and asks for care.
AT_ONCE = 8


@dataclass(frozen=True)
class Run:
    """One run: its state, and the checksum of every file in its folder."""

    state: RunState
    files: Mapping[str, str]
    title: str

    @property
    def issue(self) -> int | None:
        """The issue that started the run, from the start of its name."""
        number = self.state.run_id.split("-", 1)[0]
        return int(number) if number.isdigit() else None


@dataclass(frozen=True)
class Snapshot:
    """All runs at one moment."""

    runs: tuple[Run, ...] = ()
    stopped_by: str | None = None
    stopped_why: str | None = None
    # Runs whose record can't be read, with the reason.
    damaged: Mapping[str, str] = field(default_factory=dict)
    lessons: tuple[Lesson, ...] = ()
    # The numbers of the known mistakes that are switched off.
    known_off: frozenset[str] = frozenset()
    # The checksum of each approved product plan, by the name of its file.
    plans: Mapping[str, str] = field(default_factory=dict)

    def run(self, run_id: str) -> Run | None:
        """The run with this name, if there is one."""
        return next((r for r in self.runs if r.state.run_id == run_id), None)


class Reader:
    """Reads the records, and keeps each file that it has read once."""

    def __init__(
        self,
        remote: Remote,
        branch: str,
        clock: Callable[[], float] = time.monotonic,
        cache: Path | None = None,
    ) -> None:
        self.remote = remote
        self.branch = branch
        self._clock = clock
        self._blobs: dict[str, bytes] = {}
        # Files are kept here too, so that a new start doesn't ask for them again.
        self._cache = cache
        # Each run as last read, by the checksums of the files that it was made from.
        self._runs: dict[tuple[str, str], Run] = {}
        self._last: tuple[float, Snapshot] | None = None

    def blob(self, sha: str) -> bytes:
        """A file's content. A checksum never changes its content."""
        if sha not in self._blobs:
            self._blobs[sha] = self._load(sha)
        return self._blobs[sha]

    def _load(self, sha: str) -> bytes:
        """From the copy on this computer, or from GitHub."""
        kept = self._cache / sha if self._cache and CHECKSUM.fullmatch(sha) else None
        if kept:
            try:
                return kept.read_bytes()
            except OSError:
                pass
        data = self.remote.blob(sha)
        if kept:
            try:
                kept.parent.mkdir(parents=True, exist_ok=True)
                # Written aside and moved, so that a cut-off write is never read.
                part = kept.with_suffix(".part")
                part.write_bytes(data)
                part.replace(kept)
            except OSError:
                pass
        return data

    def fetch(self, shas: Iterable[str]) -> None:
        """Get several files together. One after another, the first look at a few
        hundred runs took longer than the web app may answer."""
        missing = {sha for sha in shas if sha not in self._blobs}
        if missing:
            with ThreadPoolExecutor(AT_ONCE) as pool:
                for sha, data in pool.map(lambda s: (s, self._load(s)), missing):
                    self._blobs[sha] = data

    def snapshot(self, fresh: bool = False) -> Snapshot:
        """All runs. With `fresh`, nothing remembered is trusted."""
        now = self._clock()
        if not fresh and self._last and now - self._last[0] < FRESH_SECONDS:
            return self._last[1]
        found = self._read()
        self._last = (now, found)
        return found

    def _read(self) -> Snapshot:
        tree = self.remote.tree(self.branch)
        folders: dict[str, dict[str, str]] = {}
        for path, sha in tree.items():
            if not path.startswith(ROOT):
                continue
            run_id, _, name = path.removeprefix(ROOT).partition("/")
            if name and RUN_ID.fullmatch(run_id):
                folders.setdefault(run_id, {})[name] = sha
        self.fetch(
            files[name]
            for files in folders.values()
            for name in (STATE_FILE, REQUEST_FILE)
            if name in files
        )
        runs, damaged = [], {}
        for run_id, files in folders.items():
            if STATE_FILE not in files:
                continue
            try:
                runs.append(self._run(files))
            except (RecordError, ValueError) as error:
                damaged[run_id] = str(error)
        runs.sort(key=lambda run: run.state.started_at, reverse=True)
        order = self._json(tree[ROOT + STOP_FILE]) if ROOT + STOP_FILE in tree else {}
        lessons: tuple[Lesson, ...] = ()
        if ROOT + LESSONS_FILE in tree:
            try:
                lessons = tuple(read_lessons(self.blob(tree[ROOT + LESSONS_FILE])))
            except RecordError as error:
                damaged[LESSONS_FILE] = str(error)
        off: frozenset[str] = frozenset()
        if ROOT + KNOWN_OFF_FILE in tree:
            try:
                off = frozenset(self._json(tree[ROOT + KNOWN_OFF_FILE]))
            except (RecordError, ValueError) as error:
                damaged[KNOWN_OFF_FILE] = str(error)
        return Snapshot(
            tuple(runs),
            order.get("by"),
            order.get("reason"),
            damaged=damaged,
            lessons=lessons,
            known_off=off,
            plans={
                path.removeprefix(PLANS).removesuffix(".md"): sha
                for path, sha in tree.items()
                if path.startswith(PLANS)
            },
        )

    def _run(self, files: Mapping[str, str]) -> Run:
        key = (files[STATE_FILE], files.get(REQUEST_FILE, ""))
        known = self._runs.get(key)
        if known:
            # Only its other files may have changed since it was read.
            return Run(known.state, files, known.title)
        state = RunState.from_json(self._json(files[STATE_FILE]))
        title = state.run_id
        if REQUEST_FILE in files:
            text = self.blob(files[REQUEST_FILE]).decode("utf-8", "replace")
            first = text.split("\n", 1)[0].lstrip("# ").strip()
            title = first or title
        elif state.type == "audit":
            # The factory's own look at all runs has no request to take a name from.
            title = "Audit of all runs"
        self._runs[key] = Run(state, files, title)
        return self._runs[key]

    def _json(self, sha: str) -> dict[str, str]:
        data = json.loads(self.blob(sha))
        if not isinstance(data, dict):
            raise RecordError("A record must hold one object")
        return data
