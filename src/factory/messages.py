"""What people read: plain words, and the exact reply that moves the run on."""

from __future__ import annotations

from collections.abc import Container, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

from factory import plain
from factory.config import Factory, Workflow
from factory.notes import sort_notes
from factory.pages import PAGE, PARTS, PICTURES, REPORT
from factory.papers import FOLDER
from factory.routes import RouteStep
from factory.state import RunState

RELEASE_PLAN = "11-release-plan.md"
TYPES = {
    "new_product": "New product",
    "change": "Change to an existing app",
    "migration": "Migration",
    "document": "Solution document or estimate",
    "demo": "Client demo",
    "small_fix": "Small fix",
}
TOUCHES = {"login": "login", "payments": "payments", "personal_data": "personal data"}


def quiet(text: str) -> str:
    """Text from an agent must not notify anyone, so @ stops being a mention."""
    return text.replace("@", "@\u200b")


def bullets(items: Sequence[str]) -> str:
    """A Markdown list."""
    return "\n".join(f"- {quiet(item)}" for item in items)


def numbered(items: Sequence[str]) -> str:
    """A numbered list, so that people can answer by number."""
    lines = enumerate(map(quiet, items), 1)
    return "\n".join(f"{number}. {item}" for number, item in lines)


# For these, a person hears about it at once.
SERIOUS = ("S1", "S2")

# How the app's own tests on GitHub ended, as `scripts/app.sh tests` words it.
APP_TESTS = {
    "waiting": "The factory is waiting for GitHub's own tests on this change.",
    "passed": "GitHub's own tests on this change passed.",
    "failed": "GitHub's own tests on this change did not pass. Look at them on the "
    "pull request before you approve.",
    "not-started": "GitHub's own tests on this change never started, so GitHub has "
    "not checked it. The pull request says why. It is often GitHub's billing.",
    "running": "GitHub's own tests on this change had not finished. Look at the pull "
    "request before you approve.",
    "none": "GitHub ran no tests of the app on this change.",
    "unreadable": "The factory could not see GitHub's tests on this change, so look "
    "at the pull request. If this happens every time, give the key APPS_TOKEN the "
    "permission Actions: Read-only.",
}


@dataclass(frozen=True)
class Ticket:
    """A problem of a running app, ready to become an issue."""

    title: str
    text: str


class Messages:
    """Writes every message, using the agents' and gates' real names."""

    def __init__(
        self, factory: Factory, workflow: Workflow, files_at: str = ""
    ) -> None:
        self.factory = factory
        self.workflow = workflow
        self.files_at = files_at

    def agent(self, name: str) -> str:
        """An agent's number and title."""
        spec = self.factory.agents[name]
        return f"agent {spec.number} ({spec.title})"

    def gate(self, name: str) -> str:
        """A gate's number and title."""
        return f"{name.replace('gate-', 'Gate ')}: {self.workflow.gates[name].title}"

    def used(self, state: RunState) -> str:
        """Money and time used so far."""
        minutes = state.seconds_worked / 60
        return (
            f"Used so far: US${state.spent_usd:.2f} of US${state.limit_usd:g}, "
            f"and {minutes:.0f} of {state.limit_hours * 60:g} minutes."
        )

    def now(self, state: RunState) -> str:
        """Where the run is, and what happens next."""
        text = self._now(state)
        if state.apps and state.status != "done" and state.route:
            app = state.route[min(state.position, len(state.route) - 1)].app
            if app:
                number = state.apps.index(app) + 1
                return f"**{quiet(app)}**, app {number} of {len(state.apps)}.\n\n{text}"
        return text

    def _now(self, state: RunState) -> str:
        match state.status:
            case "done":
                text = f"**The run is finished.** {self.used(state)}"
                for name in state.files:
                    if name == RELEASE_PLAN or name.endswith(f"/{RELEASE_PLAN}"):
                        text += f"\n\n{self._release(state, name)}"
                if state.change in state.pulls:
                    text += f"\n\n{self.pull(state)}"
                if state.left_over:
                    text += f"\n\n{self.left(state.left_over, state.seen_faults)}"
                if len(state.apps) > 1:
                    number = int(state.run_id.split("-")[0])
                    text += (
                        "\n\nTo try the built apps against each other, run the "
                        f"workflow **Apps together** with the number `{number}`."
                    )
                return text
            case "stopped":
                return (
                    f"**The run is stopped.** {state.stop_reason}\n\n"
                    f"{self.used(state)}\n\n"
                    "Reply `/resume` to go on, or `/again` and your advice to tell the "
                    "agent something first. To raise the money limit, reply with the "
                    "new amount, such as `/limit 60`."
                )
            case "waiting":
                return self._waiting(state)
            case "working":
                return f"{_first(self.agent(state.step.name))} is working."
            case "ready":
                return f"Next: {self.agent(state.step.name)}. {self.used(state)}"

    def _waiting(self, state: RunState) -> str:
        waiting = state.waiting
        if waiting is None:
            return "The run is waiting."
        note = f"\n\n{quiet(waiting.note)}" if waiting.note else ""
        match waiting.kind:
            case "gate":
                return self._gate(state)
            case "answer":
                return (
                    f"**{_first(self.agent(waiting.what))} needs an answer.**{note}"
                    "\n\nReply with `/answer`, the number and your answer, such as "
                    "`/answer 1: only managers. 3: yes, but 10 days.` Your own words "
                    'replace the suggestion, and "yes, but" changes a part of it. '
                    "It counts for every question that you skip. `/answer ok` accepts "
                    "them all."
                )
            case "decision":
                reply = "" if state.last_broke else " with your advice"
                title = self.factory.agents[waiting.what].title
                return (
                    f"**{_first(self.agent(waiting.what))} needs your decision.** "
                    f"{plain.decision(title, waiting.note)}"
                    f"{note}\n\n{self.used(state)}\n\n"
                    f"Reply `/again`{reply} for one more try, or `/stop`."
                )
            case "earlier":
                return (
                    "**The design is ready, and now it waits.** Tests and tasks are "
                    "written when the milestone that this one builds on is finished "
                    f"({waiting.what}). You don't have to do anything. "
                    "The design is then checked against what was built, and you "
                    "approve it again."
                )
            case "plan":
                return (
                    f"**Your Claude plan is used up for now.**{note}\n\n"
                    "You don't have to do anything: the run goes on by itself soon "
                    "after the limit resets, day or night. To try sooner, reply "
                    "`/again`."
                )
            case "code":
                needs = f"**{_first(self.agent(waiting.what))} needs the app's code.**"
                if state.app:
                    return (
                        f"{needs} The settings say nothing about "
                        f"{quiet(state.app)}'s code. Add it to `.factory/apps.yaml` "
                        "with its `code:` part, then reply `/resume`."
                    )
                return (
                    f"{needs} This is a new product, so it needs an app of its own. "
                    "Press **Create the app** on the run's screen, or reply `/new-app"
                    " page` and its name for one web page with no server, `/new-"
                    "app web` for an app with sign-in and a database, or `/new-app "
                    "any` for every other kind. The repository is public, so keep "
                    "anything confidential out of it. If the app is in "
                    "the settings already, reply `/resume` and the app's name."
                )
            case "agent":
                return (
                    f"Next is {self.agent(waiting.what)}, which isn't built yet, so "
                    f"the run waits here. {self.used(state)}\n\n"
                    "If the last result is wrong, reply `/again` and say what is "
                    "wrong. Once the next agent is built, reply `/resume`."
                )

    def _gate(self, state: RunState) -> str:
        name = state.step.name
        task = f" for task {state.step.task}" if state.step.task else ""
        parts = [f"**{self.gate(name)}{task}. Your decision is needed.**"]
        if state.waiting and state.waiting.note:
            parts.append(quiet(state.waiting.note))
        seen, new = [n for n in state.files if not _shown(n)], state.new_files
        # The design documents say what the agents' notes say, and more.
        seen.sort(key=lambda name: f"{FOLDER}/" not in name)
        fresh = [self._file(state, name) for name in seen if name in new]
        known = [self._file(state, name) for name in seen if name not in new]
        if fresh:
            parts.append(f"To read:\n{bullets(fresh)}")
        if known:
            parts.append(f"Approved before, and still the same: {', '.join(known)}")
        plan = f"{state.part}/{RELEASE_PLAN}" if state.part else RELEASE_PLAN
        if plan in new:
            parts.append(self._release(state, plan))
        if PAGE in state.files:
            parts.append(self._prototype(state))
        if state.change in state.pulls:
            parts.append(self.pull(state))
        if state.notes:
            parts += self.decisions(state.notes)
        if state.open_points:
            parts.append(f"Still open:\n{bullets(state.open_points)}")
        if state.left_over:
            parts.append(self.left(state.left_over, state.seen_faults))
        if notes := self.notes(state.notes):
            parts.append(notes)
        parts.append(self.used(state))
        parts.append(
            f"Reply `/approve {name}`, or `/send-back {name}` and what to change."
        )
        return "\n\n".join(parts)

    def no_pull(self, state: RunState) -> str:
        """Why a change can't be merged, and how to get its pull request."""
        text = (
            "The pull request for this change couldn't be opened. The factory's login "
            "for the apps, the secret APPS_TOKEN, needs the permissions Contents and "
            "Pull requests for that repository, both read and write."
        )
        if state.position >= len(state.route) or state.step.kind != "gate":
            return text
        last = state.route[state.position - 1].name
        return (
            f"{text} Once it has them, reply `/send-back {state.step.name} {last}: "
            "check again`, and the pull request comes after that."
        )

    def pull(self, state: RunState) -> str:
        """Where people see the change that waits for their decision."""
        address = state.pulls[state.change]
        if state.status == "done":
            text = f"**The corrected documents** wait for your merge: {address}"
        else:
            text = f"**The change:** {address}"
        result = state.app_tests.get(address, "waiting")
        # A message stays as it is, so it doesn't say that something is still awaited.
        if result == "waiting" or result not in APP_TESTS:
            return text
        said = APP_TESTS[result]
        return f"{text}\n\n{said if result == 'passed' else f'**{said}**'}"

    def ticket(self, state: RunState, found: Mapping[str, Any]) -> Ticket:
        """A ticket of agent 13. For a serious one, the approvers get a message."""
        severity, release = found["severity"], found["release"]
        since = f"It may come from the release {release}." if release else ""
        call = ""
        if severity in SERIOUS:
            call = " ".join(f"@{name}" for name in self.workflow.approvers)
        steps = numbered(found["steps"])
        text = "\n\n".join(
            [
                f"**{severity}**, since {found['began']}. {since} {call}".strip(),
                f"## What people notice\n\n{quiet(found['what_people_notice'])}",
                f"## How to repeat it\n\n{steps}",
                f"## Likely cause\n\n{quiet(found['likely_cause'])}",
                f"---\n{_first(self.agent('operate-maintain'))} wrote this in the run "
                f"`{state.run_id}`, from the signals {', '.join(found['signals'])}. To "
                "let the factory work on it, add the label `factory`.",
            ]
        )
        title = f"{severity}: {quiet(found['title'])}"
        return Ticket(f"{state.app}, {title}" if state.app else title, text)

    def report(self, answer: Mapping[str, Any]) -> str:
        """What the auditor found, for the daily issue."""
        points = [
            f"**{point['kind'].capitalize()}**"
            + (f", `{point['run']}`" if point["run"] else "")
            + f": {quiet(point['what'])} Next: {quiet(point['next_step'])}"
            for point in answer["points"]
        ]
        rules = [
            f"`{rule['where']}`: {quiet(rule['change'])} "
            f"Because: {quiet(rule['because'])}"
            for rule in answer["rules"]
        ]
        goals = [
            f"`{goal['run']}`: {goal['reached']}. {quiet(goal['why'])}"
            for goal in answer["goals"]
        ]
        parts = {
            "What needs somebody": "\n".join(f"- {text}" for text in points),
            "Did the finished work reach its goal?": "\n".join(f"- {g}" for g in goals),
            "Proposed changes to our rules, for you to decide": "\n".join(
                f"{number}. {text}" for number, text in enumerate(rules, 1)
            ),
        }
        return "\n\n".join(
            f"### {name}\n\n{text}" for name, text in parts.items() if text
        )

    def notes(self, notes: Sequence[str]) -> str:
        """The targets, and what an agent chose because nobody had decided it."""
        found = sort_notes(notes)
        groups = {
            "Nobody decided these points yet, so please check them": found.others,
            "**Targets**, and how each is measured": found.targets,
        }
        parts = [f"{title}:\n{bullets(x)}" for title, x in groups.items() if x]
        if found.assumptions:
            # A long list of small rules is there for who wants it, and in nobody's way.
            parts.append(
                "<details><summary><b>Assumptions.</b> Nobody said these: "
                f"{len(found.assumptions)} small rules that the agents filled in"
                f"</summary>\n\n{bullets(found.assumptions)}\n\n</details>"
            )
        return "\n\n".join(parts)

    def decisions(self, notes: Sequence[str]) -> list[str]:
        """The few points that need a person, each with what else they can choose."""
        parts = []
        for number, one in enumerate(sort_notes(notes).decisions, 1):
            choices = [
                f"{x['choice']} ({x['means']})" if x["means"] else x["choice"]
                for x in one["choices"]
            ]
            parts.append(
                f"{number}. **{quiet(one['title'])}** Now: {quiet(one['now'])} "
                f"{quiet(one['why'])}\n"
                + "\n".join(f"   - {quiet(choice)}" for choice in choices)
            )
        if not parts:
            return []
        return [
            "**Your judgement is needed here.** The first choice is how it is now:",
            "\n".join(parts),
        ]

    def noted(self, notes: Sequence[str]) -> str:
        """What one step found, in short. The gate shows all of it."""
        found = sort_notes(notes)
        counts = {
            "decision": len(found.decisions),
            "target": len(found.targets),
            "assumption": len(found.assumptions),
        }
        said = [f"{n} {name}{'s' * (n > 1)}" for name, n in counts.items() if n]
        parts = [f"For you to check at the gate: {', '.join(said)}."] if said else []
        if found.others:
            parts.append(
                "Nobody decided these points yet, so please check them:\n"
                f"{bullets(found.others)}"
            )
        return "\n\n".join(parts)

    def left(self, left: Sequence[str], seen: Container[str] = ()) -> str:
        """Faults that stay in the app, and things that nobody checked.

        What a person knew at the last approval is folded away.
        """
        new = [one for one in left if one not in seen]
        before = [one for one in left if one in seen]
        title = "Known faults and gaps that are still there"
        parts = [f"{title}:\n{bullets(new)}"] if new else []
        if before:
            parts.append(
                f"<details><summary><b>{title}, from before the last approval:</b> "
                f"{len(before)}</summary>\n\n{bullets(before)}\n\n</details>"
            )
        return "\n\n".join(parts)

    def files(self, state: RunState, names: Iterable[str]) -> list[str]:
        """One line with links to these files, or nothing."""
        links = [self._file(state, name) for name in sorted(names) if not _shown(name)]
        return [f"Files: {', '.join(links)}"] if links else []

    def _release(self, state: RunState, name: str) -> str:
        """No agent has a login for a server, so the last part is a person's work."""
        plan = self._file(state, name)
        return f"Nothing is released by itself. A person carries out the plan: {plan}"

    def _prototype(self, state: RunState) -> str:
        """Pictures of all screens, for everyone who can see the repository."""
        # A prototype with a problem would have gone back to its builder.
        text = (
            "A browser opened every screen of the prototype at laptop and phone size, "
            "used its buttons, sign-ins and lists, and played the main paths without a "
            "problem.\n\n"
            f"To click through the prototype, open {self._file(state, PAGE)}, download "
            "it with the button at the top right, and open the downloaded file. If "
            f"only the screens should change, reply `/send-back {state.step.name} "
            "prototype-builder:` and what to change."
        )
        sheets = (f"{PICTURES}/overview-", f"{PICTURES}/phone-")
        names = [name for name in state.files if name.startswith(sheets)]
        if not names or not self.files_at:
            return text
        shots = []
        for name in names:
            address = f"{self.files_at}/{state.run_id}/{quote(name)}"
            image = f'<img src="{address}?raw=true" width="800">'
            shots.append(f'<a href="{address}">{image}</a>')
        return "\n\n".join([text, *shots])

    def _file(self, state: RunState, name: str) -> str:
        # Agents choose these names, so nothing in them may act as Markdown.
        safe = quote(name)
        if not self.files_at:
            return f"`{safe}`"
        return f"[{safe}]({self.files_at}/{state.run_id}/{safe})"

    def intake(
        self,
        form: Mapping[str, Any],
        route: Sequence[RouteStep],
        apps: Sequence[str] = (),
    ) -> str:
        """The filled-in intake form, as a small table."""
        touches = ", ".join(TOUCHES[item] for item in form["touches"])
        rows = {
            "Request": form["request"],
            "App": ", then ".join(apps) or form["app"] or "a new app",
            "Type": TYPES[form["type"]],
            "Size": "M" if apps and form["size"] == "S" else form["size"],
            "Why": form["reason"],
            "Touches": touches or "no login, payments or personal data",
            "Confidence": f"{form['confidence']:.0%}",
            "Route": self._path(route),
        }
        lines = [f"| {name} | {_cell(str(text))} |" for name, text in rows.items()]
        return "\n".join(["| Intake form | |", "| --- | --- |", *lines])

    def _path(self, route: Sequence[RouteStep]) -> str:
        """The steps by number, and for several apps, whose steps they are."""
        parts: list[str] = []
        app = None
        for step in route:
            if step.app and step.app != app:
                parts.append(f"{step.app}: {self._short(step)}")
            else:
                parts.append(self._short(step))
            app = step.app
        return " → ".join(parts)

    def _short(self, step: RouteStep) -> str:
        if step.kind == "gate":
            return step.name.replace("gate-", "Gate ")
        if step.kind == "each_task":
            inner = " → ".join(self._short(item) for item in step.steps)
            return f"for each task ({inner})"
        return str(self.factory.agents[step.name].number)


def _shown(name: str) -> bool:
    """Whether people see this file somewhere else, or have no use for it."""
    made = name.startswith((f"{PICTURES}/", f"{PARTS}/")) or name == REPORT
    return made or name.endswith(".patch")


def _cell(text: str) -> str:
    return quiet(text).replace("|", "\\|").replace("\n", " ")


def _first(text: str) -> str:
    return text[:1].upper() + text[1:]
