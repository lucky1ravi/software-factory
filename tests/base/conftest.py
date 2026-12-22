"""A whole factory for each test, with every agent played by a stand-in."""

from __future__ import annotations

import json
import shutil
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
import yaml

from factory.claude import ClaudeCode
from factory.config import App, load_factory, load_workflow
from factory.engine import Engine, Planned
from factory.flow import Flow
from factory.messages import Messages
from factory.people import People
from factory.records import Records
from factory.state import RunState

REPO = Path(__file__).parents[2]
STAND_IN = Path(__file__).with_name("stand_in_claude.py")
RAVI = "lucky1ravi"
RUN = "0042-test"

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
        flow = Flow(factory, workflow, self.clock)
        messages = Messages(factory, workflow)
        self.engine = Engine(flow, self.records, self.apps, messages)
        self.people = People(flow, self.records, messages)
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
        planned.folder.write_result(self.claude.run(planned.folder))
        self.clock.forward(minutes=minutes)
        return self.engine.save(run, planned.folder)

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


@pytest.fixture
def bench(tmp_path: Path) -> Bench:
    """A factory in which all 13 agents count as built."""
    home = tmp_path / "factory"
    for name in ("schemas", "checks", "permissions", "agents"):
        shutil.copytree(REPO / name, home / name)
    (home / ".factory").mkdir()
    shutil.copy(REPO / "roster.yaml", home)
    shutil.copy(REPO / ".factory" / "workflow.yaml", home / ".factory")
    for agent in load_factory(home).agents:
        (home / "agents" / f"{agent}.md").touch()
        (home / "permissions" / f"{agent}.json").touch()
    apps = (
        App("PropertyOS", "Property management"),
        App("Harbour", "A client's app", client="Harbour Retail", consent="SOW 7"),
        App("Orchid", "A client's app", client="Orchid Clinics"),
    )
    environment = {
        "PATH": "/usr/bin:/bin",
        "CLAUDE_CODE_OAUTH_TOKEN": "stand-in",
        "GITHUB_TOKEN": "must not be seen",
        "AWS_SECRET_ACCESS_KEY": "must not be seen",
    }
    ready = Bench(
        home, Clock(), tmp_path / "plan.json", tmp_path / "step", apps, environment
    )
    ready.play({})
    return ready
