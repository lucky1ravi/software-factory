"""A run's changes to an app that aren't merged yet: kept as patches in its folder.

    07-acceptance.patch   the tests of agent 7
    07-held-out.patch     the ones that the Builder never sees
    NN-change.patch       what another agent changed, by its number

A task has its own change, and gets only its own tests. The Task Planner says which
tests belong to a task. For the held-out ones, the checks in them decide, because the
Builder reads what the Task Planner writes. A held-out test that turns out to need a
later task is moved on to it.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import yaml

from factory.code import CodeOrder, TestRun, by_file, lines_with
from factory.config import AgentSpec, App, Factory, read_yaml
from factory.documents import checks_named
from factory.errors import ConfigError
from factory.flow import TASKS_FILE
from factory.routes import RouteStep, task_order
from factory.scan import Scans, ScanSettings
from factory.scan import report as scan_report
from factory.scan import sbom
from factory.several import HANDOVER
from factory.stepfolder import StepFolder

ACCEPTANCE, HELD_OUT = "07-acceptance.patch", "07-held-out.patch"
# Held-out tests that were moved on: the file, and the task that runs it now.
PUT_OFF = "07-put-off.yaml"
RESULTS = "09-test-results.md"
SCAN, SBOM = "09-security-scan.md", "09-sbom.json"
MERGED = "merged"
# Part of a folder's name that marks tests which the Builder must not see.
HELD_OUT_FOLDER = "heldout"
MOST_TESTS_LISTED = 60
# Files that could steer GitHub or an AI. No agent writes them, not even the first time.
PROTECTED = tuple(
    pattern
    for name in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".mcp.json")
    for pattern in (name, f"**/{name}")
) + (".github/**", ".claude/**", "**/.claude/**")


@dataclass(frozen=True)
class PullRequest:
    """A finished change, as people see it in the app's repository."""

    repo: str
    base: str
    branch: str
    title: str
    body: str
    patch: str


def uses_code(spec: AgentSpec, step: RouteStep) -> bool:
    """Whether this step needs the app's code."""
    use = spec.code
    return use is not None and use.reviews in (None, step.reviews)


def code_order(
    spec: AgentSpec, app: App, scan: ScanSettings | None = None
) -> CodeOrder:
    """What to get and what may change, from the app's and the agent's settings."""
    use, code = spec.code, app.code
    if use is None or code is None or app.repo is None:
        raise ConfigError(f"{app.name} has no code for {spec.title}")
    names = {"nothing": (), "source": ("source", "unit_tests")}
    locked = () if use.changes == "acceptance" else code.parts["acceptance"]
    if use.changes == "project":
        locked = PROTECTED
    parts = names.get(use.changes, (use.changes,))
    planned = names.get(use.plans, (use.plans,)) if use.plans else ()
    return CodeOrder(
        repo=app.repo,
        branch=code.branch,
        may_change=tuple(path for part in parts for path in code.parts.get(part, ())),
        planned=tuple(path for part in planned for path in code.parts.get(part, ())),
        locked=locked,
        # Reading needs no packages, and nothing of the app runs.
        set_up="" if use.optional else code.commands["set_up"],
        test=code.commands["test"],
        acceptance=code.commands["acceptance"],
        results=code.results,
        command=code.commands.get(use.run or ""),
        times=use.times,
        coverage=code.coverage if use.run == "test" else None,
        plan=code.plan if use.run == "plan" else None,
        java=code.java,
        environment=code.environment,
        cache=code.cache,
        build=code.commands.get("build") if use.changes == "source" else None,
        screens=code.screens if use.changes == "source" else None,
        tour=code.commands.get("tour") if use.changes == "source" else None,
        # Only new code is checked. Tests and documents never reach the users.
        scan=scan if use.changes in ("source", "project") else None,
        fresh=use.changes == "project",
        merged_set_up="project" in code.parts and not use.optional,
        optional=use.optional,
    )


def is_held_out(name: str) -> bool:
    """Whether a test file belongs to the ones that the Builder never sees."""
    return HELD_OUT_FOLDER in Path(name).parts[:-1]


class Pending:
    """The patches of one run, for one of its tasks or for all of it."""

    def __init__(self, factory: Factory, folder: Path, task: str | None) -> None:
        self.factory = factory
        self.folder = folder
        self.task = task

    def give(self, spec: AgentSpec, step: RouteStep, target: StepFolder) -> None:
        """Put into a step what its agent starts from, and what it did last time."""
        # An agent that only reads the code starts from what is merged.
        if spec.code is None or spec.code.optional:
            return
        makes_tests = spec.code.changes == "acceptance"
        earlier = {} if makes_tests else {"1-tests": self._text(ACCEPTANCE)}
        if step.reviews:
            earlier["2-change"] = self._change(self.factory.agents[step.reviews])
        for name, text in earlier.items():
            _write(target.patches / f"{name}.patch", text)
        if makes_tests:
            draft = self._text(ACCEPTANCE) + self._text(HELD_OUT)
        else:
            draft = "" if step.reviews else self._change(spec)
        _write(target.draft, draft)
        if spec.code.run and not makes_tests:
            _write(target.hidden / HELD_OUT, self._text(HELD_OUT))

    def keep(self, spec: AgentSpec, changed: Mapping[str, str]) -> dict[str, Path]:
        """Save an accepted change. Returns the files by their name in the run."""
        if spec.code is None or spec.code.changes == "nothing":
            return {}
        if spec.code.changes != "acceptance":
            path = self._change_file(spec)
            _replace(path, "".join(changed.values()))
            return self._named([path])
        shown = [part for name, part in changed.items() if not is_held_out(name)]
        hidden = [part for name, part in changed.items() if is_held_out(name)]
        paths = [self.folder / ACCEPTANCE, self.folder / HELD_OUT]
        for path, parts in zip(paths, (shown, hidden), strict=True):
            _replace(path, "".join(parts))
        # New tests start where their checks put them.
        (self.folder / PUT_OFF).unlink(missing_ok=True)
        return self._named(paths)

    @property
    def new_tests(self) -> tuple[str, ...]:
        """The acceptance test files of this run, without the hidden ones."""
        return tuple(self._tests(ACCEPTANCE))

    @property
    def test_additions(self) -> dict[str, str]:
        """The lines that this run adds to each of those files."""
        parts = self._tests(ACCEPTANCE).items()
        return {name: "\n".join(lines_with("+", part)) for name, part in parts}

    def hidden(self, run: TestRun) -> frozenset[str]:
        """The names of the tests in this run that the Builder never sees."""
        return tests_from(run, _parts(self.folder / HELD_OUT))

    def put_off(self, run: TestRun) -> str | None:
        """Move the held-out tests that fail here to the next task, if there is one.

        Returns that task. A test stays where it is after the last task.
        """
        if self.task is None:
            return None
        order = task_order(read_yaml(self.folder / TASKS_FILE)["tasks"])
        if self.task == order[-1]:
            return None
        later = order[order.index(self.task) + 1]
        failing = {test.name for test in run.failed}
        moved = [
            file for file in self._tests(HELD_OUT) if tests_from(run, [file]) & failing
        ]
        if not moved:
            return None
        text = yaml.safe_dump(self._moved() | dict.fromkeys(moved, later))
        (self.folder / PUT_OFF).write_text(text, encoding="utf-8")
        return later

    def keep_results(self, run: TestRun, before: TestRun | None) -> Path:
        """Write down what the tests said, for the reviewers and for people."""
        shown = tests_from(run, self._tests(ACCEPTANCE))
        path = self._own_folder / RESULTS
        path.parent.mkdir(parents=True, exist_ok=True)
        # A test that was moved on is judged later, so it isn't counted here.
        own = self._tests(HELD_OUT)
        later = [file for file in _parts(self.folder / HELD_OUT) if file not in own]
        moved = tests_from(run, later)
        counted = replace(run, tests=tuple(t for t in run.tests if t.name not in moved))
        text = report(counted, before, shown, self.hidden(run), len(moved))
        path.write_text(text, encoding="utf-8")
        return path

    def keep_scan(self, scans: Scans) -> list[Path]:
        """Write down what the security checks found, and which packages there are."""
        texts = {SCAN: scan_report(scans), SBOM: sbom(scans.after.packages)}
        self._own_folder.mkdir(parents=True, exist_ok=True)
        for name, text in texts.items():
            (self._own_folder / name).write_text(text, encoding="utf-8")
        return [self._own_folder / name for name in texts]

    def pull(self, maker: AgentSpec) -> str:
        """The complete change for the app: the tests and the code that passes them.

        With several apps, the documents are written before the last merge of each, so
        they are part of it.
        """
        parts = [self._text(ACCEPTANCE), self._text(HELD_OUT), self._change(maker)]
        return "".join(parts + [self._documents(maker)])

    def _documents(self, maker: AgentSpec) -> str:
        writer = self.factory.agents.get(HANDOVER)
        if writer is None or writer.number == maker.number:
            return ""
        return self._change(writer)

    def merged(self, maker: AgentSpec, name: str) -> None:
        """The app has this change now, so no later step may add it again."""
        _replace(self.folder / MERGED / f"{name}.patch", self.pull(maker))
        for name in (ACCEPTANCE, HELD_OUT):
            path, own = self.folder / name, self._tests(name)
            left = [part for file, part in _parts(path).items() if file not in own]
            _replace(path, "".join(left))
        self._change_file(maker).unlink(missing_ok=True)
        if writer := self.factory.agents.get(HANDOVER):
            self._change_file(writer).unlink(missing_ok=True)

    @property
    def _own_folder(self) -> Path:
        return self.folder / "tasks" / self.task if self.task else self.folder

    def _change_file(self, spec: AgentSpec) -> Path:
        return self._own_folder / f"{spec.number:02}-change.patch"

    def _change(self, spec: AgentSpec) -> str:
        path = self._change_file(spec)
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    def _text(self, name: str) -> str:
        return "".join(self._tests(name).values())

    def _tests(self, name: str) -> dict[str, str]:
        """The test files of this task. Without tasks, that's all of them."""
        parts = _parts(self.folder / name)
        if self.task is None:
            return parts
        tasks = read_yaml(self.folder / TASKS_FILE)["tasks"]
        if name == HELD_OUT:
            ids, moved = {task["id"] for task in tasks}, self._moved()
            return {
                file: part
                for file, part in parts.items()
                # A plan made again may not have the task that a test was moved to.
                if (moved[file] if moved.get(file) in ids else _task_for(part, tasks))
                == self.task
            }
        own = next(task for task in tasks if task["id"] == self.task)
        return {file: part for file, part in parts.items() if file in own["tests"]}

    def _moved(self) -> dict[str, str]:
        path = self.folder / PUT_OFF
        return read_yaml(path) if path.is_file() else {}

    def _named(self, paths: Iterable[Path]) -> dict[str, Path]:
        return {
            path.relative_to(self.folder).as_posix(): path
            for path in paths
            if path.is_file()
        }


def _task_for(tests: str, tasks: Sequence[Mapping[str, Any]]) -> str:
    """The task that runs a held-out test file.

    A new file waits for the last task for its checks: by then, everything is there.
    A change to an old file can't wait, because the old version fails as soon as a
    task changes what the app does. It starts with the first task for the checks that
    its new lines name.
    """
    new = "\nnew file mode " in tests
    named_in = tests if new else "\n".join(lines_with("+", tests))
    tested = {f"REQ-{number}.{letter}" for number, letter in checks_named(named_in)}
    named = {task["id"]: set(task["checks"]) for task in tasks}
    order = task_order(tasks)
    found = [task for task in order if named[task] & tested] or order
    return found[-1] if new else found[0]


def report(
    run: TestRun,
    before: TestRun | None,
    shown: Collection[str],
    hidden: Collection[str],
    moved: int = 0,
) -> str:
    """The test results as a document. Held-out tests appear only as a number."""
    secret = [test for test in run.tests if test.name in hidden]
    ours = [test for test in run.tests if test.name in shown]
    passed = sum(test.outcome == "passed" for test in run.tests)
    lines = [
        "# Test results",
        "",
        "The control program ran all tests of the app on a clean machine.",
        "",
        f"- All tests: {passed} of {len(run.tests)} passed",
        f"- Tests that the Builder never saw: "
        f"{sum(test.outcome == 'passed' for test in secret)} of {len(secret)} passed",
    ]
    if moved:
        lines.append(f"- Hidden tests that run again with a later task: {moved}")
    if run.coverage is not None and before and before.coverage is not None:
        reach = f"{run.coverage:.1%}, before {before.coverage:.1%}"
        lines.append(f"- Code that the tests reach: {reach}")
    lines += ["", "## Acceptance tests", "", "| Test | Result |", "| --- | --- |"]
    lines += [f"| {test.name} | {test.outcome} |" for test in ours[:MOST_TESTS_LISTED]]
    failed = [test for test in run.failed if test not in secret]
    lines += ["", "## Failed tests", ""]
    lines += [f"- {test.name}: {test.message}" for test in failed] or ["None"]
    return "\n".join(lines) + "\n"


def tests_from(run: TestRun, files: Iterable[str]) -> frozenset[str]:
    """The tests that come from these files. Reports name only the class or the file."""
    groups = {name for file in files for name in (Path(file).stem, Path(file).name)}
    return frozenset(t.name for t in run.tests if t.name.split(":", 1)[0] in groups)


def _parts(path: Path) -> dict[str, str]:
    return by_file(path) if path.is_file() else {}


def _write(path: Path, text: str) -> None:
    if text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _replace(path: Path, text: str) -> None:
    if text:
        _write(path, text)
    else:
        path.unlink(missing_ok=True)
