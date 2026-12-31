"""Real apps with known bugs, for the tests of agents that work with code.

tests/apps/<app>.yaml names a version of the app that works. A patch puts one bug back.
A test that no agent ever sees decides whether the bug is gone.
"""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml

from factory.code import Code, TestRun, by_file, git, run_tests, set_up
from factory.config import AgentSpec, App, Factory, load_apps, read_yaml
from factory.errors import ConfigError
from factory.pending import ACCEPTANCE, HELD_OUT, code_order
from factory.workbench import HISTORY, SET_UP_SECONDS, TEST_SECONDS

LOG_SHOWN = 600


@dataclass(frozen=True)
class KnownApp:
    """An app for tests, with a report and a patch for each of its bugs.

    The `undecided` tests want exact wordings that no report gives, so they don't count.
    """

    name: str
    repo: str
    version: str
    proof: Path
    proof_goes_to: str
    reports: Mapping[str, str]
    guides: Mapping[str, str]
    undecided: frozenset[str] = frozenset()

    def files(self, bug: str) -> dict[str, str]:
        """What a run knows when the first agent starts to work on this bug."""
        report = self.reports[bug]
        form = {
            "request": report.splitlines()[0].removeprefix("# "),
            "app": self.name,
            "type": "small_fix",
            "size": "S",
            "reason": "Something that worked before is wrong now",
            "touches": [],
            "changes": [],
            "client_data": False,
            "missing": [],
            "confidence": 0.9,
        }
        return {
            "00-request.md": report,
            "01-intake.yaml": yaml.safe_dump(form, sort_keys=False),
            **self.guides,
        }

    def patch(self, bug: str) -> Path:
        """The change that puts this bug back."""
        return self.proof.with_name(f"{bug}.patch")


def load_known_app(factory: Factory, name: str) -> KnownApp:
    """Read tests/apps/<name>.yaml."""
    folder = factory.home / "tests" / "apps"
    raw = read_yaml(folder / f"{name}.yaml")
    apps = load_apps(factory, factory.home / ".factory" / "apps.yaml")
    guides = next((app.guides for app in apps if app.name == name), {})
    try:
        app = KnownApp(
            name=name,
            repo=raw["repo"],
            version=raw["version"],
            proof=folder / name / raw["proof"],
            proof_goes_to=raw["proof_goes_to"],
            reports=raw["reports"],
            guides=guides,
            undecided=frozenset(raw.get("undecided", [])),
        )
    except (KeyError, OSError) as error:
        raise ConfigError(f"tests/apps/{name}.yaml is wrong: {error}") from error
    missing = [bug for bug in app.reports if not app.patch(bug).is_file()]
    if missing:
        raise ConfigError(f"These bugs of {name} have no patch: {missing}")
    return app


class Workshop:
    """Makes copies of a known app, and judges what agents did to them."""

    def __init__(self, known: KnownApp, app: App, place: Path) -> None:
        self.known, self.app, place = known, app, place.resolve()
        self.source = place / f"{known.name}-source"
        if not self.source.is_dir():
            place.mkdir(parents=True, exist_ok=True)
            git("clone", "--quiet", known.repo, str(self.source), folder=place)
            git("checkout", "--quiet", known.version, folder=self.source)
            shutil.rmtree(self.source / ".git")

    def copy(self, bug: str | None, target: Path) -> None:
        """The app with this bug, or the app that works."""
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(self.source, target)
        if bug:
            self.change(target, self.known.patch(bug))

    def judge(self, spec: AgentSpec, bug: str, folder: Path) -> str:
        """What is still wrong with an agent's work. Empty when nothing is.

        New tests must pass in the app that works. A change must repair the app with the
        bug, and then the app's own tests and the one for this bug decide.
        """
        makes_tests = spec.code is not None and spec.code.changes == "acceptance"
        names = [ACCEPTANCE, HELD_OUT]
        if not makes_tests:
            names.append(f"{spec.number:02}-change.patch")
        order = code_order(spec, self.app)
        with tempfile.TemporaryDirectory() as place:
            copy = Path(place) / "app"
            self.copy(None if makes_tests else bug, copy)
            for name in names:
                if (folder / name).is_file():
                    self.change(copy, folder / name)
            if not makes_tests:
                self._put_tests_back(bug, copy)
            command = order.acceptance if makes_tests else order.test
            run = run_tests(copy, order, command, TEST_SECONDS)
            return _what_failed(run, self.known.undecided)

    def _put_tests_back(self, bug: str, copy: Path) -> None:
        """Restore the tests that the bug's patch took out, and add the hidden one."""
        for name in by_file(self.known.patch(bug)):
            if "test" in Path(name).parts:
                shutil.copyfile(self.source / name, copy / name)
        shutil.copyfile(self.known.proof, copy / self.known.proof_goes_to)

    def change(self, target: Path, patch: Path) -> None:
        """Put a change on a copy of the app."""
        with tempfile.TemporaryDirectory() as place:
            Code(target, Path(place) / HISTORY).apply(patch)


class EmptyApp(Workshop):
    """A new app with only the starter kit's frame, for the agent that writes the first
    project. There is nothing to judge it against: the factory's own checks decide."""

    def __init__(self, app: App, frame: Path) -> None:
        self.app, self.source = app, frame

    def copy(self, bug: str | None, target: Path) -> None:
        """The frame, as a new app has it. It has no bugs to put in."""
        del bug
        shutil.rmtree(target, ignore_errors=True)
        kept = shutil.ignore_patterns("FACTORY.yaml", "MAP.md", "BRAND.md")
        shutil.copytree(self.source, target, ignore=kept)


class NewApp(Workshop):
    """An app as it is right after it was made from a starter kit."""

    def __init__(self, app: App, source: Path) -> None:
        self.app, self.source = app, source.resolve()

    def failed(
        self,
        spec: AgentSpec,
        judges: Sequence[Path],
        folder: Path,
        points: Sequence[str],
    ) -> dict[str, str]:
        """What the tests say that no agent has seen: those that fail, and why.

        Empty when all of them pass. Each point is the name of such a test, or a part of
        it, and one that never ran has failed. If something else is wrong, and no test
        says what, the only entry has no name.
        """
        order = code_order(spec, self.app)
        with tempfile.TemporaryDirectory() as place:
            copy = Path(place) / "app"
            self.copy(None, copy)
            for name in (ACCEPTANCE, f"{spec.number:02}-change.patch"):
                if (folder / name).is_file():
                    self.change(copy, folder / name)
            for judge in judges:
                shutil.copyfile(judge, copy / _place_of(judge, order.locked))
            set_up(copy, order, SET_UP_SECONDS)
            run = run_tests(copy, order, order.test, TEST_SECONDS)
        end = run.log[-LOG_SHOWN:]
        if not run.tests:
            return {"": f"No test ran. {end}"}
        ran = [test.name for test in run.tests if test.outcome != "skipped"]
        never = [point for point in points if not any(point in name for name in ran)]
        if run.exit_code and not run.failed and not never:
            return {"": f"The tests ended with an error, but none failed. {end}"}
        return {
            **dict.fromkeys(never, f"This test never ran. {end}"),
            **{test.name: test.message for test in run.failed},
        }


def _place_of(judge: Path, locked: Sequence[str]) -> str:
    """Where a hidden test runs: beside the acceptance tests in its language."""
    java = judge.suffix == ".java"
    folders = [name.removesuffix("/**") for name in locked if name.endswith("/**")]
    folder = next(name for name in folders if ("/java/" in name) == java)
    # A name of its own, so that it replaces no test that the agent saw. A Java file has
    # to be named as its class, so there the class says it already.
    return f"{folder}/{judge.name if java else f'judge-{judge.name}'}"


def _what_failed(run: TestRun, undecided: Collection[str]) -> str:
    if run.green:
        return ""
    if not run.failed:
        return f"No test ran. {run.log[-LOG_SHOWN:]}"
    failed = [test for test in run.failed if test.name not in undecided]
    return "; ".join(f"{test.name}: {test.message}" for test in failed)
