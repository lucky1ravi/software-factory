"""What people can do to a run: approve, answer, send back, stop and resume."""

from __future__ import annotations

import math
import re
import shutil
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from pathlib import Path

from factory import (
    ahead,
    creating,
    decisions,
    design_set,
    earlier,
    limits,
    milestones,
    product,
    several,
)
from factory.config import App, read_yaml
from factory.engine import ANSWERS_FILE, REQUEST_FILE, is_overdue
from factory.errors import NotAllowedError
from factory.flow import CONTROL, MERGE_GATES, Flow
from factory.guards import secrets_in
from factory.learning import liked_work
from factory.lesson_tests import save_case
from factory.lessons import INTAKE, Kind, Lesson, LessonBook
from factory.messages import Messages, quiet
from factory.pending import Pending
from factory.records import Records, StopOrder
from factory.review import beyond_choices
from factory.routes import RouteStep, conditions, for_form
from factory.standard import IN_A_RUN
from factory.state import Approval, RunState, WaitKind

ACCEPT_ALL = {"", "ok", "okay", "yes"}
ANALYST = "product-analyst"
PLANNER = "product-planner"
APPROVER, BACKUP = "approver", "backup"

# A job on GitHub lasts six hours at most. The five-hour limit always fits.
LONGEST_SLEEP = 8 * 24 * 60
# What a person chose at a gate is one line in the log.
LONGEST_NOTE = 2000


@dataclass(frozen=True)
class Reminder:
    """A message about a decision that has waited too long."""

    run_id: str
    text: str


class People:
    """Checks who may do what, does it, and writes it in the audit log."""

    def __init__(
        self, flow: Flow, records: Records, apps: Sequence[App], messages: Messages
    ) -> None:
        self.flow = flow
        at_once = flow.workflow.milestones_at_once
        flow.held = partial(milestones.held_by, records, at_once=at_once)
        flow.ended = partial(product.ended, records)
        if flow.workflow.milestones_ask_what_is_new:
            flow.nothing_new = product.nothing_new
        self.apps = {app.name: app for app in apps}
        self.workflow = flow.workflow
        self.records = records
        self.messages = messages
        self.lessons = LessonBook(records.root)

    def approve(self, run_id: str, gate: str, by: str, decided: str = "") -> str:
        """Approve the gate that the run waits at."""
        state = self._for_gate(run_id, by, gate, f"approve {gate}")
        if state.client_work and gate in MERGE_GATES and _same(by, state.started_by):
            self._refuse(
                state,
                by,
                f"approve {gate}",
                "On client work, the person who started the run can't be the one "
                "who approves the merge.",
            )
        pull = state.pulls.get(state.change)
        if not pull and self._has_change(state, gate):
            raise NotAllowedError(self.messages.no_pull(state))
        approval = Approval(gate, by, self.flow.now(), state.step.task, state.versions)
        if decided:
            # Who chose what, for anyone who asks later.
            self.flow.log(state, by, f"at {gate}, {_one_line(decided)}")
        if self._needs_two(state, gate):
            first = self._first_of_two(state, approval)
            if first is None:
                state.first_approvals.append(approval)
                self.flow.log(state, by, f"approved {gate}, a second person must too")
                return self._saved(
                    state,
                    f"@{by} approved {self.messages.gate(gate)}. This change touches "
                    "something sensitive, so a second person has to approve it too.",
                )
            if _same(first.by, by):
                raise NotAllowedError("You've approved this. A second person must too.")
            state.approvals.append(first)
        state.first_approvals = []
        state.approvals.append(approval)
        self.flow.log(state, by, f"approved {gate}")
        said = f"@{by} approved {self.messages.gate(gate)}."
        if state.type == "plan":
            self._remember_plan(state)
        elif gate == milestones.APPROVED_AT and not state.apps:
            said += self._go_on_in_milestones(state)
        if pull:
            # The next step needs the change in the app, so the merge comes first.
            state.to_merge = pull
            self.records.save(state)
            return said
        state.open_points = []
        self.flow.go_to(state, state.position + 1, self.records.folder(run_id))
        return self._saved(state, said)

    def _go_on_in_milestones(self, state: RunState) -> str:
        """A product that was cut into milestones is built one milestone at a time.

        The run ends here: it has the requirements, the prototype of the whole
        product and the plan. Each milestone is then a request of its own, which a
        person starts from the product's list. Returns what to tell them.
        """
        modules = milestones.cut(self.records.folder(state.run_id))
        if len(modules) < 2:
            return ""
        if not self._remember_plan(state):
            self.flow.log(
                state, CONTROL, "no name for the product, so it is built whole"
            )
            return (
                " The request names no app, so nothing can keep the plan, and the "
                "milestones can't be started one by one. This run builds the whole "
                "product."
            )
        # What all milestones share is designed once, here. Then this request ends.
        rest = state.route[state.position + 1 :]
        design = next(
            (at for at, step in enumerate(rest) if step.name == milestones.DESIGNED_AT),
            None,
        )
        del state.route[state.position + 1 + (0 if design is None else design + 1) :]
        self.flow.log(state, CONTROL, f"goes on in {len(modules)} milestones")
        said = f" The product is built in {len(modules)} milestones."
        if design is None:
            return (
                f"{said} This request ends here. Start {modules[0]} on the Today page."
            )
        return (
            f"{said} Next comes the design of what all of them share. After your "
            f"approval of it, this request ends, and {modules[0]} can be started "
            "from the list of milestones on the Today page."
        )

    def _remember_plan(self, state: RunState) -> bool:
        """An approved plan is read by every later run on this app."""
        folder = self.records.folder(state.run_id)
        plan = folder / "15-product-plan.md"
        name = state.app
        if not name:
            # A new product has no app yet. Its plan is kept under the name asked for.
            request = (folder / REQUEST_FILE).read_text(encoding="utf-8")
            wanted = creating.in_request(request)
            name = wanted.name if wanted else None
        if not name or not plan.is_file():
            return False
        kept = self.records.memory(name)
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(plan.read_text(encoding="utf-8"), encoding="utf-8")
        # What depends on what, for the program that lets a milestone be built.
        listed = folder / milestones.MODULES
        if listed.is_file():
            shutil.copyfile(listed, milestones.kept(self.records, name))
        return True

    def _needs_two(self, state: RunState, gate: str) -> bool:
        if gate not in self.workflow.two_person_gates:
            return False
        form = self.records.folder(state.run_id) / "01-intake.yaml"
        # Without the intake's answer nobody can say that it's harmless.
        if not form.is_file():
            return True
        touched = set(read_yaml(form).get("touches") or [])
        return bool(touched & set(self.workflow.two_person_touches))

    @staticmethod
    def _first_of_two(state: RunState, second: Approval) -> Approval | None:
        """An earlier approval of exactly these files at this gate."""
        return next(
            (one for one in state.first_approvals if _alike(one, second)),
            None,
        )

    def _for_gate(self, run_id: str, by: str, gate: str, what: str) -> RunState:
        """The run, if this person may decide at the gate where it waits."""
        state = self.records.load(run_id)
        allowed = self.workflow.may_approve(gate)
        if not any(_same(by, name) for name in allowed):
            self._refuse(state, by, what, _only(allowed, what))
        self._at_gate(state, gate)
        return state

    def _has_change(self, state: RunState, gate: str) -> bool:
        """Whether something has to be merged at this gate."""
        maker, folder = self.flow.maker(gate), self.records.work(state)
        pending = Pending(self.flow.factory, folder, state.step.task)
        return bool(maker and pending.pull(maker))

    def proposed(self, run_id: str, address: str, commit: str) -> str:
        """Remember the pull request that shows a finished change."""
        state = self.records.load(run_id)
        state.pulls[state.change] = address
        state.tested[address] = commit
        state.app_tests[address] = "waiting"
        self.flow.log(state, CONTROL, f"opened {address}")
        self.records.save(state)
        return self.messages.pull(state)

    def app_tested(self, run_id: str, address: str, commit: str, result: str) -> str:
        """Remember how the app's own tests ended. A warning, if they didn't pass."""
        state = self.records.load(run_id)
        # A newer change has its own tests.
        if state.tested.get(address) != commit:
            return ""
        state.app_tests[address] = result
        self.flow.log(state, CONTROL, f"GitHub's tests on {address}: {result}")
        self.records.save(state)
        waits = state.status in ("waiting", "done")
        if result == "passed" or not waits or state.pulls.get(state.change) != address:
            return ""
        return self.messages.pull(state)

    def merged(self, run_id: str, problem: str = "") -> str:
        """Go on after a merge, or wait at the gate again when it didn't work."""
        state = self.records.load(run_id)
        pull, state.to_merge = state.to_merge, None
        if pull is None:
            raise NotAllowedError("Nothing waits for a merge.")
        if problem:
            self.flow.log(state, CONTROL, f"could not merge {pull}: {problem}")
            # If two people had to approve it, both approved the same files.
            last = state.approvals.pop()
            while state.approvals and _alike(state.approvals[-1], last):
                state.approvals.pop()
            gate = state.step.name
            why = (
                f"The merge didn't work: {problem} You can merge {pull} yourself, and "
                "then"
            )
            # It waits anew, so the same press counts again, and the screen says why.
            self.flow.wait(state, "gate", gate, f"{why} approve this gate again.")
            self.records.save(state)
            return f"{why} reply `/approve {gate}` again."
        maker = self.flow.maker(state.step.name)
        if maker:
            work = self.records.work(state)
            Pending(self.flow.factory, work, state.step.task).merged(
                maker, state.change
            )
        self.flow.log(state, CONTROL, f"merged {pull}")
        state.open_points = []
        self.flow.go_to(state, state.position + 1, self.records.folder(run_id))
        return self._saved(state, f"The change is in the app: {pull}")

    def send_back(self, run_id: str, gate: str, by: str, comment: str) -> str:
        """Send work back from a gate, to the agent named first or the usual one."""
        state = self._for_gate(run_id, by, gate, f"send back {gate}")
        first, *rest = comment.split(maxsplit=1) or [""]
        named = first.rstrip(":") in self.flow.factory.agents
        agent = first.rstrip(":") if named else self._usual(state, gate)
        advice = ("".join(rest) if named else comment).strip()
        back = self.flow.last_step_of(state, agent, state.step.task)
        if back is None:
            raise NotAllowedError(f"{agent} hasn't worked on this run.")
        self._advise(state, by, agent, advice, gate)
        self._give_the_list(state, agent)
        words = beyond_choices(advice)
        noted = self._learn(state, by, agent, words) if words else ""
        self.flow.log(state, by, f"sent {gate} back to {agent}")
        state.open_points = []
        self.flow.go_to(state, back, self.records.folder(run_id))
        said = f"Sent back to {self.messages.agent(agent)}."
        return self._saved(state, f"{said} {noted}".strip())

    def change(self, run_id: str, by: str, text: str) -> str:
        """The person wants something else now: go back to the requirements.

        Everything after them is done again, with the earlier documents as a start,
        and every gate asks again. What is merged into the app already stays.
        """
        state = self.records.load(run_id)
        if not (self._is_approver(by) or _same(by, state.started_by)):
            self._refuse(
                state,
                by,
                "change the request",
                "Only an approver or the person who started the run can.",
            )
        self._waits_for(state, ("gate", "answer", "decision"))
        analyst = ANALYST
        route = (
            for_form(self.workflow.routes[state.type], self._conditions(state))
            if state.type
            else []
        )
        if state.apps:
            route = several.route(route, state.apps)
        start = next((i for i, s in enumerate(route) if s.name == analyst), None)
        if start is None or not self.flow.last_step_of(state, analyst, None):
            raise NotAllowedError(
                "This run has no requirements to change yet. Start a new request "
                "instead."
            )
        redone = sum(a.usd for a in state.attempts if a.position >= start)
        self._advise(state, by, analyst, text.strip(), "change")
        self._give_the_list(state, analyst)
        state.to_fix = [
            "The person wants a change: follow the newest comments/change file. "
            "Change the requirements it touches, keep the rest, and list under "
            '"Changes" what is different.'
        ]
        folder = self.records.folder(run_id)
        _drop_unmerged(folder)
        state.route, state.open_points = route, []
        self.flow.log(state, by, f"changed the request: {text.strip()[:200]}")
        self.flow.go_to(state, start, folder)
        said = (
            "The change goes to the requirements first, then everything after them "
            f"is done again. Those steps cost US${redone:.2f} the first time."
        )
        return self._saved(state, said)

    def _conditions(self, state: RunState) -> set[str]:
        """What the intake found, which decides the steps of this run."""
        form = read_yaml(self.records.folder(state.run_id) / "01-intake.yaml")
        chosen = [self.apps.get(name) for name in state.apps or [state.app or ""]]
        holds = conditions(form, any(a and a.security_review for a in chosen))
        return holds | {"design", "risk"} if state.apps else holds

    def _give_the_list(self, state: RunState, agent: str) -> None:
        """Give a run from before the list of what every product has.

        The analyst settles the list for one request, and the planner for a whole
        product. So a run keeps what it started with, until a person sends its
        requirements or its plan back.
        """
        folder = self.records.folder(state.run_id)
        for path in self.workflow.shared:
            new = path.name == IN_A_RUN and not (folder / path.name).is_file()
            if new and agent in (ANALYST, PLANNER):
                shutil.copyfile(path, folder / path.name)

    def _usual(self, state: RunState, gate: str) -> str:
        """Who gets the work back: the gate's usual agent, if it worked in this run."""
        usual = self.workflow.gates[gate].sends_back_to
        worked = [one.agent for one in state.attempts]
        return usual if usual in worked or not worked else worked[-1]

    def answer(self, run_id: str, by: str, text: str) -> str:
        """Answer an agent's questions. The person who asked may answer too."""
        state = self.records.load(run_id)
        if not (self._is_approver(by) or _same(by, state.started_by)):
            self._refuse(
                state,
                by,
                "answer",
                "Only an approver or the person who " "started the run can answer.",
            )
        self._waits_for(state, ("answer",))
        words = text.strip()
        noted = ""
        asker = state.waiting.what if state.waiting else ""
        note = state.waiting.note if state.waiting else ""
        if words.lower() in ACCEPT_ALL and not decisions.is_plain_yes(note, words):
            words = decisions.ALL_AS_SUGGESTED
        path = self.records.folder(run_id) / ANSWERS_FILE
        with path.open("a", encoding="utf-8") as file:
            file.write(f"## {self.flow.now()}, {by}\n\n{note}\n\nAnswer: {words}\n\n")
        self.flow.log(state, by, "answered")
        # A person's own answer shows what the agent should have known. A decision that
        # is theirs to make doesn't.
        own = words != decisions.ALL_AS_SUGGESTED and not decisions.only_decisions(note)
        if own and asker in self.flow.factory.agents:
            said = f"Asked: {_asked(note, words)} Answer: {words}"
            noted = self._learn(state, by, asker, said)
        self.flow.fresh_start(state)
        self.flow.settle(state, self.records.folder(run_id))
        return self._saved(state, f"Thanks, the answer is saved. {noted}".strip())

    def again(self, run_id: str, by: str, advice: str) -> str:
        """Give the last agent one more try. After a crash it needs no advice."""
        state = self._for_approver(run_id, by, "ask for another try")
        if state.status == "stopped":
            return self._again_after_a_stop(state, by, advice)
        self._waits_for(state, ("decision", "agent", "plan"))
        back = state.waiting.back_to if state.waiting else None
        if back is None:
            raise NotAllowedError("There is no earlier step to try again.")
        noted = ""
        if advice or not state.last_broke:
            agent = state.route[back].name
            self._advise(state, by, agent, advice, "again")
            noted = self._learn(state, by, agent, advice)
        else:
            self.flow.fresh_start(state)
        self.flow.log(state, by, "asked for another try")
        self.flow.go_to(state, back, self.records.folder(run_id))
        return self._saved(state, f"It gets one more try. {noted}".strip())

    def _again_after_a_stop(self, state: RunState, by: str, advice: str) -> str:
        """Go on with a stopped run, and tell the agent something first."""
        back = self.flow.agent_step(state)
        if back is None:
            raise NotAllowedError("There is no step to try again. Reply `/resume`.")
        _close_lost(state, self.flow.now())
        _say_why_thrown_away(state)
        told = state.to_fix
        agent = state.route[back].name
        self._advise(state, by, agent, advice, "again")
        state.to_fix = [*told, *state.to_fix]
        noted = self._learn(state, by, agent, advice)
        self.flow.log(state, by, "resumed with advice")
        self.flow.go_to(state, back, self.records.folder(state.run_id))
        return self._saved(state, f"The run goes on. {noted}".strip())

    def feedback(self, run_id: str, by: str, kind: Kind, agent: str, words: str) -> str:
        """Praise or a fault, about one agent's work. It changes nothing in the run."""
        state = self.records.load(run_id)
        if not (self._is_approver(by) or _same(by, state.started_by)):
            self._refuse(
                state,
                by,
                "give feedback",
                "Only an approver or the person who started the run can.",
            )
        if agent not in self.flow.factory.agents or not words:
            raise NotAllowedError(
                "Name the agent and say what you mean, such as "
                "`/wrong builder: dates must look like 23 Dec 2026`."
            )
        noted = self._learn(state, by, agent, words, kind, correcting=False)
        self.records.save(state)
        return noted

    def approve_lesson(
        self,
        run_id: str,
        by: str,
        lesson_id: str,
        words: str,
        everywhere: bool,
        never: str = "",
        always: str = "",
    ) -> str:
        """Let an agent read a lesson from now on."""
        state = self._for_approver(run_id, by, "approve a lesson")
        now = self.flow.now()
        lesson = self.lessons.approve(
            lesson_id, by, now, words, everywhere, never, always
        )
        self.flow.log(state, by, f"approved lesson {lesson.id}: {lesson.text}")
        self.records.save(state)
        name = self.messages.agent(lesson.agent)
        return (
            f"Lesson {lesson.id} counts now. {name[:1].upper() + name[1:]} reads it in "
            f"{lesson.where()}:\n> {quiet(lesson.text)}"
        )

    def reject_lesson(self, run_id: str, by: str, lesson_id: str) -> str:
        """Keep a lesson away from the agents."""
        state = self._for_approver(run_id, by, "reject a lesson")
        lesson = self.lessons.reject(lesson_id, by, self.flow.now())
        self.flow.log(state, by, f"rejected lesson {lesson.id}")
        self.records.save(state)
        return f"Lesson {lesson.id} is rejected. No agent reads it."

    def same_lesson(self, run_id: str, by: str, lesson_id: str, into: str) -> str:
        """Two lessons are one mistake: keep the earlier one, and count it again."""
        state = self._for_approver(run_id, by, "join two lessons")
        kept = self.lessons.same(lesson_id, into, by, self.flow.now())
        self.flow.log(state, by, f"lesson {lesson_id} is the same as {kept.id}")
        self.records.save(state)
        return (
            f"Lesson {lesson_id} is the same mistake as {kept.id}, so only {kept.id} "
            f"stays. It has happened again {kept.repeats} times: make it clearer with "
            f"`/lesson approve {kept.id}` and the new words."
        )

    def _learn(
        self,
        state: RunState,
        by: str,
        agent: str,
        words: str,
        kind: Kind = "avoid",
        correcting: bool = True,
    ) -> str:
        """Note a proposed lesson, and say where to decide about it."""
        if secrets_in({"words": words}):
            return (
                "I didn't note a lesson, because the words look as if they hold a "
                "password or a key. Say it again without that."
            )
        # Agent 1 finds out the app, so its lessons can't belong to one.
        intake = agent == INTAKE
        lesson = self.lessons.add(
            agent=agent,
            app=None if intake else state.app,
            kind=kind,
            said=words,
            by=by,
            at=self.flow.now(),
            run_id=state.run_id,
            everywhere=intake,
            client=state.client_work,
        )
        if correcting:
            state.learning = [lesson.id]
        if kind == "avoid" and lesson.status != "rejected" and not lesson.case:
            self._keep_case(state, lesson)
        example = ""
        if kind == "keep" and lesson.status != "rejected":
            kept = liked_work(self.records.root, state, lesson)
            if kept:
                self.lessons.keep_examples(lesson.id, kept, state.app, state.run_id)
                example = " I also kept a copy of that work as an example."
        decide = f"`/lesson approve {lesson.id}`"
        if lesson.status == "approved":
            if kind == "keep":
                return f"This is lesson {lesson.id} already.{example}"
            return (
                f"⚠️ This is lesson {lesson.id} already, so the mistake happened "
                f"again ({lesson.repeats} times). Make the rule clearer with "
                f"`/lesson approve {lesson.id}` and the new words."
            )
        said = (
            f"I noted it as lesson {lesson.id}, for {lesson.where()}. It counts once "
            f"it's approved: {decide}.{example}"
        )
        if lesson.like:
            earlier = self.lessons.get(lesson.like)
            said += (
                f"\n⚠️ It looks like lesson {earlier.id}:\n> {quiet(earlier.text)}\n"
                "If it is the same mistake, reply "
                f"`/lesson same {lesson.id} {earlier.id}`."
            )
        return said

    def _keep_case(self, state: RunState, lesson: Lesson) -> None:
        """Keep what the agent had, so that the lesson can be tested later."""
        spec = self.flow.factory.agents[lesson.agent]
        # An answer that was just given is what the agent didn't have.
        answered = [ANSWERS_FILE] if lesson.said.startswith("Asked: ") else []
        if case := save_case(self.records.root, state, spec, lesson, answered):
            self.lessons.keep_case(lesson.id, case)

    def stop(self, run_id: str, by: str, reason: str) -> str:
        """Stop one run. A step that is under way ends without being used."""
        state = self.records.load(run_id)
        if not (self._is_approver(by) or _same(by, state.started_by)):
            self._refuse(
                state,
                by,
                "stop",
                "Only an approver or the person who " "started the run can stop it.",
            )
        if state.status in ("stopped", "done"):
            raise NotAllowedError(f"The run is already {state.status}.")
        self.flow.stop(state, by, reason.strip() or f"{by} pressed stop.")
        return self._saved(state, "")

    def resume(self, run_id: str, by: str, app: str = "") -> str:
        """Go on after a stop, a crash, or once a missing part is there.

        A new product's run also learns here which app it has become.
        """
        state = self._for_approver(run_id, by, "resume")
        if state.open_attempt:
            _close_lost(state, self.flow.now())
        elif state.status != "stopped":
            self._waits_for(state, ("agent", "code"))
            if state.app is None and state.waiting and state.waiting.kind == "code":
                self._becomes(state, app)
        else:
            _say_why_thrown_away(state)
        self.flow.log(state, by, "resumed")
        self.flow.fresh_start(state)
        self.flow.settle(state, self.records.folder(run_id))
        return self._saved(state, "The run goes on.")

    def new_app(self, run_id: str, by: str, words: str) -> str:
        """Agree to make the app of a new product. The workflow makes it."""
        state = self._for_approver(run_id, by, "create an app")
        self._waits_for(state, ("code",))
        if state.app is not None:
            raise NotAllowedError(f"This run already has an app: {state.app}.")
        app = creating.typed(words)
        self.flow.log(state, by, f"new app {app.name}")
        return self._saved(state, f"Making the app **{app.name}**.")

    def write_documents(self, run_id: str, by: str) -> str:
        """Have the design documents written for a run that began without them.

        The run takes one more step where it is, and then goes on or ends as before.
        """
        state = self._for_approver(run_id, by, "ask for the design documents")
        folder = self.records.folder(run_id)
        there = {path.relative_to(folder).as_posix() for path in folder.rglob("*")}
        if why := design_set.not_now(state, there):
            raise NotAllowedError(why)
        state.insert_step(RouteStep("agent", design_set.WRITER))
        self.flow.log(state, by, "asked for the design documents")
        # The run may be old, and its limits may be used up.
        most = self.workflow.limits.runs[state.size]
        state.limit_usd = max(state.limit_usd, round(state.spent_usd + most.usd, 2))
        hours = state.seconds_worked / 3600 + most.hours
        state.limit_hours = max(state.limit_hours, round(hours, 1))
        self.flow.fresh_start(state)
        self.flow.settle(state, folder)
        return self._saved(state, "The Design Writer writes the four documents.")

    def _becomes(self, state: RunState, name: str) -> None:
        """Connect a new product with its entry in the settings."""
        app = self.apps.get(name)
        if app is None:
            known = ", ".join(self.apps)
            raise NotAllowedError(
                f"Which app is it? Reply `/resume` and its name. The settings know "
                f"these: {known}."
            )
        if app.client and not app.consent:
            raise NotAllowedError(
                f"{app.name} belongs to {app.client}, and there is no record of their "
                "permission to use AI. Add it to the settings first."
            )
        state.app = app.name
        state.client_work = state.client_work or bool(app.client)
        self.lessons.claim(state.run_id, app.name)

    def app_made(self, run_id: str, name: str) -> str:
        """The new product's app is there now, so the run can use it."""
        state = self.records.load(run_id)
        self._waits_for(state, ("code",))
        self._becomes(state, name)
        self.flow.log(state, CONTROL, f"made the app {name}")
        self.flow.fresh_start(state)
        self.flow.settle(state, self.records.folder(run_id))
        return self._saved(state, f"**{name}** is ready, and the run goes on.")

    def app_not_made(self, run_id: str, why: str) -> None:
        """Note the failed try, so that the same press counts again."""
        state = self.records.load(run_id)
        if state.waiting:
            self.flow.log(state, CONTROL, "could not make the app")
            state.waiting.since = self.flow.now()
            # The screen shows why, next to the button that tries again.
            state.waiting.note = why
            self.records.save(state)

    def set_limit(self, run_id: str, by: str, usd: float) -> str:
        """Change how much money one run may use."""
        state = self._for_approver(run_id, by, "change the limit")
        if usd <= state.spent_usd:
            raise NotAllowedError(
                f"The run has already used US${state.spent_usd:.2f}, so the new "
                "limit must be higher."
            )
        self.flow.log(state, by, f"limit US${state.limit_usd:g} to US${usd:g}")
        state.limit_usd = usd
        state.warned = [name for name in state.warned if name != "run money"]
        return self._saved(state, f"The money limit is now US${usd:g}.")

    def stop_all(self, by: str, reason: str) -> str:
        """The big stop button: no run takes another step."""
        self._check_approver(by, "stop everything")
        why = reason.strip() or f"{by} pressed stop for everything."
        self.records.order_stop(StopOrder(by, self.flow.now(), why))
        return (
            "**Everything is stopped.** No run takes another step.\n\n"
            "Reply `/resume all` to go on."
        )

    def resume_all(self, by: str) -> str:
        """Release the big stop button."""
        self._check_approver(by, "resume everything")
        self.records.lift_stop()
        return "Runs can go on again."

    def switch_known(self, run_id: str, by: str, number: str, on: bool) -> str:
        """Stop telling agents about one known mistake, or start again."""
        self._check_approver(by, "switch known mistakes")
        if number not in {one.id for one in self.flow.factory.known}:
            raise NotAllowedError(f"There is no known mistake {number}.")
        self.records.switch_known(number, on, by, self.flow.now())
        state = self.records.load(run_id)
        word = "on" if on else "off"
        self.flow.log(state, by, f"switched {word} known mistake {number}")
        self.records.save(state)
        return f"Known mistake {number} is {word} from the next step on, in every run."

    def go_on(self) -> list[str]:
        """Give each run that waits for the Claude plan another try.

        A run whose message said when the plan works again is left alone until then.
        A run that waits for a build which never reported back goes on without it.
        """
        woken: list[str] = []
        if self.records.stop_order():
            return woken
        for state in self.records.all():
            waiting = state.waiting
            if state.status == "ready" and self._build_is_lost(state):
                woken.append(state.run_id)
            if waiting and waiting.kind == "earlier" and self._released(state):
                woken.append(state.run_id)
            if waiting and waiting.kind == "plan" and waiting.back_to is not None:
                since = datetime.fromisoformat(waiting.since)
                due = limits.plan_works_at(waiting.note, since)
                if due and self.flow.clock() < due:
                    continue
                self.flow.log(state, CONTROL, "looks whether the plan works again")
                self.flow.fresh_start(state)
                folder = self.records.folder(state.run_id)
                self.flow.go_to(state, waiting.back_to, folder)
                self.records.save(state)
                woken.append(state.run_id)
        return woken

    def _released(self, state: RunState) -> bool:
        """Let a module go on whose earlier module is now finished or given up.

        It was designed against older code, so the architect looks at it again.
        """
        waiting = state.waiting
        folder = self.records.folder(state.run_id)
        if waiting is None or waiting.back_to is None:
            return False
        if self.flow.held(state, folder):
            return False
        app = self.apps.get(state.app or "")
        if app:
            # What was given at the start of the run is out of date by now.
            for name, text in app.guides.items():
                (folder / name).write_text(text, encoding="utf-8")
            if done := earlier.work(self.records, app.name):
                (folder / earlier.EARLIER_WORK).write_text(done, encoding="utf-8")
        if mine := milestones.module_of(state, folder):
            # What the other milestone added to the product's documents.
            product.give(self.records, mine[0], mine[1], folder)
        position = waiting.back_to
        design = next(
            (
                at
                for at in range(position - 1, -1, -1)
                if state.route[at].name == "architect"
            ),
            None,
        )
        self.flow.fresh_start(state)
        if design is not None:
            state.to_fix = [milestones.CHECK_AGAIN]
            position = design
        self.flow.log(state, CONTROL, "the earlier milestone is finished")
        self.flow.go_to(state, position, folder)
        self.records.save(state)
        return True

    def _build_is_lost(self, state: RunState) -> bool:
        if state.position >= len(state.route):
            return False
        early = ahead.latest(state, state.position)
        if early is None or early.ended_at is not None:
            return False
        return is_overdue(early, self.flow.clock())

    def minutes_to_reset(self, run_id: str) -> int | None:
        """How long until a run that waits for the Claude plan can be woken.

        Nothing for a run that doesn't wait for it, or that waits more than a week.
        The timer looks at those. A job on GitHub can't sleep a whole day, so a long
        wait is slept by several jobs, one after the other.
        """
        waiting = self.records.load(run_id).waiting
        if not waiting or waiting.kind != "plan" or waiting.back_to is None:
            return None
        since = datetime.fromisoformat(waiting.since)
        due = limits.plan_works_at(waiting.note, since)
        if due is None:
            return None
        minutes = math.ceil((due - self.flow.clock()).total_seconds() / 60)
        return minutes if 0 < minutes <= LONGEST_SLEEP else None

    def reminders(self) -> list[Reminder]:
        """Decisions that have waited too long, and agents that went silent."""
        found = []
        for state in self.records.all():
            text = self._silent(state) or self._late(state)
            if text:
                self.flow.log(state, CONTROL, "sent a reminder")
                self.records.save(state)
                found.append(Reminder(state.run_id, text))
        return found

    def _silent(self, state: RunState) -> str | None:
        attempt = state.open_attempt
        if attempt is None or attempt.token in state.warned:
            return None
        if not is_overdue(attempt, self.flow.clock()):
            return None
        state.warned.append(attempt.token)
        agent = self.messages.agent(attempt.agent)
        who = self._mention(self.workflow.approvers)
        return f"{who} No word from {agent}. Reply `/resume` to try the step again."

    def _late(self, state: RunState) -> str | None:
        after, waiting = self.workflow.reminders, state.waiting
        if state.status != "waiting" or waiting is None:
            return None
        if waiting.kind in ("agent", "plan", "earlier"):
            return None
        since = datetime.fromisoformat(waiting.since)
        hours = (self.flow.clock() - since).total_seconds() / 3600
        if hours >= after.backup_after_hours and BACKUP not in waiting.reminded:
            waiting.reminded += [APPROVER, BACKUP]
            names = self.workflow.backup or self.workflow.approvers
        elif hours >= after.approver_after_hours and APPROVER not in waiting.reminded:
            waiting.reminded.append(APPROVER)
            names = self.workflow.approvers
        else:
            return None
        waited = f"{self._mention(names)} This has waited {hours:.0f} hours."
        return f"{waited}\n\n{self.messages.now(state)}"

    @staticmethod
    def _mention(names: tuple[str, ...]) -> str:
        return " ".join(f"@{name}" for name in names)

    # Rules that every action shares

    def _saved(self, state: RunState, happened: str) -> str:
        self.records.save(state)
        return "\n\n".join(filter(None, [happened, self.messages.now(state)]))

    def _advise(
        self, state: RunState, by: str, agent: str, advice: str, label: str
    ) -> None:
        """Save what a person wants from an agent. Later agents read it too."""
        if not advice:
            raise NotAllowedError("Please add what should change.")
        folder = self.records.folder(state.run_id) / "comments"
        folder.mkdir(exist_ok=True)
        name = f"{label}-{len(list(folder.iterdir())) + 1}.md"
        to = self.messages.agent(agent)
        app = (
            state.route[state.position].app
            if state.apps and state.status != "done"
            else None
        )
        to += f" for {app}" if app else ""
        text = f"From {by} to {to}, {self.flow.now()}\n\n{advice}\n"
        (folder / name).write_text(text, encoding="utf-8")
        self.flow.fresh_start(state)
        state.to_fix = [f"Follow the comment in comments/{name}."]

    def _for_approver(self, run_id: str, by: str, what: str) -> RunState:
        state = self.records.load(run_id)
        if not self._is_approver(by):
            self._refuse(state, by, what, self._approvers_only(what))
        return state

    def _check_approver(self, by: str, what: str) -> None:
        if not self._is_approver(by):
            raise NotAllowedError(self._approvers_only(what))

    def _approvers_only(self, what: str) -> str:
        return _only(self.workflow.approvers + self.workflow.backup, what)

    def _is_approver(self, by: str) -> bool:
        people = self.workflow.approvers + self.workflow.backup
        return any(_same(by, name) for name in people)

    def _refuse(self, state: RunState, by: str, what: str, why: str) -> None:
        self.flow.log(state, by, f"refused: {what}")
        self.records.save(state)
        raise NotAllowedError(why)

    def _at_gate(self, state: RunState, gate: str) -> None:
        self._waits_for(state, ("gate",))
        if state.step.name != gate:
            raise NotAllowedError(f"The run waits at {state.step.name}, not {gate}.")

    @staticmethod
    def _waits_for(state: RunState, kinds: tuple[WaitKind, ...]) -> None:
        if state.waiting is None or state.waiting.kind not in kinds:
            raise NotAllowedError("The run isn't waiting for that.")


def _asked(note: str, answer: str) -> str:
    """The questions that the answer names by number, or else the start of them all."""
    numbers = set(re.findall(r"\b(\d{1,2})\s*:", answer))
    named = [
        line.strip()
        for line in note.splitlines()
        if line.strip().partition(".")[0] in numbers
    ]
    return " ".join(" ".join(named or note.split()).split())[:500]


def _same(one: str, other: str) -> bool:
    return one.casefold() == other.casefold()


def _only(people: Sequence[str], what: str) -> str:
    return f"Only {', '.join(people)} can {what}. This was ignored and logged."


def _one_line(text: str) -> str:
    return " ".join(text.split())[:LONGEST_NOTE]


def _alike(one: Approval, two: Approval) -> bool:
    """Whether both approve exactly the same files at the same gate."""
    return (one.gate, one.task, one.files) == (two.gate, two.task, two.files)


def _drop_unmerged(folder: Path) -> None:
    """Changes to the app that nobody merged belong to the old wish."""
    roots = [folder, *folder.glob("apps/*")]
    for root in roots:
        for patch in [*root.glob("*.patch"), *root.glob("tasks/*/*.patch")]:
            patch.unlink()


def _close_lost(state: RunState, now: str) -> None:
    """End a try that never reported back. It counts at a usual amount."""
    attempt = state.open_attempt
    if attempt:
        attempt.ended_at, attempt.usd = now, attempt.limit_usd
        attempt.outcome, attempt.problems = "broken", ["It never reported back."]


def _say_why_thrown_away(state: RunState) -> None:
    """Tell an agent which rule it broke. Its next try would do the same again."""
    last = state.attempts[-1] if state.attempts else None
    if not last or last.outcome != "failed" or last.problems == state.to_fix:
        return
    state.to_fix = [
        f"Your last try was thrown away, because it {problem} Leave such files as they "
        "are, even if your task tells you to change them."
        for problem in last.problems[:1]
    ]
