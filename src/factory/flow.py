"""How a run moves: on to the next step, to a wait, to a stop or to the end."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from factory import decisions
from factory.config import AgentSpec, Factory, Workflow, read_yaml
from factory.errors import ConfigError
from factory.milestones import FIRST_HELD
from factory.routes import RouteStep, for_tasks, task_order
from factory.state import Clock, Event, RunState, Waiting, WaitKind

CONTROL = "control program"
TASKS_FILE = "08-tasks.yaml"
MERGE_GATE = "gate-3"
# Before a person approves the release, the design documents say what was built.
LAST_GATE = "gate-4"
# A new app of any kind gets its first project from an agent, and a person merges it
# before anything else is built on it.
FIRST_AGENT, FIRST_GATE = "project-starter", "gate-0"
MERGE_GATES = (MERGE_GATE, FIRST_GATE)
CHANGES_CODE = ("source", "infra", "docs", "project")


def _nothing(_state: RunState, _folder: Path) -> str:
    return ""


def _none(_state: RunState, _folder: Path) -> list[str]:
    return []


def _no_reason(_state: RunState, _folder: Path, _gate: str) -> str:
    return ""


class Flow:
    """Changes a run's position and status. It never saves anything itself."""

    def __init__(self, factory: Factory, workflow: Workflow, clock: Clock) -> None:
        self.factory = factory
        self.workflow = workflow
        self.clock = clock
        # Says which earlier run a step has to wait for. See `factory.milestones`.
        self.held: Callable[[RunState, Path], str] = _nothing
        # Keeps what a finished run wrote for its product. See `factory.product`.
        self.ended: Callable[[RunState, Path], list[str]] = _none
        # Says why a gate needs no person, if so. See `factory.product`.
        self.nothing_new: Callable[[RunState, Path, str], str] = _no_reason

    def maker(self, gate: str) -> AgentSpec | None:
        """The agent whose change goes into the app at this gate, if there is one."""
        spec = self.factory.agents[self.workflow.gates[gate].sends_back_to]
        return spec if spec.code and spec.code.changes in CHANGES_CODE else None

    def now(self) -> str:
        """The current time as text."""
        return self.clock().isoformat(timespec="seconds")

    def log(self, state: RunState, by: str, what: str) -> None:
        """Add a line to the audit log."""
        state.log.append(Event(self.now(), by, what))

    def wait(
        self,
        state: RunState,
        kind: WaitKind,
        what: str,
        note: str = "",
        back_to: int | None = None,
    ) -> None:
        """Hold the run until a person, or a missing agent, moves it on."""
        state.status = "waiting"
        state.waiting = Waiting(kind, what, self.now(), note, back_to)
        self.log(state, CONTROL, f"waits: {kind} {what}")

    def stop(self, state: RunState, by: str, reason: str) -> None:
        """Stop the run. Only a person can start it again."""
        state.status, state.waiting, state.stop_reason = "stopped", None, reason
        self.log(state, by, f"stopped: {reason}")

    def go_to(self, state: RunState, position: int, folder: Path) -> None:
        """Move to a step, then work out what can happen there."""
        state.position = position
        self.settle(state, folder)

    def settle(self, state: RunState, folder: Path) -> None:
        """Work out what can happen at the current step."""
        state.stop_reason = None
        if state.position >= len(state.route):
            state.status, state.waiting = "done", None
            self.log(state, CONTROL, "finished")
            for said in self.ended(state, folder):
                self.log(state, CONTROL, said)
            return
        step = state.step
        if step.app:
            # What a step does to an app, it does to the app whose turn it is.
            state.app = step.app
        if step.kind == "each_task":
            self._open_tasks(state, folder)
        elif step.name == LAST_GATE and self._has_more_to_describe(state, folder):
            state.insert_step(RouteStep("agent", decisions.WRITER))
            self.log(state, CONTROL, "the design documents follow what was said")
            state.status, state.waiting = "ready", None
        elif step.kind == "gate":
            if why := self.nothing_new(state, folder, step.name):
                self.log(state, CONTROL, f"{step.name} needs no approval: {why}")
                self.go_to(state, state.position + 1, folder)
                return
            self.wait(state, "gate", step.name)
        elif step.name == FIRST_HELD and (earlier := self.held(state, folder)):
            self.wait(state, "earlier", earlier, back_to=state.position)
        elif self.factory.is_built(step.name):
            state.status, state.waiting = "ready", None
        else:
            self.wait(state, "agent", step.name, back_to=self._last_agent(state))

    def _has_more_to_describe(self, state: RunState, folder: Path) -> bool:
        """Whether a person has said something since the design documents were written.

        Then their writer takes one more step before the gate. It changes what the
        answers and comments touch, and the gate shows which chapters changed.
        """
        wrote = decisions.last_written(state.attempts)
        if wrote is None or not self.factory.is_built(decisions.WRITER):
            return False
        return bool(decisions.said_since(folder, wrote))

    def fresh_start(self, state: RunState) -> None:
        """A person has stepped in, so rounds and repeats count from zero."""
        state.fresh_from = len(state.attempts)
        state.rounds.clear()
        state.failures.clear()

    def last_step_of(self, state: RunState, agent: str, task: str | None) -> int | None:
        """The latest earlier step where this agent worked, for the same task.

        In a run with several apps, also for the same app, or for all of them.
        """
        here = state.route[min(state.position, len(state.route) - 1)].app
        for position in range(state.position - 1, -1, -1):
            step = state.route[position]
            same_task = task is None or step.task in (task, None)
            same_app = step.app is None or here is None or step.app == here
            if step.kind == "agent" and step.name == agent and same_task and same_app:
                return position
        return None

    def agent_step(self, state: RunState) -> int | None:
        """The agent's step where the run is, or else the latest one before it."""
        if state.position < len(state.route) and state.step.kind == "agent":
            return state.position
        return self._last_agent(state)

    def _last_agent(self, state: RunState) -> int | None:
        for position in range(state.position - 1, -1, -1):
            if state.route[position].kind == "agent":
                return position
        return None

    def _open_tasks(self, state: RunState, folder: Path) -> None:
        group = state.step
        try:
            tasks = read_yaml(folder / state.part / TASKS_FILE)
            order = task_order(tasks["tasks"])
        except (ConfigError, KeyError, TypeError) as error:
            back = self._last_agent(state)
            note = f"{TASKS_FILE} can't be used: {error}"
            self.wait(state, "decision", "task-planner", note, back)
            return
        state.route[state.position : state.position + 1] = for_tasks(group, order)
        self.settle(state, folder)
