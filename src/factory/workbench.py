"""What each machine does with an app's code.

lay_out    the first machine: put earlier changes on the code, and pack it
run_agent  the agent's machine: let the agent work, and keep only its changes
try_out    a clean machine: run the tests on the changed code
"""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Sequence
from pathlib import Path

from factory.claude import ClaudeCode
from factory.code import (
    Code,
    CodeOrder,
    TestRun,
    pack,
    plan_servers,
    run_tests,
    set_up,
    unpack,
)
from factory.errors import RecordError
from factory.infrastructure import ServerPlan
from factory.stepfolder import APP, AgentResult, StepFolder

SET_UP_SECONDS = 900
TEST_SECONDS = 1200
HISTORY = "history"


def lay_out(folder: StepFolder, code: Path) -> None:
    """Put the accepted changes of earlier steps on the app's code, and pack it.

    A change that doesn't fit any more ends the step. The agent never starts then.
    """
    with tempfile.TemporaryDirectory() as place:
        copy = Code(code, Path(place) / HISTORY)
        try:
            for patch in sorted(folder.patches.glob("*.patch")):
                copy.apply(patch)
        except RecordError as error:
            problem = f"Earlier work doesn't fit the app's code any more. {error}"
            folder.write_result(AgentResult(ok=False, problem=problem))
            return
    pack(code, folder.archive)


def run_agent(claude: ClaudeCode, folder: StepFolder) -> AgentResult:
    """Run the session of a prepared step, with the app's code if it needs it."""
    earlier = folder.result()
    if earlier:
        return earlier
    order = folder.order().code
    if order is None:
        result = claude.run(folder)
    else:
        try:
            code = _open_code(folder, order)
        except RecordError as error:
            result = AgentResult(ok=False, problem=str(error))
        else:
            result = claude.run(folder)
            folder.patch.write_text(code.patch(), encoding="utf-8")
        shutil.rmtree(folder.app, ignore_errors=True)
    folder.write_result(result)
    return result


def try_out(folder: StepFolder) -> None:
    """Run the tests that decide, on a machine that the agent never saw."""
    order = folder.order().code
    if order is None or order.command is None or not folder.patch.is_file():
        return
    patches = [folder.patch, *sorted(folder.hidden.glob("*.patch"))]
    with tempfile.TemporaryDirectory() as place:
        copy = Path(place) / APP
        unpack(folder.archive, copy)
        # If this fails, it isn't the agent's fault. The step gets another try.
        set_up(copy, order, SET_UP_SECONDS)
        if order.plan:
            _plan_out(folder, order, copy)
            return
        before = None
        if order.coverage:
            before = run_tests(copy, order, order.command, TEST_SECONDS)
        runs = [
            TestRun(1, (), problem)
            for problem in _apply(Code(copy, Path(place) / HISTORY), patches)
        ] or [
            run_tests(copy, order, order.command, TEST_SECONDS)
            for _ in range(order.times)
        ]
    folder.write_runs(runs, before)


def _plan_out(folder: StepFolder, order: CodeOrder, copy: Path) -> None:
    """Find out what a change does to the servers. Without a change, nothing."""
    plan = ServerPlan()
    if folder.patch.read_text(encoding="utf-8").strip():
        with tempfile.TemporaryDirectory() as place:
            Code(copy, Path(place) / HISTORY).apply(folder.patch)
        plan = plan_servers(copy, order, TEST_SECONDS)
    folder.write_servers(plan)


def _apply(code: Code, patches: Sequence[Path]) -> list[str]:
    """Put patches on the code. Returns what the agent has to know if one fails."""
    try:
        for patch in patches:
            code.apply(patch)
    except RecordError as error:
        return [str(error)]
    return []


def _open_code(folder: StepFolder, order: CodeOrder) -> Code:
    """Unpack the code for the agent, with its own work from the last try."""
    unpack(folder.archive, folder.app)
    code = Code(folder.app, folder.path / HISTORY)
    code.remember()
    if folder.draft.is_file():
        code.apply(folder.draft)
    set_up(folder.app, order, SET_UP_SECONDS)
    return code
