"""A whole factory for each test, with every agent played by a stand-in."""

from __future__ import annotations

import json
import shutil
import sys
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
import yaml

from factory.claude import ClaudeCode
from factory.code import Code
from factory.config import App, AppCode, load_factory, load_workflow
from factory.desk import connect
from factory.engine import Engine, Planned
from factory.pending import PullRequest
from factory.people import People
from factory.records import Records
from factory.state import RunState
from factory.stepfolder import StepFolder
from factory.workbench import lay_out, run_agent, try_out

REPO = Path(__file__).parents[2]
STAND_IN = Path(__file__).with_name("stand_in_claude.py")
TINY_APP = Path(__file__).with_name("tiny_app")
RAVI = "lucky1ravi"
RUN = "0042-test"
TINY_REPO = "lucky1ravi/tiny"
PULL = f"https://github.com/{TINY_REPO}/pull/"
TESTED = "0123456789abcdef0123456789abcdef01234567"

TINY = AppCode(
    branch="main",
    parts={
        "source": ("src/**",),
        "unit_tests": ("tests/*.test",),
        "acceptance": ("tests/acceptance/**",),
        "docs": ("README.md",),
        "infra": ("infra/**",),
    },
    commands={
        "set_up": "true",
        "test": "python3 run_tests.py tests",
        "acceptance": "python3 run_tests.py tests/acceptance",
        "plan": "cp infra/plan.json results.json",
    },
    results="results/*.xml",
    plan="results.json",
)

FORM: dict[str, Any] = {
    "request": "Add a list of amenities",
    "app": "PropertyOS",
    "type": "change",
    "size": "M",
    "reason": "One new feature",
    "touches": [],
    "changes": [],
    "client_data": False,
    "missing": [],
    "confidence": 0.9,
}


@dataclass
class Clock:
    """A clock that only moves when a test moves it."""

    time: datetime = datetime(2026, 12, 22, 9, 0, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.time

    def forward(self, **amount: float) -> None:
        """Let time pass."""
        self.time += timedelta(**amount)


@dataclass
class Bench:
    """A factory, its records and the stand-in, ready to play a run."""

    home: Path
    clock: Clock
    scenario: Path
    step: Path
    apps: tuple[App, ...]
    environment: dict[str, str]
    app: Path
    pulls: list[PullRequest] = field(default_factory=list)
    engine: Engine = field(init=False)
    people: People = field(init=False)
    records: Records = field(init=False)
    claude: ClaudeCode = field(init=False)

    def __post_init__(self) -> None:
        self.reload()

    def reload(self) -> None:
        """Read the settings again, as every new process does."""
        factory = load_factory(self.home)
        workflow = load_workflow(factory, self.home / ".factory" / "workflow.yaml")
        self.records = Records(self.home / ".factory" / "runs")
        desk = connect(factory, workflow, self.apps, self.records, clock=self.clock)
        self.engine, self.people = desk.engine, desk.people
        program = [sys.executable, str(STAND_IN), str(self.scenario)]
        self.claude = ClaudeCode(self.home, self.environment, program)

    def settings(self, change: dict[str, Any]) -> None:
        """Change top-level parts of workflow.yaml."""
        path = self.home / ".factory" / "workflow.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for name, value in change.items():
            data[name] = {**data[name], **value} if isinstance(value, dict) else value
        path.write_text(yaml.safe_dump(data), encoding="utf-8")
        self.reload()

    def play(self, moves: dict[str, list[dict[str, Any]]], **form: Any) -> None:
        """Say what the agents do, and what the intake decides."""
        plan = {"intake": {**FORM, **form}, "moves": moves}
        self.scenario.write_text(json.dumps(plan), encoding="utf-8")

    def start(self, run: str = RUN, by: str = RAVI) -> None:
        """Open a run."""
        self.engine.start(run, "Please add a list of amenities.", by, "a test")

    def one_step(self, run: str = RUN, minutes: float = 1) -> str:
        """Plan, work and save one step."""
        planned = self.engine.plan(run, self.step)
        if planned.folder is None:
            return planned.message
        self.work(planned.folder)
        self.clock.forward(minutes=minutes)
        said = self.engine.save(run, planned.folder)
        pull = self.engine.pull_request(run)
        if pull:
            self.pulls.append(pull)
            said += self.people.proposed(run, f"{PULL}{len(self.pulls)}", TESTED)
        return said

    def work(self, folder: StepFolder) -> None:
        """What the three machines without records do with a prepared step."""
        if folder.order().code:
            copy = self.home.with_name("copy")
            shutil.rmtree(copy, ignore_errors=True)
            shutil.copytree(self.app, copy)
            lay_out(folder, copy)
        run_agent(self.claude, folder)
        try_out(folder)

    def approve(self, gate: str, run: str = RUN, by: str = RAVI) -> str:
        """Approve a gate. At Gate 3, GitHub merges the change into the app."""
        said = self.people.approve(run, gate, by)
        address = self.state(run).to_merge
        if address:
            pull = self.pulls[int(address.removeprefix(PULL)) - 1]
            patch = self.home.with_name("pull.patch")
            patch.write_text(pull.patch, encoding="utf-8")
            Code(self.app, self.home.with_name("git")).apply(patch)
            said += self.people.merged(run)
        return said

    def go(self, run: str = RUN) -> RunState:
        """Take steps until the run waits, stops or ends."""
        while self.state(run).status == "ready":
            self.one_step(run)
        return self.state(run)

    def plan(self, run: str = RUN) -> Planned:
        """Only plan a step."""
        return self.engine.plan(run, self.step)

    def state(self, run: str = RUN) -> RunState:
        """The run as it is on disk."""
        return self.records.load(run)

    def files(self, run: str = RUN) -> set[str]:
        """Every file in the run's folder."""
        folder = self.records.folder(run)
        return {p.relative_to(folder).as_posix() for p in folder.rglob("*")}

    def seen(self) -> Iterator[dict[str, Any]]:
        """What the stand-in saw in each session."""
        text = self.scenario.with_suffix(".seen").read_text(encoding="utf-8")
        for line in text.splitlines():
            yield json.loads(line)

    def last_seen(self, agent: str) -> dict[str, Any]:
        """The latest session of one agent."""
        return [seen for seen in self.seen() if seen["agent"] == agent][-1]


def write_apps(home: Path) -> None:
    """The real settings for apps, with the tiny app's code in place of PropertyOS's."""
    settings = REPO / ".factory"
    for guides in ("maps", "brands", "rules", "packs"):
        shutil.copytree(settings / guides, home / ".factory" / guides)
    apps = yaml.safe_load((settings / "apps.yaml").read_text(encoding="utf-8"))
    code = {name: value for name, value in asdict(TINY).items() if value}
    next(app for app in apps["apps"] if app["name"] == "PropertyOS")["code"] = code
    # JSON is YAML too, and it has no special form for a tuple.
    (home / ".factory" / "apps.yaml").write_text(json.dumps(apps))


@pytest.fixture
def bench(tmp_path: Path) -> Bench:
    """A factory in which all 13 agents count as built."""
    home = tmp_path / "factory"
    for name in ("schemas", "checks", "permissions", "agents"):
        shutil.copytree(REPO / name, home / name)
    (home / ".factory").mkdir()
    shutil.copy(REPO / "roster.yaml", home)
    for name in (
        "workflow.yaml",
        "standards.md",
        "prices.yaml",
        "screens.md",
        "situations.md",
        "product-standard.md",
    ):
        shutil.copy(REPO / ".factory" / name, home / ".factory")
    for agent in load_factory(home).agents:
        (home / "agents" / f"{agent}.md").touch()
        rules = home / "permissions" / f"{agent}.json"
        if not rules.exists():
            rules.write_text('{"permissions": {"allow": [], "deny": []}}')
    app = tmp_path / "app"
    shutil.copytree(TINY_APP, app)
    apps = (
        App("PropertyOS", "Property management", TINY_REPO, code=TINY),
        App("Harbour", "For a client", TINY_REPO, "Harbour Retail", "SOW 7", code=TINY),
        App("Orchid", "A client's app", client="Orchid Clinics"),
    )
    environment = {
        "PATH": "/usr/bin:/bin",
        "CLAUDE_CODE_OAUTH_TOKEN": "stand-in",
        "GITHUB_TOKEN": "must not be seen",
        "AWS_SECRET_ACCESS_KEY": "must not be seen",
    }
    scenario, step = tmp_path / "plan.json", tmp_path / "step"
    ready = Bench(home, Clock(), scenario, step, apps, environment, app)
    ready.play({})
    return ready
