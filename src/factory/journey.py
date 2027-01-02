"""A made-up product taken through the factory, to see the journey work.

An agent's test shows one agent. This plays whole runs with the real engine, as far
as they go without an app's code: the product's request from its first sorting to the
approval of its design, and then one of its milestones up to the same point. A scripted
client answers the questions, and the test approves every gate that stops, in records
of its own. The real factory's records aren't touched.

What it shows is what only a whole run can: that the product is cut, that its run
ends with one set of documents, that a milestone is handed them, and at which gates
the milestone stops for a person.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from factory import milestones, papers, product
from factory.agent_tests import Case
from factory.desk import Desk, connect
from factory.flow import CONTROL
from factory.records import Records
from factory.written_tests import Bench

# How often one run may be moved on, so that a loop ends.
MOST_MOVES = 80
FORM = "### New app name\n\n{app}\n\n### New app kind\n\n{kind}\n"
KIND = "Web app with sign-in and a database"


@dataclass(frozen=True)
class Journey:
    """The product to ask for, and what its client knows."""

    app: str
    request: str
    client: str
    milestone: str = "M1"


def load(path: Path) -> Journey:
    """Read a journey from a file."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return Journey(
        raw["app"], raw["request"], raw["client"], raw.get("milestone", "M1")
    )


def play(bench: Bench, journey: Journey) -> dict[str, Any]:
    """Play the product's run and one milestone. Says what happened in each."""
    records = Records(bench.out / "journey" / "runs")
    desk = connect(bench.factory, bench.workflow, bench.apps, records)
    by = bench.workflow.approvers[0]
    asked = journey.request.rstrip() + "\n\n" + FORM.format(app=journey.app, kind=KIND)
    case = Case("journey", {}, {}, journey.client)
    # A journey that was cut off goes on where it was, with the records it kept.
    if not records.exists("0001-product"):
        desk.engine.start("0001-product", asked, by, "a test")
    whole = _move(bench, desk, "0001-product", case, by)
    if whole["status"] == "done" and not _documents(records.folder("0001-product")):
        # It began before there was a Design Writer. A person can ask for them later.
        desk.people.write_documents("0001-product", by)
        whole = _move(bench, desk, "0001-product", case, by)
    report: dict[str, Any] = {"product": whole}
    needs = milestones.needs(records, journey.app)
    if whole["status"] != "done" or not needs:
        return report
    listed = yaml.safe_load(milestones.kept(records, journey.app).read_text("utf-8"))
    mine = next(
        one for one in listed["modules"] if str(one["id"]).upper() == journey.milestone
    )
    report["milestones"] = [
        {
            "id": one["id"],
            "name": one.get("name"),
            "requirements": len(one.get("requirements") or []),
            "depends_on": one.get("depends_on") or [],
            "needs_from_you": one.get("needs_from_you") or [],
        }
        for one in listed["modules"]
    ]
    title = f"# {journey.app} {journey.milestone}: {mine.get('name', '')}"
    text = f"{title}\n\n{str(mine['request']).strip()}\n\n"
    run = _milestone_run(records)
    if not records.exists(run):
        form = FORM.format(app=journey.app, kind=KIND)
        desk.engine.start(run, text + form, by, "a test")
    report["milestone"] = _move(bench, desk, run, case, by)
    kept = product.store(records, journey.app)
    report["documents"] = sorted(
        path.relative_to(kept).as_posix()
        for path in kept.rglob("*")
        if path.is_file() and "pictures" not in path.parts
    )
    return report


def _documents(folder: Path) -> bool:
    """Whether a run has any of the four design documents."""
    return any((folder / name).is_file() for name in papers.files())


def _milestone_run(records: Records) -> str:
    """The run to play the milestone in, or to go on with.

    A milestone that got the product's other documents before the four were written
    is played once more with them, also when the journey was cut off in between.
    """
    first = "0002-milestone"
    if not records.exists(first):
        return first
    folder = records.folder(first)
    if (folder / product.MILESTONE).is_file() and not _documents(folder):
        return "0003-milestone"
    return first


def _move(bench: Bench, desk: Desk, run: str, case: Case, by: str) -> dict[str, Any]:
    """Let the agents work, the client answer and the test approve, until the run
    ends or needs something that a test can't give."""
    ended = ""
    for _ in range(MOST_MOVES):
        state = desk.records.load(run)
        waiting = state.waiting
        if state.status == "ready":
            planned = desk.engine.plan(run, bench.out / "journey" / "step")
            if not planned.folder:
                ended = planned.message
                break
            if planned.folder.order().code:
                ended = f"{state.step.name} needs the app's code, which a test hasn't."
                break
            bench._session(case, planned.folder)  # noqa: SLF001
            desk.engine.save(run, planned.folder)
        elif waiting and waiting.kind == "answer":
            reply = bench._reply(case, waiting.note).answer  # noqa: SLF001
            if reply is None:
                ended = "The client gave no answer."
                break
            lines = [f"{a['number']}: {a['answer']}" for a in reply["answers"]]
            desk.people.answer(run, by, "\n".join(lines))
        elif waiting and waiting.kind == "gate":
            desk.people.approve(run, waiting.what, by)
        elif waiting and waiting.kind == "plan" and run in desk.people.go_on():
            # The Claude plan works again, so the step is tried once more.
            continue
        else:
            if waiting:
                ended = f"It waits: {waiting.kind} {waiting.what}. {waiting.note}"
            break
    state = desk.records.load(run)
    folder = desk.records.folder(run)
    passed = [
        e.what for e in state.log if e.by == CONTROL and "needs no approval" in e.what
    ]
    return {
        "status": state.status,
        "ended": ended or state.stop_reason or "",
        "type": state.type,
        "size": state.size,
        "usd": round(state.spent_usd, 2),
        "steps": [f"{a.agent}: {a.outcome}" for a in state.attempts],
        # From the records, so that a journey that went on names the earlier ones too.
        "gates_approved_by_the_test": [one.gate for one in state.approvals],
        "gates_without_a_person": passed,
        "route": [step.name for step in state.route],
        "position": state.position,
        "log": [f"{e.by}: {e.what}" for e in state.log],
        "files": {
            path.relative_to(folder).as_posix(): path.read_text(
                "utf-8", errors="replace"
            )
            for path in sorted(folder.rglob("*"))
            if path.is_file()
            and path.suffix in (".md", ".yaml")
            and not {"kit", "lessons", "sources"} & set(path.relative_to(folder).parts)
        },
    }
