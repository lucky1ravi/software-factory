"""Runs the agents' steps: start a run, plan a step, save its result."""

from __future__ import annotations

import json
import re
import secrets
import shutil
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Any

import yaml

from factory import (
    additions,
    ahead,
    asking,
    creating,
    decisions,
    earlier,
    limits,
    milestones,
    product,
)
from factory import review as reviewing
from factory import several
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.code import Code, CodeOrder, by_file, new_file
from factory.config import AgentSpec, App, form_problems, read_yaml
from factory.documents import PRD, part, proposals, requirements
from factory.earlier import EARLIER_WORK
from factory.errors import LimitReachedError, NotAllowedError, RecordError
from factory.facts import FACTS, facts
from factory.findings import HIDDEN_FAILS
from factory.flow import (
    CONTROL,
    FIRST_AGENT,
    FIRST_GATE,
    LAST_GATE,
    TASKS_FILE,
    Flow,
)
from factory.guards import added, forbidden, secrets_in
from factory.known import known_text
from factory.learning import TESTS_AGENT, fault_rules, proposed_rules, show_examples
from factory.lesson_tests import save_case
from factory.lessons import (
    INTAKE,
    Lesson,
    LessonBook,
    broken_checks,
    for_agent,
    named,
    read_as,
)
from factory.messages import Messages, Ticket, bullets, numbered, quiet
from factory.new_app import KITS
from factory.pages import LOOK_MINUTES, kit_files
from factory.papers import standard_files
from factory.pending import MERGED, Pending, PullRequest, code_order, uses_code
from factory.records import Records
from factory.routes import RouteStep, conditions, folder_of, for_form
from factory.scan import load_settings
from factory.standard import IN_A_RUN
from factory.state import Attempt, RunState
from factory.stepfolder import (
    AgentResult,
    StepFolder,
    StepOrder,
    fingerprint,
    matches,
)
from factory.workbench import unpack_laid

REQUEST_FILE = "00-request.md"
# Where a run with several apps keeps each app's files.
APPS_FOLDER = "apps"
PRODUCT_PLAN = "product-plan.md"
# The route of a request that says "Plan first".
PLAN_DUTY = "plan"
# The steps of a route that a product with many requirements gets.
MANY = "many"
# What the second look at the size may change on the intake form.
SIZED_AGAIN = ("size", "reason")
# Files that are about one app. A step for one app never sees the joined ones.
OWN_GUIDES = (
    "code-map.md",
    "brand.md",
    "coding-rules.md",
    "industry.md",
    PRODUCT_PLAN,
    EARLIER_WORK,
)
# Kinds of request that can change several apps.
SEVERAL_TYPES = ("new_product", "change", "migration", "small_fix")
ANSWERS_FILE = decisions.ANSWERS
APPS_FILE = "apps.yaml"
# The checks on these agents look into the app's code.
READS = ("nothing", "docs")
# How the title of a pull request starts, by the part of the app that it changes.
KINDS = {
    "source": "",
    "infra": "Servers for: ",
    "docs": "Documents for: ",
    "project": "First project: ",
}
INTAKE_FORM = "01-intake"
TICKETS = "13-tickets.yaml"
LESSONS_DOC = "12-lessons.md"
# The app's description as the last agent rewrote it.
NEW_MAP = "12-code-map.md"
STARTER_MAP = "starter.md"
# Starters that are a working app already. The others get their first project from
# an agent, so there is nothing to design on yet.
STARTERS_WITH_A_MAP = ("page", "web", "android", "any")
REPORT_FORM = "14-report"
HAND_OVER_FORM = "hand-over"
# How the Task Planner's note about a person's first steps starts.
BEFORE_FIRST = "Before the first task:"
# Where a hand-over that failed a check waits for its correction.
DRAFTS = "drafts"
DRAFT_CHANGE = "app.patch"
UNTESTED = "The tests didn't run on the second machine."
BUSY = (
    "The tests didn't run, because a package server was too busy. The agent's work is "
    "kept, so only the tests run again."
)
# The finished work of such a step, in the run's folder.
KEPT_WORK = "kept-work"
# A step that is this far over its time has crashed without telling anyone.
GRACE = timedelta(minutes=10)
# Getting an app's packages, and testing the change on a second machine.
CODE_SECONDS = 45 * 60
PROTOTYPER, DESIGN_JUDGE = "prototype-builder", "design-reviewer"
# What only the agent for the design documents hands over.
DOCUMENTS = "documents/*.md"
FIRST_APPROVAL = "gate-1"
# What an agent is told when it is started again, with pictures of its page.
SECOND_LOOK = """\
This is your second look. You have made the prototype in `prototype/parts/`. Since then
a program has joined it, opened every screen in a browser and used it. Follow "The
second look" in your instructions: solve every problem in `prototype/pages.json`, look
at each picture in `prototype/pictures/`, and make the weak pages really good. {inputs}
Write only in `prototype/parts/` and your notes, then fill in the hand-over form for the
whole work."""
SECOND_READING = """\
This is the second reading of your four design documents. They are in `documents/`, with
`05-additions.md`. Follow "The second reader" in your instructions. {inputs} Change the
documents in place, then fill in the hand-over form for the whole work."""
BROKEN_TRIES = 2
# After a person's answers or comments, a few places of the documents change. One
# more reading shows whether every place follows, and the person doesn't wait for four.
AFTER_AN_ANSWER = 1

BUILDER = "builder"
GOES_ON = "The run goes on when it is ready."
# What the Builder has offered to a person who had no way to do it.
CANT_HAPPEN = re.compile(
    r"\b(after|with|at) (the next|a later) task\b"
    r"|\b(skip|delete|remove|disable) (the|this|that) (hidden |acceptance )?test\b"
    r"|\b(change|edit|fix) (the|this|that) (hidden|acceptance) test\b",
    re.IGNORECASE,
)
# Possible only for a test of the app itself, which the question then names by its file.
CHANGE_A_TEST = re.compile(r"\b(change|edit|fix) (the|this|that) test\b", re.IGNORECASE)
TEST_FILE = re.compile(r"[\w./-]*(\.(test|spec)\.[jt]sx?|Tests?\.java|_test\.py)\b")
# The tests of this run and the hidden ones. No answer lets the Builder change them.
LOCKED_TEST = re.compile(r"acceptance|held.?out", re.IGNORECASE)
ASKS_TO_CHANGE = re.compile(
    r"\b(may|can|could|should|shall) (i|we) "
    r"(change|edit|update|fix|rewrite|adjust|delete|remove|skip)\b[^?]*\btests?\b",
    re.IGNORECASE,
)
OFFER_WHAT_CAN_HAPPEN = (
    "Offer only choices that you can carry out yourself once one is picked. Nobody "
    "can change or skip a test from your question, or judge it after a later task."
)
HIDDEN_TEST = re.compile(r"\b(hidden|held-back|held-out) tests?\b", re.IGNORECASE)
NO_QUESTION_ABOUT_HIDDEN = (
    "A hidden test that fails isn't a reason to ask. Look once more for a fault in "
    "your work. If you find none, hand over as done and say in the build log what you "
    "think the test waits for. The factory moves it to a later task when it can."
)


@dataclass(frozen=True)
class Planned:
    """The next step to run, if there is one, and what to tell people."""

    folder: StepFolder | None
    message: str


class Engine:
    """Plans steps and judges results. It never talks to a model itself."""

    def __init__(
        self, flow: Flow, records: Records, apps: Sequence[App], messages: Messages
    ) -> None:
        self.flow = flow
        at_once = flow.workflow.milestones_at_once
        flow.held = partial(milestones.held_by, records, at_once=at_once)
        flow.ended = partial(product.ended, records)
        if flow.workflow.milestones_ask_what_is_new:
            flow.nothing_new = product.nothing_new
        self.factory = flow.factory
        self.workflow = flow.workflow
        self.records = records
        self.apps = tuple(apps)
        self.messages = messages
        self.lessons = LessonBook(records.root)

    def start(
        self,
        run_id: str,
        request: str,
        by: str,
        source: str,
        attached: Mapping[str, bytes] | None = None,
    ) -> RunState:
        """Open a run for one request. The first step is always the intake."""
        if not request.strip():
            raise NotAllowedError("The request is empty.")
        listed = [{"name": app.name, "about": app.about} for app in self.apps]
        files = {REQUEST_FILE: request, APPS_FILE: _yaml({"apps": listed})}
        files |= {path.name: path.read_text("utf-8") for path in self.workflow.shared}
        intake = self.workflow.routes["small_fix"][0]
        state = self._open(run_id, [intake], files, by, source)
        self._attach(run_id, attached)
        return state

    def start_duty(
        self,
        run_id: str,
        duty: str,
        files: Mapping[str, str],
        by: str,
        app: str | None,
        attached: Mapping[str, bytes] | None = None,
    ) -> RunState:
        """Open a run that no request started, such as a look at the signals."""
        known = next((one for one in self.apps if one.name == app), None)
        if app and known is None:
            raise NotAllowedError(f"The settings don't know the app {app}.")
        guides = dict(known.guides) if known else {}
        if known and self.records.memory(known.name).is_file():
            plan = self.records.memory(known.name).read_text(encoding="utf-8")
            guides["product-plan.md"] = plan
        if duty == PLAN_DUTY:
            # A plan settles what every product has for the whole product. Like a
            # request, it keeps the list that it started with.
            guides |= {
                path.name: path.read_text("utf-8")
                for path in self.workflow.shared
                if path.name == IN_A_RUN
            }
            # With the map, what finished work did shows what the app has today.
            if known and (done := earlier.work(self.records, known.name)):
                guides[EARLIER_WORK] = done
        route = list(self.workflow.routes[duty])
        state = self._open(run_id, route, {**guides, **files}, by, "a duty")
        state.type, state.app = duty, app
        self._attach(run_id, attached)
        self.records.save(state)
        return state

    def _attach(self, run_id: str, attached: Mapping[str, bytes] | None) -> None:
        """Put what a person attached into the run's folder."""
        for name, data in (attached or {}).items():
            path = self.records.folder(run_id) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def _open(
        self,
        run_id: str,
        route: list[RouteStep],
        files: Mapping[str, str],
        by: str,
        source: str,
    ) -> RunState:
        if self.records.exists(run_id):
            raise NotAllowedError(f"The run {run_id} already exists.")
        small = self.workflow.limits.runs["S"]
        state = RunState(
            run_id=run_id,
            started_by=by,
            started_at=self.flow.now(),
            source=source,
            limit_usd=small.usd,
            limit_hours=small.hours,
            route=route,
        )
        folder = self.records.folder(run_id)
        folder.mkdir(parents=True)
        for name, text in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")
        self.flow.log(state, by, f"started from {source}")
        self.flow.settle(state, folder)
        self.records.save(state)
        return state

    def plan(self, run_id: str, out: Path) -> Planned:
        """Prepare the next step, unless the run waits, is stopped or is out."""
        order = self.records.stop_order()
        if order:
            raise NotAllowedError(
                f"Everything is stopped by {order.by}: {order.reason} "
                "Reply `/resume all` to go on."
            )
        state = self.records.load(run_id)
        self._close_if_crashed(state)
        for late in state.ahead:
            if late.ended_at is None and is_overdue(late, self.flow.clock()):
                self._close(late, None)
                late.outcome, late.problems = "broken", ["It never reported back."]
        if state.status != "ready":
            self.records.save(state)
            return Planned(None, self.messages.now(state))
        app = self._app(state)
        self._put_the_project_first(state, app)
        self._bring_up_to_date(state)
        spec = self.factory.agents[state.step.name]
        with_code = uses_code(spec, state.step)
        together: tuple[App, ...] = ()
        if with_code and spec.code and spec.code.optional:
            with_code = bool(app and app.code and app.repo)
            if state.apps:
                # All of them or none: one app's code would mislead about the others.
                known = {a.name: a for a in self.apps}
                found = [known.get(name) for name in state.apps]
                together = tuple(a for a in found if a and a.code and a.repo)
                with_code = len(together) == len(state.apps)
        if with_code and (app is None or app.code is None):
            self.flow.wait(state, "code", spec.name, back_to=state.position)
            self.records.save(state)
            return Planned(None, self.messages.now(state))
        early = ahead.latest(state, state.position) if spec.name == BUILDER else None
        if early and early.ended_at is None and not early.token:
            # It was asked for and never began, so nobody waits for it.
            self._close(early, None)
            early.usd, early.outcome = 0.0, "broken"
        if early and early.ended_at is None:
            self.records.save(state)
            task = state.step.task
            return Planned(None, f"Task {task} is being built already. {GOES_ON}")
        try:
            allowed = limits.allowance(
                spec, state, self._spent_today(), self.workflow.limits
            )
        except LimitReachedError as error:
            self.flow.stop(state, CONTROL, str(error))
            self.records.save(state)
            return Planned(None, self.messages.now(state))
        code = self._code_order(spec, app) if with_code and app else None
        if code and together:
            code = replace(
                code,
                apps=tuple(
                    (several.link_name(a.name), a.repo or "", a.code.branch)
                    for a in together
                    if a.code
                ),
            )
        folder, token = self._prepare(state, spec, allowed, code, out)
        if early and early.outcome == "passed":
            self._take_ahead(state, early, folder)
        kept = self.records.folder(run_id) / KEPT_WORK
        if kept.is_dir() and _only_the_tests_are_missing(state, spec.name):
            folder.take_work(kept)
        state.attempts.append(
            Attempt(
                agent=spec.name,
                position=state.position,
                token=token,
                started_at=self.flow.now(),
                limit_usd=allowed.counts_usd,
                limit_seconds=allowed.seconds,
                task=state.step.task,
                spare_seconds=_spare(spec, code),
            )
        )
        state.status = "working"
        if spec.name == BUILDER:
            self._build_ahead(state, spec)
        self.records.save(state)
        return Planned(folder, self.messages.now(state))

    def wanted_ahead(self, run_id: str) -> list[str]:
        """The tasks whose build before their turn still has to be started."""
        state = self.records.load(run_id)
        return [
            attempt.task
            for attempt in state.ahead
            if attempt.task and not attempt.token and attempt.ended_at is None
        ]

    def waits_for_task(self, run_id: str, task: str) -> bool:
        """Whether the run is at the Builder's step for this task, and can go on."""
        state = self.records.load(run_id)
        if state.status != "ready" or state.position >= len(state.route):
            return False
        return (state.step.name, state.step.task) == (BUILDER, task)

    def plan_ahead(self, run_id: str, task: str, out: Path) -> Planned:
        """Prepare the build of a task before its turn."""
        state = self.records.load(run_id)
        attempt = next(
            (
                one
                for one in state.ahead
                if one.task == task and not one.token and one.ended_at is None
            ),
            None,
        )
        if attempt is None:
            return Planned(None, f"No build of task {task} is wanted.")
        view = self._seen_from(state, attempt)
        spec, app = self.factory.agents[attempt.agent], self._app(view)
        stopped = self.records.stop_order() or not ahead.still_ahead(state, attempt)
        if stopped or app is None or app.code is None:
            return self._give_up(state, attempt, "The run moved on before it started.")
        try:
            allowed = limits.allowance(
                spec, state, self._spent_today(), self.workflow.limits
            )
        except LimitReachedError as error:
            return self._give_up(state, attempt, str(error))
        code = self._code_order(spec, app)
        folder, attempt.token = self._prepare(view, spec, allowed, code, out)
        attempt.limit_seconds = allowed.seconds
        attempt.files = ahead.basis(self.records.work(view), self._pending(view))
        self.records.save(state)
        return Planned(folder, f"Task {task} is built before its turn.")

    def save_ahead(self, run_id: str, task: str, folder: StepFolder) -> bool:
        """Keep a build until its turn. Returns whether the run waits for it."""
        state = self.records.load(run_id)
        token = folder.order().token
        mine = (one for one in state.ahead if one.token == token and one.task == task)
        attempt = next(mine, None)
        if attempt is None or attempt.ended_at is not None:
            raise RecordError("This result belongs to an older try, so it isn't used.")
        result = folder.result()
        self._close(attempt, result)
        view = self._seen_from(state, attempt)
        if problem := self._unusable(state, view, attempt, folder, result):
            attempt.outcome, attempt.problems = "broken", [problem]
            self.flow.log(state, CONTROL, f"the early build of {task} is not used")
        else:
            attempt.outcome = "passed"
            target = ahead.place(self.records.work(view), task)
            shutil.rmtree(target, ignore_errors=True)
            folder.keep_work(target)
            self.flow.log(state, CONTROL, f"{task} is built, and waits for its turn")
        self.records.save(state)
        return state.status == "ready" and state.position == attempt.position

    def _unusable(
        self,
        state: RunState,
        view: RunState,
        attempt: Attempt,
        folder: StepFolder,
        result: AgentResult | None,
    ) -> str:
        """Why a finished early build can't be kept. Empty when it can."""
        if result is None or not result.ok:
            return (result and result.problem) or "It never reported back."
        if not ahead.still_ahead(state, attempt):
            return "The run moved on."
        order = folder.order().code
        changed = by_file(folder.patch) if folder.patch.is_file() else {}
        if not order or not changed:
            return "Nothing was changed."
        # The same guards as for any step, before a file is kept in the records.
        spec = self.factory.agents[attempt.agent]
        strays = folder.changes().outside(spec.hands_over) + forbidden(changed, order)
        if strays or secrets_in({**_texts(folder), **added(changed)}):
            return "It changed or wrote something that it must not."
        now = ahead.basis(self.records.work(view), self._pending(view))
        return "" if now == attempt.files else "The tasks or their tests changed."

    def _give_up(self, state: RunState, attempt: Attempt, why: str) -> Planned:
        self._close(attempt, None)
        attempt.usd, attempt.outcome, attempt.problems = 0.0, "broken", [why]
        self.records.save(state)
        return Planned(None, why)

    def _seen_from(self, state: RunState, attempt: Attempt) -> RunState:
        """The run as it looks to a build that is done before its turn."""
        app = state.route[attempt.position].app if state.route else None
        return replace(
            state,
            position=min(attempt.position, len(state.route) - 1),
            app=app or state.app,
            to_fix=[],
            learning=[],
            rounds={},
            failures={},
        )

    def _build_ahead(self, state: RunState, spec: AgentSpec) -> None:
        """Ask for the other tasks that can be built while this one is."""
        most = self.workflow.limits.builds_at_once - 1
        if most < 1 or not state.step.task:
            return
        tasks = read_yaml(self.records.work(state) / TASKS_FILE)["tasks"]
        warn_at = self.workflow.limits.warn_at
        for position in ahead.free_positions(state, tasks):
            if sum(one.ended_at is None for one in state.ahead) >= most:
                return
            if any(one.position == position for one in state.paid):
                continue
            usd = spec.usd[state.size]
            # Never past the warning mark: the task in hand needs the rest.
            if (
                state.spent_usd + usd > warn_at * state.limit_usd
                or self._spent_today() + usd > warn_at * self.workflow.limits.day_usd
            ):
                return
            task = state.route[position].task
            state.ahead.append(
                Attempt(
                    agent=spec.name,
                    position=position,
                    token="",
                    started_at=self.flow.now(),
                    limit_usd=usd,
                    limit_seconds=limits.longest(spec),
                    task=task,
                    spare_seconds=CODE_SECONDS,
                )
            )
            self.flow.log(state, CONTROL, f"{task} is built at the same time")

    def _take_ahead(self, state: RunState, early: Attempt, folder: StepFolder) -> None:
        """Put a finished early build into the step, if it still counts."""
        here = [one for one in state.attempts if one.position == state.position]
        work = self.records.work(state)
        kept = ahead.place(work, early.task or "")
        if not kept.is_dir() or any(one.outcome != "broken" for one in here):
            return
        if ahead.basis(work, self._pending(state)) != early.files:
            shutil.rmtree(kept)
            return
        folder.take_work(kept)
        self.flow.log(state, CONTROL, f"testing the early build of {early.task}")

    def _said_later(self, state: RunState, writes: bool) -> list[str]:
        """What the writer of the documents is told about words that came after them."""
        wrote = decisions.last_written(state.attempts) if writes else None
        if wrote is None:
            return []
        folder = self.records.folder(state.run_id)
        return decisions.told_later(decisions.said_since(folder, wrote))

    def _code_order(self, spec: AgentSpec, app: App) -> CodeOrder:
        today = date.fromisoformat(self.flow.now()[:10])
        return code_order(spec, app, load_settings(self.factory.home, today, app.name))

    def _prepare(
        self,
        state: RunState,
        spec: AgentSpec,
        allowed: limits.Allowance,
        code: CodeOrder | None,
        out: Path,
    ) -> tuple[StepFolder, str]:
        """Write a step folder for the step where the state is."""
        folder = StepFolder(out)
        inputs, drafts = self._inputs(state, spec), self._drafts(state)
        token = secrets.token_hex(8)
        writes = DOCUMENTS in spec.hands_over
        answers = inputs.get(ANSWERS_FILE) if writes else None
        short = writes and (
            _was_just_answered(state, spec) or _is_before_the_release(state)
        )
        folder.prepare(
            StepOrder(
                run_id=state.run_id,
                agent=spec.name,
                token=token,
                model=self.factory.model_for(spec.name),
                usd=allowed.usd,
                counts_usd=allowed.counts_usd,
                seconds=allowed.seconds,
                tools=spec.tools,
                form=spec.form or HAND_OVER_FORM,
                prompt=_prompt(
                    state,
                    spec,
                    sorted(inputs),
                    sorted(drafts),
                    code,
                    self._correction(state, spec.name),
                    [*_decided(answers), *self._said_later(state, writes)],
                ),
                code=code,
                again=_second_look(spec, sorted(inputs)) if spec.looks_again else "",
                readings=AFTER_AN_ANSWER if short else 0,
            ),
            inputs,
            drafts,
        )
        if code:
            self._pending(state).give(spec, state.step, folder)
            failed = self.records.folder(state.run_id) / DRAFTS / DRAFT_CHANGE
            if self._corrects_itself(state) and failed.is_file():
                shutil.copyfile(failed, folder.draft)
        return folder, token

    def _put_the_project_first(self, state: RunState, app: App | None) -> None:
        """Add two steps when code is next, and the app has no project yet.

        An agent writes the first project, and a person merges it. This is for apps
        that no starter kit fits.
        """
        use = self.factory.agents[state.step.name].code
        if not use or use.changes not in ("acceptance", "source"):
            return
        if not app or not app.code or "project" not in app.code.parts:
            return
        if any(
            (run.app == app.name or app.name in run.apps)
            and any(
                any((folder / MERGED).glob("*.patch"))
                for folder in self._folders(run, app)
            )
            for run in self.records.all()
        ):
            return
        state.route[state.position : state.position] = [
            RouteStep("agent", FIRST_AGENT),
            RouteStep("gate", FIRST_GATE),
        ]
        self.flow.log(state, CONTROL, f"{app.name} gets its first project first")

    def _bring_up_to_date(self, state: RunState) -> None:
        """Give a run that began before a change what new runs get.

        The rules that it lacks come until somebody works with the approved screens,
        the judge of the screens only before that approval. Later, nothing changes
        under a run. The list of what every product has is no such rule: the
        requirements settle it, so it comes when a person sends those back.
        """
        names = [one.name for one in state.route]
        waits = FIRST_APPROVAL in names[state.position :]
        if not waits and not _just_approved(state, names):
            return
        folder = self.records.folder(state.run_id)
        for path in self.workflow.shared:
            if path.name != IN_A_RUN and not (folder / path.name).is_file():
                shutil.copyfile(path, folder / path.name)
        if not waits:
            return
        steps = self.workflow.routes.get(state.type or "", ())
        judge = next((one for one in steps if one.name == DESIGN_JUDGE), None)
        if (
            judge is None
            or state.step.name != PROTOTYPER
            or any(one.name == DESIGN_JUDGE for one in state.route)
        ):
            return
        state.insert_step(
            replace(judge, when=None, app=state.step.app), state.position + 1
        )
        self.flow.log(state, CONTROL, "the Design Reviewer looks at the prototype too")
        # A limit that a person chose stays.
        limit = self.workflow.limits.runs[state.size]
        if not any(one.what.startswith("limit US$") for one in state.log):
            state.limit_usd = max(state.limit_usd, limit.usd)
        state.limit_hours = max(state.limit_hours, limit.hours)

    def _folders(self, run: RunState, app: App) -> list[Path]:
        """Where a run keeps what it did to an app."""
        root = self.records.folder(run.run_id)
        return [root / folder_of(app.name)] if run.apps else [root]

    def save(self, run_id: str, folder: StepFolder) -> str:
        """Judge a finished step, and move the run on. Returns what to tell people."""
        state = self.records.load(run_id)
        attempt = state.open_attempt
        if attempt is None or folder.order().token != attempt.token:
            raise RecordError("This result belongs to an older try, so it isn't used.")
        result = folder.result()
        self._close(attempt, result)
        kept = self.records.folder(run_id) / KEPT_WORK
        shutil.rmtree(kept, ignore_errors=True)
        if state.status == "stopped":
            attempt.outcome = "broken"
            happened = "The step ended after the run was stopped. Its work isn't used."
        elif result is None or not result.ok:
            happened = self._broken(state, attempt, result)
        elif _is_untested(folder):
            reason = UNTESTED
            if folder.busy():
                folder.keep_work(kept)
                reason = BUSY
            happened = self._broken(state, attempt, replace(result, problem=reason))
        else:
            if attempt.agent == BUILDER and attempt.task:
                kept_early = ahead.place(self.records.work(state), attempt.task)
                shutil.rmtree(kept_early, ignore_errors=True)
            happened = self._judge(state, attempt, folder, result)
        parts = [happened, *self._warnings(state), self.messages.now(state)]
        self.records.save(state)
        return "\n\n".join(parts) if happened else ""

    def pull_request(self, run_id: str) -> PullRequest | None:
        """The change that a person decides about now, if there is one."""
        state = self.records.load(run_id)
        maker, app = self._maker(state), self._app(state)
        patch = self._pending(state).pull(maker) if maker else ""
        if not maker or not patch or not app or not app.code or not app.repo:
            return None
        return PullRequest(
            repo=app.repo,
            base=app.code.branch,
            branch=f"factory/{run_id}-{state.change}",
            title=self._title(state, maker),
            body=self._body(state, maker),
            patch=patch,
        )

    def new_map(self, run_id: str, token: str) -> tuple[App, str] | None:
        """The app's new description, if this try wrote one and the app changed."""
        state, run = self.records.load(run_id), self.records.folder(run_id)
        for attempt in state.attempts:
            if attempt.token != token:
                continue
            name = state.route[attempt.position].app or state.app
            app = next((app for app in self.apps if app.name == name), None)
            for file in attempt.files:
                written = run / file
                if written.name != NEW_MAP or not app or not app.map:
                    continue
                if any((written.parent / MERGED).glob("*.patch")):
                    return app, written.read_text(encoding="utf-8")
        return None

    def tickets(self, run_id: str) -> list[Ticket]:
        """What agent 13 wants people to look at, once its run is over."""
        state, path = self.records.load(run_id), self.records.folder(run_id) / TICKETS
        if state.status != "done" or not path.is_file():
            return []
        return [self.messages.ticket(state, one) for one in read_yaml(path)["tickets"]]

    def _maker(self, state: RunState) -> AgentSpec | None:
        """Whose change waits: at a gate, or after the last step of the run."""
        if state.waiting and state.waiting.kind == "gate":
            return self.flow.maker(state.waiting.what)
        if state.status == "done" and state.route[-1].kind == "agent":
            return self.factory.agents[state.route[-1].name]
        return None

    def _title(self, state: RunState, maker: AgentSpec) -> str:
        folder = self.records.folder(state.run_id)
        if state.status != "done" and state.step.task:
            tasks = read_yaml(self.records.work(state) / TASKS_FILE)["tasks"]
            own = next(task for task in tasks if task["id"] == state.step.task)
            return _short(f"{own['id']}: {own['title']}")
        request = read_yaml(folder / "01-intake.yaml")["request"]
        what = KINDS[maker.code.changes] if maker.code else ""
        return _short(f"{what}{request}")

    def _body(self, state: RunState, maker: AgentSpec) -> str:
        """What the agent wrote about its change, and where to decide."""
        done = state.status == "done"
        task = None if done else state.step.task
        seen = _visible(self.records.folder(state.run_id), state.part, task)
        document = seen.get(maker.hands_over[0])
        text = quiet(document.read_text(encoding="utf-8")) if document else ""
        if done:
            what = "The run is finished, so merge this here if it's right."
        else:
            gate = state.step.name
            what = (
                f"Decide on the issue of the run: `/approve {gate}` merges it, and "
                f"`/send-back {gate}` with a comment sends it back."
            )
        return (
            f"{text}\n\n---\nThe software factory made this change in the run "
            f"`{state.run_id}`. {what}\n"
        )

    # Preparing a step

    def _inputs(self, state: RunState, spec: AgentSpec) -> dict[str, Path]:
        run_folder = self.records.folder(state.run_id)
        if FACTS in spec.needs:
            text = facts(state, self.factory)
            (run_folder / FACTS).write_text(text, encoding="utf-8")
        # Read fresh for every step, so that a new lesson counts at once.
        lessons = self.lessons.all()
        examples = show_examples(
            self.records.root,
            run_folder,
            lessons,
            spec.name,
            state.app,
            state.run_id,
        )
        learned = for_agent(
            lessons,
            spec.name,
            state.app,
            state.run_id,
            state.step.reviews,
            examples,
        )
        off = self.records.known_off()
        switched_on = [one for one in self.factory.known if one.id not in off]
        known = known_text(switched_on, spec.name)
        learned = "\n".join(part for part in (learned, known) if part)
        told = run_folder / read_as(spec.name)
        if learned:
            told.parent.mkdir(exist_ok=True)
            told.write_text(learned, encoding="utf-8")
        else:
            told.unlink(missing_ok=True)
        seen = _visible(run_folder, state.part, state.step.task)
        seen |= kit_files() | standard_files()
        if any(name.startswith(earlier.TODAY) for name in spec.also):
            seen |= self._app_today(state)
        missing = [need for need in spec.needs if not _any(seen, need)]
        if missing:
            raise RecordError(f"{spec.title} needs {missing}, but no step made it.")
        liked = f"lessons/{spec.name}-example-*"
        # Every agent may ask a person, so every agent reads what was answered.
        wanted = (*spec.needs, *spec.also, read_as(spec.name), liked, ANSWERS_FILE)
        return {name: path for name, path in seen.items() if matches(name, wanted)}

    def _app_today(self, state: RunState) -> dict[str, Path]:
        """Pictures of the real screens of each app that this step is about."""
        one = state.step.app or state.app
        apps = [one] if one else state.apps
        return {
            f"{earlier.TODAY}/{Path(folder_of(app)).name}/{name}": path
            for app in apps
            for name, path in earlier.screens(self.records, app).items()
        }

    def _app(self, state: RunState) -> App | None:
        return next((app for app in self.apps if app.name == state.app), None)

    def _pending(self, state: RunState) -> Pending:
        task = None if state.status == "done" else state.step.task
        return Pending(self.factory, self.records.work(state), task)

    def _corrects_itself(self, state: RunState) -> bool:
        """Whether this agent's last hand-over at this step failed a check."""
        judged = [attempt for attempt in state.attempts if attempt.outcome != "broken"]
        return (
            bool(judged)
            and judged[-1].outcome == "failed"
            and judged[-1].position == state.position
        )

    def _drafts(self, state: RunState) -> dict[str, Path]:
        """The documents that this agent wrote, if it has to correct them."""
        if not self._corrects_itself(state):
            return {}
        drafts = _files(self.records.folder(state.run_id) / DRAFTS)
        return {name: path for name, path in drafts.items() if name != DRAFT_CHANGE}

    def _keep_drafts(self, state: RunState, folder: StepFolder) -> None:
        drafts = self.records.folder(state.run_id) / DRAFTS
        shutil.rmtree(drafts, ignore_errors=True)
        if folder.patch.is_file():
            drafts.mkdir(parents=True)
            shutil.copyfile(folder.patch, drafts / DRAFT_CHANGE)
        spec = self.factory.agents[state.step.name]
        for name in folder.changes().inside(() if spec.form else spec.hands_over):
            (drafts / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder.work / name, drafts / name)

    def _spent_today(self) -> float:
        zone = self.workflow.timezone
        today = self.flow.clock().astimezone(zone).date()
        return limits.spent_on(today, self.records.all(), zone)

    def _close_if_crashed(self, state: RunState) -> None:
        attempt = state.open_attempt
        if attempt is None or state.status != "working":
            return
        if is_overdue(attempt, self.flow.clock()):
            self._close(attempt, None)
            self._broken(state, attempt, None)

    # Judging a result

    def _close(self, attempt: Attempt, result: AgentResult | None) -> None:
        attempt.ended_at = self.flow.now()
        attempt.usd = result.usd if result else attempt.limit_usd
        attempt.turns = result.turns if result else 0
        attempt.session = result.session if result else None
        attempt.denied = list(result.denied) if result else []

    def _broken(
        self, state: RunState, attempt: Attempt, result: AgentResult | None
    ) -> str:
        reason = "It never reported back."
        if result and result.problem:
            reason = result.problem
        told = any(old.problems == [reason] for old in state.attempts[-2:-1])
        attempt.outcome, attempt.problems = "broken", [reason]
        text = f"{self._name(attempt)} didn't finish."
        if result and result.plan_used_up:
            self.flow.wait(state, "plan", attempt.agent, reason, state.position)
            # It tries again every few hours, and one message about that is enough.
            return "" if told else text
        retry = result is None or result.worth_a_retry
        if retry and len(state.tries_here("broken")) < BROKEN_TRIES:
            self.flow.settle(state, self.records.folder(state.run_id))
            return f"{text} {reason} It gets one more try."
        self.flow.wait(state, "decision", attempt.agent, reason, state.position)
        return text

    def _judge(
        self,
        state: RunState,
        attempt: Attempt,
        folder: StepFolder,
        result: AgentResult,
    ) -> str:
        spec, step = self.factory.agents[attempt.agent], state.step
        # A form is saved by the control program, so its agent may write nothing.
        allowed = () if spec.form else spec.hands_over
        order = folder.order().code
        changed = by_file(folder.patch) if folder.patch.is_file() else {}
        strays = folder.changes().outside(allowed)
        strays += forbidden(changed, order) if order else list(changed)
        if strays:
            return self._break_off(
                state,
                attempt,
                f"changed files it may not change: {', '.join(strays[:5])}. The "
                "changes are thrown away.",
            )
        leaked = secrets_in({**_texts(folder), **added(changed)})
        if leaked:
            return self._break_off(
                state,
                attempt,
                f"wrote {', '.join(leaked[:5])}. The changes are thrown away. If the "
                "key is real, cancel it now where it was made, because GitHub keeps "
                "the files of this step for a few days.",
            )
        answer = result.answer or {}
        findings = self._findings(state, spec, step, folder, answer)
        findings += self._lesson_findings(state, spec, folder, answer, changed)
        fixes = [finding.text for finding in findings if finding.kind == "fix"]
        asks = [finding.text for finding in findings if finding.kind == "ask"]
        if moved := self._put_off(state, attempt, folder, fixes):
            fixes = []
            findings += [Finding("note", text) for text in moved]
        if fixes:
            self._keep_drafts(state, folder)
            return self._failed(state, attempt, fixes)
        shutil.rmtree(self.records.folder(state.run_id) / DRAFTS, ignore_errors=True)
        if asks:
            attempt.outcome, attempt.problems = "asked", asks
            if not spec.form:
                self._collect(state, attempt, folder, answer)
            self.flow.wait(
                state, "answer", spec.name, numbered(asks), back_to=state.position
            )
            read = f"{self._name(attempt)} has read the request."
            return "\n\n".join([read, *self.messages.files(state, attempt.files)])
        attempt.notes = [found.text for found in findings if found.kind == "note"]
        task = f"{step.task}: " if step.task else ""
        attempt.left = [
            f"{task}{found.text}" for found in findings if found.kind == "left"
        ]
        if DOCUMENTS in spec.hands_over:
            to_come = [step.name for step in state.route[state.position + 1 :]]
            run_folder = self.records.folder(state.run_id)
            attempt.left += additions.nobody_builds(folder.work, to_come, run_folder)
        return self._passed(state, attempt, folder, answer)

    def _put_off(
        self, state: RunState, attempt: Attempt, folder: StepFolder, fixes: list[str]
    ) -> list[str]:
        """Move a hidden test on to the next task, when it may need what that builds.

        The Builder gets a try at putting it right first. It can't see the test, so
        without this a test that needs a later task stops the run for good.
        """
        if not fixes or not all(text.startswith(HIDDEN_FAILS) for text in fixes):
            return []
        keys = [f"{attempt.agent}: {limits.failure_signature(text)}" for text in fixes]
        most = self.workflow.limits.same_failure
        if any(state.failures.get(key, 0) + 1 < most for key in keys):
            return []
        later = self._pending(state).put_off(folder.runs()[-1])
        if later is None:
            return []
        for key in keys:
            # The next task gets its own try at it.
            state.failures.pop(key, None)
        moved = [
            f"{text.removesuffix(' fails.')} still fails. It may need a later task, "
            f"so it runs again with task {later}. It has to pass before the run ends."
            for text in fixes
        ]
        state.open_points += moved
        return moved

    def _lesson_findings(
        self,
        state: RunState,
        spec: AgentSpec,
        folder: StepFolder,
        answer: Mapping[str, Any],
        changed: Mapping[str, str],
    ) -> list[Finding]:
        """Hold the work to the lessons that have a check of their own."""
        checked = [
            lesson
            for lesson in self.lessons.all()
            if (lesson.never or lesson.always)
            and lesson.applies(spec.name, state.app, state.run_id)
        ]
        if not checked:
            return []
        texts = {**_texts(folder), **added(changed)}
        if spec.form:
            texts["the form"] = json.dumps(dict(answer))
        finished = answer.get("status", "done") == "done"
        broken = broken_checks(checked, texts, finished)
        # The check stopped it, and the lesson's words didn't. That is a repeat.
        for text in broken:
            self._count_broken(state, spec.name, text)
        return [Finding("fix", text) for text in broken]

    def _count_broken(self, state: RunState, agent: str, text: str) -> bool:
        """Count a repeat of every lesson of this agent that the text names."""
        theirs = {
            lesson.id
            for lesson in self.lessons.all()
            if lesson.kind == "avoid" and lesson.applies(agent, state.app, state.run_id)
        }
        found = [lesson_id for lesson_id in named(text) if lesson_id in theirs]
        for lesson_id in found:
            if lesson_id not in state.broke:
                self.lessons.repeated(lesson_id)
                state.broke.append(lesson_id)
        return bool(found)

    def _break_off(self, state: RunState, attempt: Attempt, what: str) -> str:
        """Stop the run, because an agent did what it must never do."""
        attempt.outcome, attempt.problems = "failed", [what]
        self.flow.stop(state, CONTROL, f"{self._name(attempt)} {what}")
        return f"{self._name(attempt)} broke a rule."

    def _findings(
        self,
        state: RunState,
        spec: AgentSpec,
        step: RouteStep,
        folder: StepFolder,
        answer: Mapping[str, Any],
    ) -> list[Finding]:
        form = self.factory.form(spec.form or HAND_OVER_FORM)
        found = [Finding("fix", text) for text in form_problems(form, answer)]
        if not found and not spec.form:
            found = _hand_over_findings(spec, step, folder, answer)
        if not any(finding.kind == "fix" for finding in found):
            found += [Finding("left", text) for text in answer.get("noticed", [])]
            found += [Finding("note", text) for text in reviewing.as_notes(answer)]
        # A page that doesn't fit a phone goes back like a failed test.
        looked = folder.screens()
        if looked and answer.get("status") == "done":
            found += [Finding("fix", text) for text in looked.problems]
            found += [Finding("note", text) for text in looked.notes]
        checks = load_checks(self.factory, spec.name)
        if checks is None or any(finding.kind == "fix" for finding in found):
            return found
        run_folder = self.records.folder(state.run_id)
        given = CheckInput(
            answer=answer,
            files=folder.work,
            apps=self.apps,
            person_answered=(run_folder / ANSWERS_FILE).is_file(),
            asked=tuple(
                text
                for old in state.attempts
                if (old.agent, old.position, old.outcome)
                == (spec.name, state.position, "asked")
                for text in old.problems
            ),
            reviews=step.reviews,
            task=step.task,
            code=self._facts(state, folder),
            run_apps=tuple(state.apps),
            walked=looked.walked if looked else (),
            failed_before=bool(state.tries_here("failed")),
            passed_before=any(
                (old.agent, old.outcome) == (spec.name, "passed")
                for old in state.attempts
            ),
            earlier=run_folder,
        )
        if not given.code or not spec.code or spec.code.changes not in READS:
            return found + checks.check(given)
        with tempfile.TemporaryDirectory() as place:
            app = Path(place) / "app"
            unpack_laid(folder, app)
            Code(app, Path(place) / "history").apply(folder.patch)
            code = replace(given.code, app=app)
            return found + checks.check(replace(given, code=code))

    def _facts(self, state: RunState, folder: StepFolder) -> CodeFacts | None:
        if not folder.patch.is_file():
            return None
        runs = folder.runs()
        hidden = self._pending(state).hidden(runs[-1]) if runs else frozenset()
        app = self._app(state)
        return CodeFacts(
            changed=by_file(folder.patch),
            runs=runs,
            before=folder.run_before(),
            hidden=hidden,
            parts=app.code.parts if app and app.code else {},
            new_tests=self._pending(state).new_tests,
            test_additions=self._pending(state).test_additions,
            servers=folder.servers(),
            scans=folder.scans(),
        )

    def _failed(self, state: RunState, attempt: Attempt, fixes: list[str]) -> str:
        attempt.outcome, attempt.problems = "failed", fixes
        state.to_fix = fixes
        self._note_habits(state, attempt.agent, fixes)
        text = f"{self._name(attempt)} handed over work that fails a check"
        repeated = self._seen_before(state, attempt.agent, fixes)
        if repeated or len(state.tries_here("failed")) >= self.workflow.limits.tries:
            why = "The same failure came back" if repeated else "It used all its tries"
            note = f"{why}:\n{bullets(fixes)}"
            self.flow.wait(state, "decision", attempt.agent, note, state.position)
            return f"{text}."
        self.flow.settle(state, self.records.folder(state.run_id))
        return f"{text}:\n{bullets(fixes)}"

    def _note_habits(self, state: RunState, agent: str, fixes: list[str]) -> None:
        """A check that failed in another run too is a habit, so propose a lesson."""
        earlier = {
            limits.failure_signature(problem)
            for other in self.records.all()
            if other.run_id != state.run_id
            for attempt in other.attempts
            if attempt.agent == agent and attempt.outcome == "failed"
            for problem in attempt.problems
        }
        for fix in fixes:
            key = limits.failure_signature(fix)
            if key in earlier and not secrets_in({"fix": fix}):
                lesson = self.lessons.add(
                    agent=agent,
                    app=state.app,
                    kind="avoid",
                    said=fix,
                    by="the program's check",
                    at=self.flow.now(),
                    run_id=state.run_id,
                    client=state.client_work,
                    key=key,
                )
                self._keep_case(state, lesson)

    def _keep_case(self, state: RunState, lesson: Lesson) -> None:
        """Keep what the agent had, so that the lesson can be tested later."""
        if lesson.status != "rejected" and not lesson.case:
            spec = self.factory.agents[lesson.agent]
            if case := save_case(self.records.root, state, spec, lesson):
                self.lessons.keep_case(lesson.id, case)

    def _seen_before(self, state: RunState, agent: str, problems: list[str]) -> bool:
        keys = {f"{agent}: {limits.failure_signature(text)}" for text in problems}
        for key in keys:
            state.failures[key] = state.failures.get(key, 0) + 1
        most = self.workflow.limits.same_failure
        return any(state.failures[key] >= most for key in keys)

    def _passed(
        self,
        state: RunState,
        attempt: Attempt,
        folder: StepFolder,
        answer: Mapping[str, Any],
    ) -> str:
        attempt.outcome = "passed"
        if attempt.agent == BUILDER:
            _forget_first_steps(state)
        # The intake's form a second time: the look at the size after the requirements.
        again = self.factory.agents[attempt.agent].form == INTAKE_FORM
        again = again and state.position > 0
        first_form = self._intake_form(state) if again else {}
        self._collect(state, attempt, folder, answer)
        state.to_fix = []
        self._reword_lessons(state, attempt.agent, answer)
        noted = self._learn_from(state, attempt.agent, answer)
        spec, step = self.factory.agents[attempt.agent], state.step
        run_folder = self.records.folder(state.run_id)
        done = f"**{self._name(attempt)} is done.**"
        if again:
            said = self._size_again(state, first_form, answer)
            self.flow.go_to(state, state.position + 1, run_folder)
            return f"{done} {said}"
        if spec.form == INTAKE_FORM:
            problem = self._choose_route(state, answer)
            summary = self.messages.intake(answer, state.route, state.apps)
            self.flow.go_to(state, state.position + 1, run_folder)
            if problem:
                self.flow.stop(
                    state,
                    CONTROL,
                    f"{problem} Send the request again, or `/resume` to change only "
                    f"{state.app or 'the app that the intake found'}.",
                )
            return f"{done}\n\n{summary}"
        written = self.messages.files(state, attempt.files)
        notes = [self.messages.noted(attempt.notes)] if attempt.notes else []
        report = [self.messages.report(answer)] if spec.form == REPORT_FORM else []
        left = [self.messages.left(attempt.left)] if attempt.left else []
        said = f"{done} {answer['summary']}"
        parts = [said, *report, *notes, *left, *written, noted]
        summary = "\n\n".join(filter(None, parts))
        if step.reviews and answer.get("verdict") == "fix":
            return f"{summary}\n\n{self._send_to_maker(state, answer)}"
        self.flow.go_to(state, state.position + 1, run_folder)
        return summary

    def _correction(self, state: RunState, agent: str) -> str:
        """What this agent is being taught now, in the person's own words."""
        lessons = [self.lessons.get(lesson_id) for lesson_id in state.learning]
        return "\n".join(one.said for one in lessons if one.agent == agent)

    def _reword_lessons(
        self, state: RunState, agent: str, answer: Mapping[str, Any]
    ) -> None:
        """Use the agent's clearer wording for what a person said to it."""
        for lesson_id in state.learning:
            lesson = self.lessons.get(lesson_id)
            if lesson.agent != agent:
                return
            rule = str(answer.get("lesson") or "")
            if rule and not secrets_in({"lesson": rule}):
                self.lessons.reword(lesson_id, rule)
            # The agent knows best whether this is a mistake that it was told about.
            if same_as := str(answer.get("same_as") or ""):
                self.lessons.looks_like(lesson_id, same_as)
        state.learning = []

    def _learn_from(
        self, state: RunState, agent: str, answer: Mapping[str, Any]
    ) -> str:
        """Note what agent 12 proposes, and what a serious fault says about tests.

        Each one waits for a person, like any other lesson.
        """
        spec = self.factory.agents[agent]
        found: list[tuple[str, str, str, bool]] = []  # agent, rule, key, client
        written = self.records.folder(state.run_id) / LESSONS_DOC
        if LESSONS_DOC in spec.hands_over and written.is_file():
            text = part(written.read_text(encoding="utf-8"), "Proposed changes")
            for theirs, rule in proposed_rules(proposals(text or "")):
                if theirs in self.factory.agents:
                    key = limits.failure_signature(rule)
                    found.append((theirs, rule, key, state.client_work))
        if TICKETS in spec.hands_over:
            app = self._app(state)
            client = state.client_work or bool(app and app.client)
            for title, rule in fault_rules(answer.get("tickets", [])):
                key = limits.failure_signature(title)
                found.append((TESTS_AGENT, rule, key, client))
        waiting = []
        for theirs, rule, key, client in found:
            if secrets_in({"rule": rule}):
                continue
            lesson = self.lessons.add(
                agent=theirs,
                app=None if theirs == INTAKE else state.app,
                kind="avoid",
                said=rule,
                by=spec.name,
                at=self.flow.now(),
                run_id=state.run_id,
                everywhere=theirs == INTAKE,
                client=client,
                key=key,
            )
            if lesson.status == "waiting":
                waiting.append(lesson.id)
        if not waiting:
            return ""
        listed = ", ".join(dict.fromkeys(waiting))
        return (
            f"Lessons to decide about: {listed}. Read them on the Lessons screen, and "
            f"approve the ones you agree with (`/lesson approve {waiting[0]}`)."
        )

    def _choose_route(self, state: RunState, form: Mapping[str, Any]) -> str:
        """Set the run's steps from the intake. Returns why it can't, if it can't."""
        run_folder = self.records.folder(state.run_id)
        request = (run_folder / REQUEST_FILE).read_text(encoding="utf-8")
        names = several.asked(request) if form["type"] in SEVERAL_TYPES else ()
        problem = several.problem_with(names, self.apps) if names else ""
        if problem:
            names = ()
        kind, size = form["type"], form["size"]
        if names:
            # Several apps need a design, a contract between them, and more money.
            kind = "migration" if kind == "migration" else "change"
            size = "M" if size == "S" else size
            state.apps = list(names)
        run_limit = self.workflow.limits.runs[size]
        state.type, state.size = kind, size
        state.app = names[0] if names else form["app"]
        state.limit_usd, state.limit_hours = run_limit.usd, run_limit.hours
        apps = [a for name in names for a in self.apps if a.name == name]
        app = self._app(state)
        chosen = apps or ([app] if app else [])
        holds = conditions(form, any(a.security_review for a in chosen))
        if names:
            holds |= {"design", "risk"}
        steps = for_form(self.workflow.routes[kind], holds)
        state.route = several.route(steps, names) if names else steps
        state.client_work = form["client_data"] or any(a.client for a in chosen)
        if not names:
            self._give_guides(run_folder, app.guides if app else {}, app)
            if not app:
                self._give_plan(run_folder, request)
                self._give_starter(run_folder, request)
            if mine := milestones.module_of(state, run_folder):
                # A milestone goes on with the product's documents.
                product.give(self.records, mine[0], mine[1], run_folder)
            return problem
        self._give_guides(run_folder, several.joined_guides(apps), None)
        plans = [
            f"# App: {a.name}\n\n{self.records.memory(a.name).read_text('utf-8')}"
            for a in apps
            if self.records.memory(a.name).is_file()
        ]
        if plans:
            (run_folder / PRODUCT_PLAN).write_text("\n".join(plans), encoding="utf-8")
        for one in apps:
            own = run_folder / folder_of(one.name)
            own.mkdir(parents=True, exist_ok=True)
            self._give_guides(own, one.guides, one)
        return ""

    def _intake_form(self, state: RunState) -> dict[str, Any]:
        """The intake form as the run has it now."""
        path = self.records.work(state) / f"{INTAKE_FORM}.yaml"
        return dict(read_yaml(path)) if path.is_file() else {}

    def _size_again(
        self, state: RunState, first: Mapping[str, Any], form: Mapping[str, Any]
    ) -> str:
        """The requirements are written, so the size is known now.

        Only the size changes, and what the work touches can grow: requirements
        often bring a sign-in or money that the request never named. The kind of
        work and its steps stay as the first look chose them, and so does everything
        else on the form. A product with many requirements gets the steps that cut
        it into milestones.
        """
        size = "M" if state.apps and form["size"] == "S" else form["size"]
        before, state.size = state.size, size
        limit = self.workflow.limits.runs[size]
        # A run never loses money or time that it was given: it may have used them.
        state.limit_usd = max(state.limit_usd, limit.usd)
        state.limit_hours = max(state.limit_hours, limit.hours)
        kept = {**form, **first, **{name: form[name] for name in SIZED_AGAIN}}
        touched = [*first.get("touches", []), *form["touches"]]
        kept["touches"] = list(dict.fromkeys(touched))
        _write_yaml(self.records.work(state) / f"{INTAKE_FORM}.yaml", kept)
        prd = self.records.work(state) / PRD
        count = len(requirements(prd.read_text("utf-8"))) if prd.is_file() else 0
        said = (
            f"The size stays {size}."
            if size == before
            else f"The size is {size} now, not {before}: {form['reason']}"
        )
        self.flow.log(state, CONTROL, f"size after the requirements: {size}")
        one = (self.records.work(state) / product.MILESTONE).is_file()
        if count <= self.workflow.milestones_above or state.apps or one:
            return said
        here = state.position + 1
        route = self.workflow.routes.get(state.type or "", ())
        steps = [step for step in route if step.when == MANY]
        planned = {step.name for step in state.route[here : here + len(steps)]}
        if not steps or planned == {step.name for step in steps}:
            return said
        state.route[here:here] = steps
        # How many milestones a product of this size gets, for the planner's check.
        allowed: dict[str, Any] = {"requirements": count}
        if bounds := self.workflow.milestones_for(count):
            allowed |= {"least": bounds[0], "most": bounds[1]}
        _write_yaml(self.records.work(state) / milestones.CUT_SIZE, allowed)
        names = " and ".join(self.messages.agent(step.name) for step in steps)
        return (
            f"{said} There are {count} requirements, which is too much to build in "
            f"one go, so {names} proposes milestones before the prototype is made."
        )

    def _give_guides(
        self, folder: Path, guides: Mapping[str, str], app: App | None
    ) -> None:
        """What every agent should know about the app, as files of the run."""
        for name, text in guides.items():
            (folder / name).write_text(text, encoding="utf-8")
        if app and self.records.memory(app.name).is_file():
            plan = self.records.memory(app.name).read_text(encoding="utf-8")
            (folder / PRODUCT_PLAN).write_text(plan, encoding="utf-8")
        if app and (done := earlier.work(self.records, app.name)):
            (folder / EARLIER_WORK).write_text(done, encoding="utf-8")

    def _give_plan(self, folder: Path, request: str) -> None:
        """A new app may already have an approved plan, under the name asked for."""
        wanted = creating.in_request(request)
        if wanted and self.records.memory(wanted.name).is_file():
            plan = self.records.memory(wanted.name).read_text(encoding="utf-8")
            (folder / PRODUCT_PLAN).write_text(plan, encoding="utf-8")

    def _give_starter(self, folder: Path, request: str) -> None:
        """A new app doesn't exist while it is designed. What it will start as
        is said here, so that the design is made for it."""
        wanted = creating.in_request(request)
        kit = KITS.get(wanted.kind) if wanted else None
        if not wanted or not kit or wanted.kind not in STARTERS_WITH_A_MAP:
            return
        found = self.factory.home / kit.folder / "MAP.md"
        # A factory without this starter can't create the app either.
        if found.is_file():
            text = found.read_text("utf-8").replace("Product", wanted.name)
            (folder / STARTER_MAP).write_text(text, encoding="utf-8")

    def _send_to_maker(self, state: RunState, answer: Mapping[str, Any]) -> str:
        step = state.step
        maker = step.reviews or ""
        issues = [f"{i['where']}: {i['what']}" for i in answer["issues"]]
        run_folder = self.records.folder(state.run_id)
        pair = f"{maker} and {step.name}{f' {step.task}' if step.task else ''}"
        state.rounds[pair] = state.rounds.get(pair, 0) + 1
        # What breaks a lesson counts there. The rest is worth remembering, if a
        # person agrees.
        new = [issue for issue in issues if not self._count_broken(state, maker, issue)]
        said = "; ".join(new)
        lesson = None
        if said and not secrets_in({"issues": said}):
            lesson = self.lessons.add(
                agent=maker,
                app=state.app,
                kind="avoid",
                said=said,
                by=step.name,
                at=self.flow.now(),
                run_id=state.run_id,
                client=state.client_work,
                key=limits.failure_signature(said),
            )
            self._keep_case(state, lesson)
        spent = state.rounds[pair] >= step.rounds
        back = self.flow.last_step_of(state, maker, step.task)
        if spent and step.after_rounds == "next_gate":
            state.open_points += [reviewing.open_point(i) for i in answer["issues"]]
            self.flow.go_to(state, state.position + 1, run_folder)
            return f"The {step.rounds} rounds are used. The open points go to the gate."
        repeated = step.after_rounds == "ask" and self._seen_before(
            state, step.name, issues
        )
        state.to_fix = issues
        if spent or repeated:
            why = "The same failure came back" if repeated else "All rounds are used"
            note = f"{why}:\n{bullets(issues)}"
            self.flow.wait(state, "decision", maker, note, back)
            return "The work doesn't pass yet."
        if back is None:
            raise RecordError(f"No earlier step by {maker} to send the work back to.")
        state.learning = [lesson.id] if lesson else []
        self.flow.go_to(state, back, run_folder)
        return f"It goes back to {self.messages.agent(maker)}:\n{bullets(issues)}"

    def _collect(
        self,
        state: RunState,
        attempt: Attempt,
        folder: StepFolder,
        answer: Mapping[str, Any],
    ) -> None:
        """Move an accepted hand-over into the run's folder."""
        spec, task = self.factory.agents[state.step.name], state.step.task
        run_folder = self.records.work(state)
        target = run_folder / "tasks" / task if task else run_folder
        target.mkdir(parents=True, exist_ok=True)
        if spec.form:
            _write_yaml(folder.work / spec.hands_over[0], dict(answer))
        changes = folder.changes()
        written = changes.inside(spec.hands_over)
        for name in changes.removed:
            (target / name).unlink(missing_ok=True)
        for name in written:
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder.work / name, target / name)
        looked = folder.screens()
        if looked:
            written = [*written, *looked.write_pictures(target)]
        home = f"{state.part}/" if state.part else ""
        prefix = home + (f"tasks/{task}/" if task else "")
        marks = {name: fingerprint(target / name) for name in written}
        attempt.files = {f"{prefix}{name}": mark for name, mark in marks.items()}
        attempt.removed = [f"{prefix}{name}" for name in changes.removed]
        if folder.patch.is_file():
            pending = self._pending(state)
            changed = by_file(folder.patch)
            if spec.code and spec.code.changes == "project":
                for name, text in folder.locks().items():
                    changed.setdefault(name, new_file(name, text))
            kept = pending.keep(spec, changed)
            if folder.runs() and spec.code and spec.code.changes == "source":
                results = pending.keep_results(folder.runs()[-1], folder.run_before())
                kept[results.relative_to(run_folder).as_posix()] = results
            if scans := folder.scans():
                for path in pending.keep_scan(scans):
                    kept[path.relative_to(run_folder).as_posix()] = path
            attempt.files |= {
                home + name: fingerprint(path) for name, path in kept.items()
            }

    def _warnings(self, state: RunState) -> list[str]:
        found = limits.new_warnings(state, self._spent_today(), self.workflow.limits)
        state.warned += list(found)
        return [f"⚠️ {text}" for text in found.values()]

    def _name(self, attempt: Attempt) -> str:
        name = self.messages.agent(attempt.agent)
        return name[:1].upper() + name[1:]


def _is_untested(folder: StepFolder) -> bool:
    """Whether the tests that decide are missing, so that nobody can judge the work."""
    order = folder.order().code
    if order is None or order.command is None or not folder.patch.is_file():
        return False
    if order.scan and folder.scans() is None:
        return True
    return not folder.runs() and folder.servers() is None


def _only_the_tests_are_missing(state: RunState, agent: str) -> bool:
    """Whether the last try did this step, and a busy server stopped the tests."""
    if not state.attempts:
        return False
    last, step = state.attempts[-1], state.step
    here = (agent, state.position, step.task)
    return last.problems == [BUSY] and (last.agent, last.position, last.task) == here


def _texts(folder: StepFolder) -> dict[str, str]:
    """What the agent wrote in its documents. Pictures have no text."""
    return {
        name: (folder.work / name).read_text(encoding="utf-8", errors="ignore")
        for name in folder.changes().written
    }


def is_overdue(attempt: Attempt, now: datetime) -> bool:
    """Whether a step is so late that it must have crashed."""
    started = datetime.fromisoformat(attempt.started_at)
    allowed = attempt.limit_seconds + attempt.spare_seconds
    return now > started + timedelta(seconds=allowed) + GRACE


def _forget_first_steps(state: RunState) -> None:
    """A task was built, so what a person had to do before the first one is done."""
    for attempt in state.attempts:
        attempt.notes = [n for n in attempt.notes if not n.startswith(BEFORE_FIRST)]


def _cant_happen(question: Mapping[str, Any]) -> bool:
    """Whether an answer on offer asks for something that no answer can bring about.

    The Builder may change one of the app's own tests once a person says so. It may
    not change the tests that were written for the task, or the hidden ones.
    """
    offered = [question.get("suggested", ""), *question.get("choices", [])]
    if any(CANT_HAPPEN.search(text) for text in offered):
        return True
    asked = str(question.get("question", ""))
    named = [found.group() for found in TEST_FILE.finditer(asked)]
    if any(not LOCKED_TEST.search(name) for name in named):
        return False
    if named and ASKS_TO_CHANGE.search(asked):
        return True
    return any(CHANGE_A_TEST.search(text) for text in offered)


def _hand_over_findings(
    spec: AgentSpec, step: RouteStep, folder: StepFolder, answer: Mapping[str, Any]
) -> list[Finding]:
    match answer["status"]:
        case "needs_answer":
            questions = answer.get("questions") or []
            if spec.name == BUILDER and any(map(_cant_happen, questions)):
                return [Finding("fix", OFFER_WHAT_CAN_HAPPEN)]
            if spec.name == BUILDER and any(
                HIDDEN_TEST.search(str(q.get("question", ""))) for q in questions
            ):
                return [Finding("fix", NO_QUESTION_ABOUT_HIDDEN)]
            return [Finding("ask", asking.line(q)) for q in questions] or [
                Finding("fix", "It asks for an answer, but gives no question.")
            ]
        case "blocked":
            return [Finding("ask", answer["summary"])]
    findings = []
    if not any(matches(name, spec.hands_over) for name in _files(folder.work)):
        findings.append(
            Finding("fix", f"None of its files is there: {', '.join(spec.hands_over)}")
        )
    if step.reviews and "verdict" not in answer:
        findings.append(Finding("fix", "A review must end with a verdict."))
    if answer.get("verdict") == "fix" and not answer.get("issues"):
        findings.append(Finding("fix", 'A "fix" verdict must list the issues.'))
    findings += [Finding("fix", text) for text in reviewing.problems(answer)]
    return findings


def _spare(spec: AgentSpec, code: CodeOrder | None) -> int:
    """The time that a step needs beside its agent's own, in seconds."""
    if spec.looks_again:
        return 2 * LOOK_MINUTES * 60
    return CODE_SECONDS if code else 0


def _decided(answers: Path | None) -> list[str]:
    """What the writer of the documents is told about a person's decisions."""
    if answers is None or not answers.is_file():
        return []
    return decisions.told(answers.read_text(encoding="utf-8"))


def _is_before_the_release(state: RunState) -> bool:
    """Whether this step is the one that the program adds before the last gate."""
    after = state.route[state.position + 1 : state.position + 2]
    return bool(after) and after[0].name == LAST_GATE


def _was_just_answered(state: RunState, spec: AgentSpec) -> bool:
    """Whether the last thing at this step was a person's answer to what it asked."""
    if not state.attempts:
        return False
    last = state.attempts[-1]
    here = (spec.name, state.position, "asked")
    return (last.agent, last.position, last.outcome) == here


def _second_look(spec: AgentSpec, inputs: Sequence[str]) -> str:
    given = f"Your input files are still there: {', '.join(inputs)}."
    wanted = SECOND_READING if DOCUMENTS in spec.hands_over else SECOND_LOOK
    return wanted.format(inputs=given)


def _prompt(
    state: RunState,
    spec: AgentSpec,
    inputs: Sequence[str],
    drafts: Sequence[str],
    code: CodeOrder | None,
    correction: str = "",
    decided: Sequence[str] = (),
) -> str:
    lines = [f"Do your step for run {state.run_id}."]
    if state.step.reviews:
        lines.append(f"Review the work of the {state.step.reviews}.")
    lines += [
        f"Your input files are in the current folder: {', '.join(inputs)}. "
        "Read them first.",
    ]
    lines += several.instructions(spec.name, state.apps, state.step.app)
    told = read_as(spec.name)
    if told in inputs:
        lines.append(f"{told} holds lessons and known mistakes. Follow every point.")
    if ANSWERS_FILE in inputs:
        lines.append(
            f"{ANSWERS_FILE} holds what a person answered to questions. What it "
            "answers is settled: act on it, and don't ask about it again."
        )
    lines += decided
    if state.step.task:
        lines.append(f"Work on task {state.step.task} only.")
    if code:
        lines += _about_code(code)
    if state.to_fix:
        lines.append("Your last hand-over came back. Correct these points only:")
        lines += [f"- {point}" for point in state.to_fix]
    if correction and not spec.form:
        # Its own words, because a failed check replaces the points above.
        lines.append(
            "A lesson is being noted from this correction:\n"
            f"<correction>\n{correction}\n</correction>\n"
            "In `lesson` on the hand-over form, give the rule that would have "
            "prevented exactly this, in one or two sentences that also fit other "
            "projects, without names or data of this one. It is only about the "
            "correction, not about other faults in your work. If a lesson that you "
            "were told says this already, give its number in `same_as`."
        )
    if drafts:
        lines.append(
            f"What you wrote last time is still there: {', '.join(drafts)}. "
            "Change only what needs it."
        )
    if spec.form:
        lines.append("Answer with the filled-in form. Don't write any file.")
    else:
        lines.append(
            "Write your files in the current folder, then fill in the hand-over form."
        )
    return "\n".join(lines)


def _about_code(code: CodeOrder) -> list[str]:
    """What an agent has to know about the app's code, from the app's settings."""
    may = ", ".join(code.may_change)
    if code.apps:
        folders = ", ".join(f"app/{folder}/" for folder, _, _ in code.apps)
        return [
            f"The apps' code is in these folders, one for each: {folders}, if it could "
            "be read. Don't change it."
        ]
    lines = [
        "The app's code is in the folder app/"
        + (", if it could be read. " if code.optional else ". ")
        + (f"There, you may change only: {may}" if may else "Don't change it.")
    ]
    if code.planned:
        lines.append(f"The Builder may change only: {', '.join(code.planned)}")
    if code.command:
        lines.append(
            "These commands work in the folder app/. A plain `npm test` there is not "
            "one of them, so don't report that it fails:\n"
            f"- acceptance tests: {code.acceptance}\n"
            f"- all tests: {code.test}"
        )
    return lines


def _just_approved(state: RunState, names: Sequence[str]) -> bool:
    """Whether the screens are approved, and nobody has worked with them yet."""
    gates = [at for at, name in enumerate(names) if name == FIRST_APPROVAL]
    return bool(gates) and all(one.position <= gates[-1] for one in state.attempts)


def _visible(run_folder: Path, part: str, task: str | None) -> dict[str, Path]:
    """A run's files by name. A task's own files come before the shared ones.

    With several apps, one app's step sees the shared files and that app's own, not
    what was joined from all apps and nothing of the other apps.
    """
    seen = {
        name: path
        for name, path in _files(run_folder).items()
        if not name.startswith(f"{APPS_FOLDER}/")
    }
    if part:
        seen = {name: path for name, path in seen.items() if name not in OWN_GUIDES}
        seen |= _files(run_folder / part)
    if task:
        seen |= _files(run_folder / part / "tasks" / task)
    return {name: path for name, path in seen.items() if "screens/" not in name}


def _files(folder: Path) -> dict[str, Path]:
    return {
        path.relative_to(folder).as_posix(): path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


def _any(names: Mapping[str, Path], pattern: str) -> bool:
    return any(matches(name, (pattern,)) for name in names)


def _write_yaml(path: Path, data: Mapping[str, Any]) -> None:
    path.write_text(_yaml(data), encoding="utf-8")


def _yaml(data: Mapping[str, Any]) -> str:
    return yaml.safe_dump(dict(data), sort_keys=False, allow_unicode=True)


def _short(title: str, limit: int = 120) -> str:
    """A title of one line. A long one is cut after a whole word."""
    title = " ".join(title.split())
    if len(title) <= limit:
        return title
    cut = title[: limit - 1]
    return cut.rsplit(" ", 1)[0].rstrip(" ,;:.-") + "…"
