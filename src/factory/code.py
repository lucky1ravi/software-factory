"""An app's code in a step: what an agent changed in it, and what the tests say.

An agent's changes travel as a patch. Git makes it from outside the agent's folder, so
that nothing in there can hide a change. The tests run on another machine.
"""

from __future__ import annotations

import csv
import os
import re
import subprocess
import tarfile
import time
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

from factory.errors import RecordError, ServerBusyError
from factory.infrastructure import ServerPlan, judge, read_plan
from factory.scan import ScanSettings

Outcome = Literal["passed", "failed", "skipped"]
# All that an app's commands see of the machine's own settings.
KEPT = (
    "PATH",
    "HOME",
    "LANG",
    "TMPDIR",
    "HTTPS_PROXY",
    "HTTP_PROXY",
    "NO_PROXY",
    "NODE_EXTRA_CA_CERTS",
    "SSL_CERT_FILE",
    "JAVA_TOOL_OPTIONS",
    # Where the Android tools are on the machine. A folder's name, never a login.
    "ANDROID_HOME",
)
# {jar:net/bytebuddy/byte-buddy-agent} is the library's jar among the app's packages.
JAR = re.compile(r"\{jar:([A-Za-z0-9._/-]+)\}")
LOG_CHARACTERS = 6000
TIMED_OUT = 124
# A link or a nested repository could lead out of the app's folder.
SPECIAL = re.compile(
    r"^(?:new file mode|new mode|old mode|deleted file mode) 1[26]0000$", re.MULTILINE
)


@dataclass(frozen=True)
class CodeOrder:
    """The app's code in one step: where it is, what may change, how to test it.

    A change to a `locked` file always stops the run, whatever else is allowed.
    `command` is the one that decides, and it runs on a clean machine. With `plan`, it
    doesn't test the app, but writes there what would happen to the servers.

    `fresh` means that the change is the app's first project. `merged_set_up` means
    that the agent's machine sets the app up from merged code only, because the
    command that does it was written by an agent too.
    """

    repo: str
    branch: str
    may_change: tuple[str, ...]
    locked: tuple[str, ...]
    set_up: str
    test: str
    acceptance: str
    results: str
    command: str | None = None
    times: int = 1
    coverage: str | None = None
    plan: str | None = None
    java: int | None = None
    environment: Mapping[str, str] = field(default_factory=dict)
    cache: tuple[str, ...] = ()
    # With both, the change is also looked at in a browser.
    build: str | None = None
    screens: str | None = None
    # Starts the app with made-up records and photographs each of its screens.
    tour: str | None = None
    # With settings, the change also gets the security checks.
    scan: ScanSettings | None = None
    # The files that the agent plans for. Another agent changes them later.
    planned: tuple[str, ...] = ()
    fresh: bool = False
    merged_set_up: bool = False
    # The agent can do its work without the code, if it can't be read.
    optional: bool = False
    # For a change to several apps: each app's folder, repository and branch. The
    # agent then finds each one in its own folder of app/, and changes none.
    apps: tuple[tuple[str, str, str], ...] = ()

    @staticmethod
    def from_json(data: Mapping[str, Any]) -> CodeOrder:
        """Rebuild an order from its file."""
        names = ("may_change", "locked", "cache", "planned")
        # An order that was written before has no planned files.
        lists = {name: tuple(data.get(name, ())) for name in names}
        scan = data.get("scan")
        checks = ScanSettings.from_json(scan) if scan else None
        apps = tuple((a[0], a[1], a[2]) for a in data.get("apps", ()))
        return CodeOrder(**{**data, **lists, "scan": checks, "apps": apps})


@dataclass(frozen=True)
class TestResult:
    """How one test ended."""

    __test__ = False

    name: str
    outcome: Outcome
    message: str = ""


@dataclass(frozen=True)
class TestRun:
    """One run of an app's tests."""

    __test__ = False

    exit_code: int
    tests: tuple[TestResult, ...]
    log: str
    coverage: float | None = None

    @property
    def failed(self) -> tuple[TestResult, ...]:
        """The tests that failed."""
        return tuple(test for test in self.tests if test.outcome == "failed")

    @property
    def green(self) -> bool:
        """Whether tests ran, and all of them passed."""
        return self.exit_code == 0 and bool(self.tests) and not self.failed

    @staticmethod
    def from_json(data: Mapping[str, Any]) -> TestRun:
        """Rebuild a run from its file."""
        tests = tuple(TestResult(**test) for test in data["tests"])
        return TestRun(**{**data, "tests": tests})


class Code:
    """A copy of an app's code, and a Git history of it that lies somewhere else."""

    def __init__(self, folder: Path, history: Path) -> None:
        self.folder = folder.resolve()
        self.history = history.resolve()

    def remember(self) -> None:
        """Take the code as it is now as the starting point."""
        self._git("init", "--quiet")
        self._git("add", "--all")
        self._git("commit", "--quiet", "--allow-empty", "--message", "start")

    def patch(self) -> str:
        """Everything that changed since the start. Ignored files don't count."""
        self._git("add", "--all")
        return self._git("diff", "--cached", "--binary", "--no-renames", "HEAD")

    def apply(self, patch: Path, only: Sequence[str] = ()) -> None:
        """Put a patch on the code, or only its changes to some files."""
        if not patch.read_text(encoding="utf-8").strip():
            return
        chosen = [f"--include={name}" for name in only]
        self._git("apply", "--whitespace=nowarn", *chosen, str(patch.resolve()))

    def _git(self, *words: str) -> str:
        # Nothing from the machine or from the agent's folder may change what Git does.
        settings = (
            "core.quotePath=false",
            "core.autocrlf=false",
            "core.hooksPath=/dev/null",
            "core.fsmonitor=false",
            "commit.gpgSign=false",
            "user.name=factory",
            "user.email=factory@localhost",
        )
        return git(
            *(word for setting in settings for word in ("-c", setting)),
            *words,
            folder=self.folder,
            environment={
                "GIT_DIR": str(self.history),
                "GIT_WORK_TREE": str(self.folder),
            },
        )


def git(*words: str, folder: Path, environment: Mapping[str, str] | None = None) -> str:
    """Run Git without any settings of the machine. Returns what it prints."""
    outside = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
    done = subprocess.run(
        ["git", *words],
        cwd=folder,
        env={**_kept(), **outside, **(environment or {})},
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode:
        raise RecordError(f"Git can't do this: {done.stderr.strip()[:500]}")
    return done.stdout


def by_file(patch: Path) -> dict[str, str]:
    """The parts of a patch by file. Git itself reads the names."""
    text = patch.read_text(encoding="utf-8")
    if not text.strip():
        return {}
    # Inside a repository, Git would leave out files from other folders.
    listed = git("apply", "--numstat", "-z", str(patch.resolve()), folder=Path("/"))
    names = [line.split("\t", 2)[2] for line in listed.split("\0") if line]
    parts = re.split(r"^(?=diff --git )", text, flags=re.MULTILINE)[1:]
    if len(names) != len(parts):
        raise RecordError("Git and the control program read this patch differently.")
    return dict(zip(names, parts, strict=True))


def new_file(name: str, text: str) -> str:
    """The part of a patch that adds one text file."""
    lines = text.split("\n")
    ends = lines[-1] == ""
    lines = lines[:-1] if ends else lines
    body = "".join(f"+{line}\n" for line in lines)
    if not ends:
        body += "\\ No newline at end of file\n"
    return (
        f"diff --git a/{name} b/{name}\nnew file mode 100644\n--- /dev/null\n"
        f"+++ b/{name}\n@@ -0,0 +1,{len(lines)} @@\n{body}"
    )


def lines_with(sign: str, part: str) -> list[str]:
    """The new (+) or the old (-) lines in one file's part of a patch."""
    _, _, changes = part.partition("\n@@")
    return [line[1:] for line in changes.splitlines()[1:] if line.startswith(sign)]


def has_links(patch: str) -> bool:
    """Whether a patch adds or changes a link or a nested repository."""
    return bool(SPECIAL.search(patch))


def pack(folder: Path, archive: Path) -> None:
    """Put an app's code into one file, without its Git history."""

    def keep(entry: tarfile.TarInfo) -> tarfile.TarInfo | None:
        return None if ".git" in Path(entry.name).parts else entry

    with tarfile.open(archive, "w:gz") as tar:
        tar.add(folder, arcname=".", filter=keep)


def unpack(archive: Path, folder: Path) -> None:
    """Take an app's code out of its file. Nothing can land outside the folder."""
    folder.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as tar:
        tar.extractall(folder, filter="data")


def machine(order: CodeOrder) -> dict[str, str]:
    """What the machine offers an app's commands. It never holds a login."""
    java = os.environ.get(f"JAVA_HOME_{order.java}_X64") or os.environ.get("JAVA_HOME")
    return {**_kept(), **({"JAVA_HOME": java} if java else {})}


def environment(order: CodeOrder) -> dict[str, str]:
    """The machine's settings, and the app's own ones on top."""
    offered = machine(order)
    home = offered.get("HOME", "")
    midday = midday_zone(datetime.now(UTC))
    own = {
        name: JAR.sub(
            lambda m: str(_jar(home, m[1])),
            text.replace("{home}", home).replace("{midday}", midday),
        )
        for name, text in order.environment.items()
    }
    options = "JAVA_TOOL_OPTIONS"
    if options in own and options in offered:
        own[options] = f"{offered[options]} {own[options]}"
    return {**offered, **own}


def midday_zone(now: datetime) -> str:
    """A time zone in which it is about midday now.

    Tests that say "today" or "half an hour ago" then never run close to midnight,
    where they fail although the code is right.
    """
    ahead = 12 - now.astimezone(UTC).hour
    # These zones' names have the sign the other way round: Etc/GMT-5 is UTC+5.
    return f"Etc/GMT{-ahead:+d}" if ahead else "Etc/GMT"


def _jar(home: str, library: str) -> Path:
    """The jar of a Java library, in the version that setting up the app fetched.

    A setting that names a version breaks as soon as the app is upgraded. Without a jar,
    the path leads nowhere, and Java says which library it can't open.
    """
    folder = Path(home) / ".m2/repository" / library
    jars = [
        p for p in folder.glob("*/*.jar") if p.stem == f"{folder.name}-{p.parent.name}"
    ]
    return max(jars, key=_version, default=folder / f"{folder.name}-not-fetched.jar")


def _version(jar: Path) -> list[tuple[int, str]]:
    """Order versions by their numbers, so that 1.10 comes after 1.9."""
    parts = re.split(r"[.-]", jar.parent.name)
    return [(int(part), "") if part.isdigit() else (-1, part) for part in parts]


# A package server that is busy or out of reach says so in words like these.
SERVER_BUSY = re.compile(
    r"Too Many Requests|Connection reset|Read timed out"
    r"|\bE(429|50[234]|CONNRESET|TIMEDOUT|AI_AGAIN)\b"
    r"|\b(status( code)?:?|HTTP( error)?) ?(429|50[234])\b"
    r"|\b(429|50[234]) (Client|Server) Error",
    re.IGNORECASE,
)
# Seconds to wait before each further try, when the server is busy.
BUSY_WAITS = (60, 240)


def set_up(folder: Path, order: CodeOrder, seconds: int) -> None:
    """Get the app's packages. This is the only command that reaches the internet."""
    # The app's settings may name a file that comes with the packages, so they wait.
    if not order.set_up:
        return
    for wait in (*BUSY_WAITS, None):
        code, log = run_command(order.set_up, folder, machine(order), seconds)
        if not code:
            return
        if wait is None or not SERVER_BUSY.search(log):
            break
        # A second try at once would meet the same busy server.
        time.sleep(wait)
    failure = ServerBusyError if SERVER_BUSY.search(log) else RecordError
    raise failure(f"The app can't be set up: {log[-800:]}")


def plan_servers(folder: Path, order: CodeOrder, seconds: int) -> ServerPlan:
    """Ask the app's own tool what a change would do to the servers."""
    code, log = run_command(order.command or "", folder, environment(order), seconds)
    if code:
        raise RecordError(f"There is no plan for the servers: {log[-800:]}")
    return judge(read_plan(folder / (order.plan or "")))


def run_tests(folder: Path, order: CodeOrder, command: str, seconds: int) -> TestRun:
    """Run the app's tests, and read what they report."""
    for old in folder.glob(order.results):
        old.unlink()
    code, log = run_command(command, folder, environment(order), seconds)
    tests = tuple(read_results(folder.glob(order.results)))
    covered = _coverage(folder / order.coverage) if order.coverage else None
    return TestRun(code, tests, log[-LOG_CHARACTERS:], covered)


def read_results(files: Iterable[Path]) -> list[TestResult]:
    """Read test reports in the JUnit format, which most tools can write."""
    found = []
    for path in sorted(files):
        try:
            root = ElementTree.parse(path).getroot()
        except (ElementTree.ParseError, DefusedXmlException) as error:
            raise RecordError(f"The test report {path.name} is damaged") from error
        if root is None:
            raise RecordError(f"The test report {path.name} is empty")
        for case in root.iter("testcase"):
            # Java reports a class with its package, and other tools a file.
            place = case.get("classname", "")
            group = Path(place).name if "/" in place else place.rsplit(".", 1)[-1]
            name = f"{group}: {case.get('name', '')}".removeprefix(": ")
            found.append(TestResult(name, *_outcome(case)))
    return found


def _outcome(case: Any) -> tuple[Outcome, str]:
    for kind in ("failure", "error"):
        problem = case.find(kind)
        if problem is not None:
            text = problem.get("message") or (problem.text or "").strip()
            return "failed", " ".join(text.split())[:400]
    return ("skipped" if case.find("skipped") is not None else "passed"), ""


def _coverage(report: Path) -> float | None:
    """The share of the code that the tests reach, from a JaCoCo report."""
    if not report.is_file():
        return None
    with report.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    reached = sum(int(row["INSTRUCTION_COVERED"]) for row in rows)
    missed = sum(int(row["INSTRUCTION_MISSED"]) for row in rows)
    return reached / (reached + missed) if reached + missed else None


def run_command(
    command: str, folder: Path, environment: Mapping[str, str], seconds: int
) -> tuple[int, str]:
    """Run a command of an app's. Returns how it ended, and what it said."""
    try:
        done = subprocess.run(
            ["bash", "-c", command],
            cwd=folder,
            env=dict(environment),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return TIMED_OUT, f"It was still running after {seconds} seconds."
    return done.returncode, done.stdout


def _kept() -> dict[str, str]:
    return {name: os.environ[name] for name in KEPT if name in os.environ}
