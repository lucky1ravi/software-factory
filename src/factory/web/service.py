"""What the screens ask for and what they may do, apart from how it travels."""

from __future__ import annotations

import base64
import re
from collections.abc import Callable, Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Any

import yaml

from factory import creating, design_set, papers, providers, several
from factory.config import App, Factory, Workflow
from factory.errors import ConfigError, NotAllowedError
from factory.flow import TASKS_FILE
from factory.limits import longest
from factory.new_app import slug_of
from factory.review import CHOICES
from factory.scores import score_cards
from factory.state import Clock, utc_now
from factory.uploads import BRANCH, Fetch, mark, pack
from factory.web import connect
from factory.web import modules as module_list
from factory.web import owners, releases, secrets_store, views
from factory.web.decide import (
    Decision,
    DecisionError,
    command_line,
    feedback_line,
    lesson_line,
    stop_all_line,
)
from factory.web.pages_fetch import fetch_page
from factory.web.reading import Reader, Run, Snapshot
from factory.web.remote import Comment, Remote, RemoteError
from factory.word import word_file

LABEL = "factory"
DAILY_LABEL = "factory-daily"
TICKET_LABEL = "operations"
OPERATE_WORKFLOW = "operate.yml"
STARTER_WORKFLOW = "starter-update.yml"
# The login that the factory's own messages come from.
FACTORY_LOGIN = "github-actions[bot]"
LARGEST_FILE = 2_000_000
KINDS = {
    "md": "markdown",
    "yaml": "text",
    "yml": "text",
    "json": "text",
    "txt": "text",
    "patch": "patch",
    "html": "page",
    "png": "image",
    "jpg": "image",
    "jpeg": "image",
    "gif": "image",
    "webp": "image",
}


class NotFound(Exception):
    """There is no such run or file."""


class Conflict(Exception):
    """The run has moved on, or the same decision is already on its way."""


@dataclass(frozen=True)
class Settings:
    """The factory's own settings, read from this copy of the repository."""

    factory: Factory
    workflow: Workflow
    apps: tuple[App, ...]
    # The build that is running, shown on the screen.
    version: str = ""
    # What a new product can be made from, see factory.starters.
    starters: tuple[Mapping[str, Any], ...] = ()


PROVIDER_TEST = "providers-test.yml"


def _together(*asks: Callable[[], Any]) -> list[Any]:
    """The answers to several questions to GitHub. Each takes about half a second,
    so they are asked side by side."""
    with ThreadPoolExecutor(len(asks)) as pool:
        return list(pool.map(lambda ask: ask(), asks))


class Service:
    """Reads the runs and sends decisions, for one person."""

    def __init__(
        self,
        remote: Remote,
        reader: Reader,
        settings: Settings,
        clock: Clock = utc_now,
        fetch: Fetch | None = fetch_page,
    ) -> None:
        # Reads the pages behind a request's links.
        self.fetch = fetch
        self.remote = remote
        self.reader = reader
        self.settings = settings
        self.clock = clock
        # Where a provider's login is saved. None where this computer can't do it.
        self.secrets: secrets_store.Secrets | None = secrets_store.find(
            getattr(remote, "repo", "")
        )

    def me(self) -> views.Person:
        return views.person(self.remote.viewer(), self.settings.workflow)

    def home(self) -> dict[str, Any]:
        """Everything for the first screen."""
        snapshot, issues, busy, private = _together(
            self.reader.snapshot,
            partial(self.remote.issues, LABEL),
            self.remote.busy_issues,
            self.remote.private,
        )
        factory, workflow = self.settings.factory, self.settings.workflow
        with_run = {run.issue for run in snapshot.runs}
        starting = [
            {"issue": issue.number, "title": issue.title, "since": issue.created_at}
            for issue in issues
            if issue.number not in with_run
        ]
        runs = [views.summary(run, factory) for run in snapshot.runs]
        return {
            "me": self.me(),
            # Not every run ever made: the lists ask for those a page at a time.
            "runs": views.latest_first(views.current(runs)),
            "counts": {
                state: sum(views.state_of(run) == state for run in runs)
                for state in views.STATES
            },
            "spent_usd": round(sum(run.spent_usd for run in runs), 2),
            "starting": starting,
            "busy": sorted(busy),
            "stopped_by": snapshot.stopped_by,
            "stopped_why": snapshot.stopped_why,
            "today_usd": round(views.today_usd(snapshot, workflow, self.clock()), 2),
            "day_usd": workflow.limits.day_usd,
            "public": not private,
            "warn_at": workflow.limits.warn_at,
            "months": views.usd_by_month(snapshot, workflow),
            "damaged": snapshot.damaged,
        }

    def _summaries(self) -> list[views.Summary]:
        factory = self.settings.factory
        runs = self.reader.snapshot().runs
        return [views.summary(run, factory) for run in runs]

    def runs_page(self, mine: bool = False, **wanted: Any) -> dict[str, Any]:
        """One page of all runs, searched, filtered and sorted."""
        if mine:
            found = self._owners()
            wanted["among"] = frozenset(found.of(self.remote.viewer()))
        return views.page_of_runs(self._summaries(), **wanted)

    def _owners(self) -> owners.Owners:
        sha = self.remote.tree(owners.OWNERS_BRANCH).get(owners.OWNERS_FILE)
        if not sha:
            return owners.Owners()
        try:
            return owners.read_owners(self.reader.blob(sha))
        except owners.OwnersError as error:
            raise Conflict(str(error)) from error

    def ownership(self) -> dict[str, Any]:
        """The teams, who looks after what, and which products are the viewer's."""
        found = self._owners()
        return {
            "teams": [
                {"name": name, "members": found.teams[name]}
                for name in sorted(found.teams, key=str.casefold)
            ],
            "products": found.products,
            "mine": found.of(self.remote.viewer()),
            "editable": self.me().approver,
            "public": not self.remote.private(),
        }

    def set_owner(self, product: str, owner: str, team: str) -> None:
        self._save_owners(
            lambda found: found.set_product(product, owner, team),
            f"Who looks after {product}",
        )

    def set_team(self, name: str, members: list[str]) -> None:
        self._save_owners(
            lambda found: found.set_team(name, members), f"Team {name.strip()}"
        )

    def remove_team(self, name: str) -> None:
        self._save_owners(lambda found: found.remove_team(name), f"No team {name}")

    def _save_owners(
        self, change: Callable[[owners.Owners], None], message: str
    ) -> None:
        if not self.me().approver:
            raise DecisionError("Only an approver can change owners and teams.")
        found = self._owners()
        try:
            change(found)
        except owners.OwnersError as error:
            raise DecisionError(str(error)) from error
        self.remote.put_files(
            owners.OWNERS_BRANCH, {owners.OWNERS_FILE: found.to_json()}, message
        )

    def products(self) -> list[dict[str, Any]]:
        """One line for each app that has had a run."""
        return views.products(self._summaries())

    def modules(self) -> list[dict[str, Any]]:
        """The modules of each planned product, and where each one is."""
        snapshot = self.reader.snapshot()
        with_run = {run.issue for run in snapshot.runs}
        starting = [
            issue.title
            for issue in self.remote.issues(LABEL)
            if issue.number not in with_run
        ]
        known = {app["name"] for app in self.apps()}
        return [
            {**asdict(product), "app_exists": product.app in known}
            for product in module_list.products(
                snapshot, self.reader, self.settings.factory, starting
            )
        ]

    def run(self, run_id: str) -> dict[str, Any]:
        """One run with its messages."""
        snapshot = self.reader.snapshot()
        run = self._run(snapshot, run_id)
        tasks = tuple(
            task
            for app, name in views.task_files(run.state, TASKS_FILE)
            if (sha := run.files.get(name))
            for task in views.task_names(self.reader.blob(sha).decode(), app)
        )
        # A file that isn't text shows the run as if it weren't there.
        texts = {
            name: self.reader.blob(sha).decode(errors="replace")
            for name in views.list_files(run.state)
            if (sha := run.files.get(name))
        }
        detail = views.detail(
            run,
            self.settings.factory,
            self.settings.workflow,
            self.me(),
            tasks,
            texts,
            tuple(a.name for a in self.settings.apps),
        )
        if detail.actions.create_app and (sha := run.files.get("00-request.md")):
            asked = creating.in_request(self.reader.blob(sha).decode())
            detail = replace(detail, new_app=asked)
        messages, busy = [], False
        plain = views.for_people(texts)
        typed = views.for_people(texts, typed=True)

        def shown(comment: Comment) -> str:
            # The factory repeats what the agents wrote for each other, and so does
            # a message that the review put together.
            ours = comment.by == FACTORY_LOGIN or CHOICES in comment.body
            return plain(comment.body) if ours else typed(comment.body)

        if run.issue is not None:
            comments, working = _together(
                partial(self.remote.comments, run.issue), self.remote.busy_issues
            )
            messages = [
                {
                    "id": c.id,
                    "by": c.by,
                    "factory": c.by == FACTORY_LOGIN,
                    "at": c.at,
                    "body": shown(c),
                }
                for c in comments
            ]
            busy = run.issue in working
        return {
            "detail": detail,
            "messages": messages,
            "busy": busy,
            # A command on an issue always reaches the newest run of that issue.
            "current": self._is_current(snapshot, run),
        }

    def file(self, run_id: str, name: str) -> dict[str, Any]:
        """The content of one file of a run."""
        run = self._run(self.reader.snapshot(), run_id)
        # Only names that are in the run's folder, so no other path can be asked for.
        sha = run.files.get(name)
        if sha is None:
            raise NotFound("This run has no such file.")
        data = self.reader.blob(sha)
        if len(data) > LARGEST_FILE:
            raise NotFound("This file is too large to show.")
        ending = name.rsplit(".", 1)[-1]
        kind = KINDS.get(ending, "text")
        if kind == "image":
            form = "jpeg" if ending == "jpg" else ending
            content = f"data:image/{form};base64,{base64.b64encode(data).decode()}"
        elif ending == "pdf":
            content = "This is a PDF. Open it in the run's folder on GitHub."
        else:
            content = data.decode("utf-8", "replace")
        found = {"name": name, "kind": kind, "content": content}
        if kind != "markdown":
            return found
        # What a printed copy says about itself, as the Word file does.
        control = views.document_control(run.state, self.settings.factory, name)
        # A drawing is shown as a picture, as in the Word file, and not as its text.
        text, pictures = design_set.on_a_screen(content)
        return {**found, "content": text, "pictures": pictures, "control": control}

    def word(self, run_id: str, name: str) -> tuple[str, bytes]:
        """One document of a run as a Word file. Returns its file name too."""
        run = self._run(self.reader.snapshot(), run_id)
        sha = run.files.get(name)
        if sha is None or not name.endswith(".md"):
            raise NotFound("This run has no such document.")
        data = self.reader.blob(sha)
        if len(data) > LARGEST_FILE:
            raise NotFound("This file is too large to show.")
        formal = next((one for one in papers.standard() if one.file == name), None)
        if formal:
            paper = design_set.design_paper(self._material(run), formal)
            return paper.file, paper.data
        title = next(
            (d.title for d in views.documents(run) if d.name == name), Path(name).stem
        )
        text = data.decode("utf-8", "replace")
        # The title stands above the table, so the text doesn't repeat it.
        text = re.sub(r"\A\s*# .*\n", "", text)
        control = views.document_control(run.state, self.settings.factory, name)
        file = re.sub(r"[^\w .-]+", "-", f"{run_id} {title}").strip("- ")
        return f"{file}.docx", word_file(title, control, text)

    def design_documents(self, run_id: str) -> tuple[str, bytes]:
        """All design documents of a run as Word files, in one package."""
        run = self._run(self.reader.snapshot(), run_id)
        if not any(name in run.files for name in papers.files()):
            raise NotFound("This run has no design documents.")
        material = self._material(run)
        found = design_set.design_set(material)
        file = re.sub(r"[^\w .-]+", "-", f"{material.product} - Design documents")
        return f"{file.strip('- ')}.zip", design_set.as_package(found)

    def _material(self, run: Run) -> design_set.Material:
        """What the documents are made of. The files come together, and only once."""
        needed = [
            sha
            for name, sha in run.files.items()
            if name.endswith((".md", "pages.json")) or "/pictures/" in name
        ]
        self.reader.fetch(needed)
        titles = {n: spec.title for n, spec in self.settings.factory.agents.items()}
        return design_set.Material(run.state, _Files(self.reader, run.files), titles)

    def page(self, run_id: str, name: str) -> str:
        """A page that an agent made, to click through."""
        found = self.file(run_id, name)
        if found["kind"] != "page":
            raise NotFound("That file isn't a page.")
        return str(found["content"])

    def decide(self, run_id: str, decision: Decision, seen: str) -> str:
        """Send one decision about one run."""
        snapshot = self.reader.snapshot(fresh=True)
        run = self._run(snapshot, run_id)
        if run.issue is None or not self._is_current(snapshot, run):
            raise Conflict("This issue has a newer run, so this one takes no orders.")
        # Stopping is always right. Everything else counts for what you saw.
        if decision.command != "stop" and seen != views.seen(run.state):
            raise Conflict("The run has moved on. Look again before you decide.")
        line = command_line(decision)
        self._refuse_twice(run, line)
        self.remote.add_comment(run.issue, line)
        return line

    def lessons(self) -> list[dict[str, Any]]:
        return views.lesson_list(self.reader.snapshot().lessons, self.settings.factory)

    def known_mistakes(self) -> list[dict[str, Any]]:
        off = self.reader.snapshot().known_off
        return views.known_list(self.settings.factory, off)

    def switch_known(self, number: str, on: bool) -> None:
        """Switch one known mistake, with a command on the newest run's issue."""
        if not self.me().approver:
            raise DecisionError("Only an approver can switch a known mistake.")
        if number not in {one.id for one in self.settings.factory.known}:
            raise NotFound("There is no such known mistake.")
        snapshot = self.reader.snapshot(fresh=True)
        word = "on" if on else "off"
        if (number not in snapshot.known_off) == on:
            raise Conflict(f"{number} is {word} already.")
        issue = next((r.issue for r in snapshot.runs if r.issue is not None), None)
        if issue is None:
            raise Conflict("There is no run yet. Send a first request, then switch it.")
        line = f"/known {word} {number}"
        about = [
            c.body.strip()
            for c in self.remote.comments(issue)
            if c.body.split()[:1] == ["/known"] and c.body.split()[2:3] == [number]
        ]
        if about[-1:] == [line]:
            raise Conflict("You've sent this already. The factory is on it.")
        self.remote.add_comment(issue, line)

    def decide_lesson(
        self,
        lesson_id: str,
        approve: bool,
        text: str,
        everywhere: bool,
        never: str = "",
        always: str = "",
        same_as: str = "",
    ) -> None:
        """Approve or reject one lesson, on the issue of the run that taught it."""
        if not self.me().approver:
            raise DecisionError("Only an approver can decide about a lesson.")
        snapshot = self.reader.snapshot(fresh=True)
        lesson = next((x for x in snapshot.lessons if x.id == lesson_id), None)
        if lesson is None:
            raise NotFound("There is no such lesson.")
        run = self._run(snapshot, lesson.run_id)
        if run.issue is None:
            raise Conflict("This lesson's run has no issue to write on.")
        line = lesson_line(lesson.id, approve, text, everywhere, never, always, same_as)
        about = [
            c.body.strip()
            for c in self.remote.comments(run.issue)
            if c.body.split()[:1] == ["/lesson"] and lesson.id in c.body.split()[2:3]
        ]
        if about[-1:] == [line]:
            raise Conflict("You've sent this already. The factory is on it.")
        self.remote.add_comment(run.issue, line)

    def feedback(self, run_id: str, good: bool, agent: str, text: str) -> None:
        """Praise or fault one agent's work in a run."""
        snapshot = self.reader.snapshot(fresh=True)
        run = self._run(snapshot, run_id)
        if run.issue is None or not self._is_current(snapshot, run):
            raise Conflict("This issue has a newer run, so this one takes no orders.")
        if agent not in {a.agent for a in run.state.attempts}:
            raise DecisionError("That agent hasn't worked on this run.")
        line = feedback_line(good, agent, text)
        if any(c.body.strip() == line for c in self.remote.comments(run.issue)):
            raise Conflict("You've sent this already.")
        self.remote.add_comment(run.issue, line)

    def stop_all(self, reason: str) -> None:
        self._order_all(stop_all_line(reason))

    def resume_all(self) -> None:
        self._order_all("/resume all")

    def request(
        self,
        title: str,
        want: str,
        app: str,
        when: str,
        files: Sequence[tuple[str, bytes]] = (),
        links: Sequence[str] = (),
        plan_first: bool = False,
        new_app: tuple[str, str] | None = None,
        apps: Sequence[str] = (),
    ) -> int:
        """Open a new request, in the same shape as GitHub's form."""
        title, want = title.strip(), want.strip()
        if not title or not want:
            raise DecisionError("Give it a short title, and say what you want.")
        if apps:
            app = self._several(apps)
        if app and app not in {a["name"] for a in self.apps()}:
            raise DecisionError("The settings don't know that app.")
        wanted = self._wanted(app, new_app)
        answers = {
            "What do you want?": want,
            "Which app is it about?": app,
            "When do you need it?": when.strip(),
        }
        body = "\n\n".join(
            f"### {question}\n\n{answer or '_No response_'}"
            for question, answer in answers.items()
        )
        if wanted:
            body += (
                f"\n\n### {creating.NAME_QUESTION}\n\n{wanted.name}"
                f"\n\n### {creating.KIND_QUESTION}\n\n{creating.KINDS[wanted.kind]}"
            )
        if apps:
            body += f"\n\n### {several.QUESTION}\n\n{', '.join(apps)}"
        if plan_first:
            body += "\n\n### Plan first\n\nyes"
        if files or any(link.strip() for link in links):
            body += f"\n\n### Files and links\n\n{self._keep_upload(files, links)}"
        number = self.remote.open_issue(title[:200], body)
        # The label comes second, because adding it is what starts the factory.
        self.remote.add_label(number, LABEL)
        return number

    def _several(self, names: Sequence[str]) -> str:
        """Check a request for several apps. Returns the first, which is named first."""
        with_code = {a["name"] for a in self.apps() if a["has_code"]}
        if len(set(names)) != len(names) or len(names) < 2:
            raise DecisionError("Choose at least two different apps.")
        missing = [name for name in names if name not in with_code]
        if missing:
            raise DecisionError(
                f"The factory has no code settings for: {', '.join(missing)}."
            )
        return names[0]

    def _wanted(
        self, app: str, new_app: tuple[str, str] | None
    ) -> creating.Wanted | None:
        """The new app that the form asks for: its kind and its name."""
        if app or new_app is None:
            return None
        try:
            wanted = creating.wanted(*new_app)
        except NotAllowedError as error:
            raise DecisionError(str(error)) from error
        taken = {slug_of(a["name"]) for a in self.apps()}
        if slug_of(wanted.name) in taken:
            raise DecisionError(f"There is an app named {wanted.name} already.")
        return wanted

    def _keep_upload(
        self, files: Sequence[tuple[str, bytes]], links: Sequence[str]
    ) -> str:
        """Put what a person attached on its branch. Returns how a request names it."""
        try:
            upload, kept = pack(files, links, self.fetch)
            self.remote.put_files(
                BRANCH,
                {f"{upload}/{name}": data for name, data in kept.items()},
                f"What came with a request ({upload[:8]})",
            )
        except NotAllowedError as error:
            raise DecisionError(str(error)) from error
        except RemoteError as error:
            if error.status not in (403, 404):
                raise
            raise DecisionError(
                "Attaching needs a key with Contents 'Read and write'. Make a new "
                "one, or send the request without files."
            ) from error
        return mark(upload)

    def provider_settings(self) -> dict[str, Any]:
        """Everything for the Settings screen."""
        choice = self._provider_choice()
        saved: set[str] | None = None
        if self.secrets and self.me().approver:
            try:
                saved = self.secrets.names()
            except DecisionError:
                saved = None
        repo_url = self.remote.compare_url("x").split("/compare/")[0]
        runs = self.remote.app_runs(self._own_repo(), PROVIDER_TEST) or []
        factory = self.settings.factory
        chosen = choice.models
        return {
            "active": choice.active,
            "may": self.me().approver,
            "can_save_logins": saved is not None,
            "secrets_page": f"{repo_url}/settings/secrets/actions",
            "providers": [
                {
                    "id": one.id,
                    "name": one.name,
                    "about": one.about,
                    "settings": [
                        {**asdict(setting), "value": choice.of(one.id)[setting.name]}
                        for setting in one.settings
                    ],
                    "logins": [
                        {
                            **asdict(login),
                            "saved": None if saved is None else login.name in saved,
                        }
                        for login in one.logins
                    ],
                    "models": [asdict(model) for model in one.models],
                    "test": next(
                        (
                            {"conclusion": run.conclusion, "at": run.at}
                            for run in runs
                            if run.title == f"Test {one.id}"
                        ),
                        None,
                    ),
                }
                for one in providers.PROVIDERS.values()
            ],
            "agents": [
                {
                    "name": name,
                    "title": spec.title,
                    "usual": spec.model,
                    "model": chosen.get(name, spec.model),
                }
                for name, spec in sorted(
                    factory.agents.items(), key=lambda item: item[1].number
                )
            ],
        }

    def save_login(self, provider: str, name: str, value: str) -> None:
        self._may_set_up()
        one = providers.PROVIDERS.get(provider)
        if not one or name not in {login.name for login in one.logins}:
            raise DecisionError("The provider takes no such login.")
        if not value.strip():
            raise DecisionError("The login is empty.")
        if not self.secrets:
            raise DecisionError(
                "This computer can't save it. Add it on GitHub's secrets page."
            )
        self.secrets.save(name, value.strip())

    def save_provider(self, active: str, models: dict[str, str]) -> None:
        self._may_set_up()
        agents = self.settings.factory.agents
        if unknown := sorted(set(models) - set(agents)):
            raise DecisionError(f"There is no agent {unknown[0]!r}.")
        if problem := providers.problem_with(active, models):
            raise DecisionError(problem)
        choice = self._provider_choice()
        if active != choice.active:
            self._must_have_login(providers.PROVIDERS[active])
        own = {n: m for n, m in models.items() if m != agents[n].model}
        self._write_choice(
            providers.Choice(active, own, choice.settings),
            "Choose the AI provider and models",
        )

    def save_provider_settings(self, provider: str, values: dict[str, str]) -> None:
        self._may_set_up()
        values = {name: value.strip() for name, value in values.items()}
        if problem := providers.problem_with_settings(provider, values):
            raise DecisionError(problem)
        choice = self._provider_choice()
        usual = {s.name: s.default for s in providers.PROVIDERS[provider].settings}
        own = {name: value for name, value in values.items() if value != usual[name]}
        settings = {k: v for k, v in choice.settings.items() if k != provider}
        if own:
            settings[provider] = own
        self._write_choice(
            providers.Choice(choice.active, choice.models, settings),
            f"Change the settings of {providers.PROVIDERS[provider].name}",
        )

    def _must_have_login(self, one: providers.Provider) -> None:
        """Refuses a switch to a provider that is known to have no login."""
        if not self.secrets:
            return
        if not self.secrets.names() & {login.name for login in one.logins}:
            raise DecisionError(f"Save a login for {one.name} first.")

    def _write_choice(self, choice: providers.Choice, message: str) -> None:
        try:
            self.remote.put_files(
                self.remote.default_branch(),
                {providers.SETTINGS: providers.written(choice).encode()},
                message,
            )
        except RemoteError as error:
            if error.status not in (403, 404, 422):
                raise
            raise DecisionError(
                "GitHub refused the change. It needs a key with Contents "
                "'Read and write'."
            ) from error

    def test_provider(self, provider: str) -> None:
        self._may_set_up()
        if provider not in providers.PROVIDERS:
            raise DecisionError(f"There is no provider {provider!r}.")
        try:
            self.remote.start_workflow(PROVIDER_TEST, {"provider": provider})
        except RemoteError as error:
            if error.status not in (403, 404):
                raise
            raise DecisionError(
                "The test can't be started. It needs a key with Actions "
                "'Read and write'."
            ) from error

    def _may_set_up(self) -> None:
        if not self.me().approver:
            raise DecisionError("Only an approver can set up AI providers.")

    def _own_repo(self) -> str:
        url = self.remote.compare_url("x").split("/compare/")[0]
        return url.removeprefix("https://github.com/")

    def _provider_choice(self) -> providers.Choice:
        """As it is on GitHub, since that is what the next step reads."""
        listed = self.remote.tree(self.remote.default_branch())
        sha = listed.get(providers.SETTINGS)
        if not sha:
            return providers.Choice()
        try:
            return providers.parse(self.reader.blob(sha).decode("utf-8", "replace"))
        except ConfigError as error:
            raise DecisionError(str(error)) from error

    def connect_options(self) -> dict[str, Any]:
        """What the form for connecting an app needs."""
        return {
            "rules": connect.rule_choices(self.settings.factory.home),
            "private": self.remote.private(),
            "may": self.me().approver,
        }

    def connect_app(self, app: connect.Connection) -> str:
        """Put an app on a branch of its own. Returns where to read and merge it."""
        if not self.me().approver:
            raise DecisionError("Only an approver can connect an app.")
        if app.client.strip() and not self.remote.private():
            raise DecisionError(
                "The factory's repository is public, so a client's app can't be "
                "written into it. Make the repository private first."
            )
        base = self.remote.default_branch()
        listed = self.remote.tree(base).get(connect.APPS_PATH)
        if listed is None:
            raise Conflict("The list of apps can't be read from GitHub.")
        files = connect.changes(
            self.settings.factory.home, self.remote.blob(listed).decode(), app
        )
        branch = f"connect/{app.slug}"
        if self.remote.tree(branch):
            raise Conflict(
                "A change for this app waits already: "
                f"{self.remote.compare_url(branch)}"
            )
        try:
            self.remote.put_files(
                branch, files, f"Connect the app {app.name.strip()}", start=base
            )
        except RemoteError as error:
            if error.status not in (403, 404):
                raise
            raise DecisionError(
                "Connecting an app needs a key with Contents 'Read and write'."
            ) from error
        return self.remote.compare_url(branch)

    def apps(self) -> list[dict[str, Any]]:
        """The apps of this copy, and those that GitHub has and this copy doesn't yet.

        The factory adds a new product's app on GitHub, so it shows here before the
        copy on your computer is brought up to date.
        """
        known = {
            a.name: {
                "name": a.name,
                "about": a.about,
                "has_code": a.code is not None,
                "starter": a.starter is not None,
            }
            for a in self.settings.apps
        }
        for entry in self._listed_apps():
            name, about = str(entry["name"]), str(entry.get("about", ""))
            known.setdefault(
                name,
                {
                    "name": name,
                    "about": about,
                    "has_code": "code" in entry,
                    "starter": "starter" in entry,
                },
            )
        return list(known.values())

    def starters(self) -> list[dict[str, Any]]:
        """What a new product can be made from, and which products were."""
        made = {a.name: a.starter for a in self.settings.apps}
        for entry in self._listed_apps():
            made.setdefault(str(entry["name"]), entry.get("starter"))
        # Only these are named in an app's settings, so only these can be counted.
        named = {"web", "page", "android"}
        return [
            {
                **one,
                "products": (
                    [name for name, starter in made.items() if starter == one["id"]]
                    if one["id"] in named
                    else None
                ),
            }
            for one in self.settings.starters
        ]

    def _listed_apps(self) -> list[dict[str, Any]]:
        """The list of apps on GitHub. Empty when it can't be read."""
        try:
            files = self.remote.tree(self.remote.default_branch())
            sha = files.get(connect.APPS_PATH)
            listed = yaml.safe_load(self.remote.blob(sha))["apps"] if sha else []
            return [e for e in listed if isinstance(e, dict) and "name" in e]
        except (RemoteError, yaml.YAMLError, KeyError, TypeError):
            return []

    def releases(self) -> list[dict[str, Any]]:
        """What each app runs where. An app with no release workflow is left out."""
        found: list[dict[str, Any]] = []
        for name, repo in self._app_repos().items():
            try:
                runs = self.remote.app_runs(repo, releases.RELEASE_WORKFLOW)
                if runs is None:
                    continue
                signed = self.remote.app_runs(repo, releases.UAT_WORKFLOW) or []
            except RemoteError:
                found.append({"name": name, "readable": False})
                continue
            found.append(
                {"name": name, "readable": True, **releases.released(runs, signed)}
            )
        return found

    def _app_repos(self) -> dict[str, str]:
        """The repository of each app that has code, by the app's name."""
        repos = {
            a.name: a.repo for a in self.settings.apps if a.code is not None and a.repo
        }
        for entry in self._listed_apps():
            if "code" in entry and entry.get("repo"):
                repos.setdefault(str(entry["name"]), str(entry["repo"]))
        return repos

    def release_history(self, name: str) -> dict[str, Any]:
        """Every release of one app that GitHub still has a record of."""
        found: dict[str, Any] = {
            "readable": True,
            "releasable": False,
            "unknown": False,
            "more": False,
            "repo": "",
            "rows": [],
        }
        repo = self._app_repos().get(name)
        if not repo:
            return found
        most = releases.HISTORY_MOST
        try:
            runs = self.remote.app_runs(repo, releases.RELEASE_WORKFLOW, most)
            if runs is None:
                return found
            signed = self.remote.app_runs(repo, releases.UAT_WORKFLOW, most) or []
        except RemoteError:
            return {**found, "readable": False}
        rows = releases.history(runs, signed)
        return {
            **found,
            "releasable": True,
            "unknown": bool(runs) and not rows,
            "more": len(runs) >= most,
            "repo": repo,
            "rows": rows,
        }

    def factory_settings(self) -> dict[str, Any]:
        """The agents, gates and limits, to read. Changing them is a code change."""
        factory, workflow = self.settings.factory, self.settings.workflow
        most_usd = max(limit.usd for limit in workflow.limits.runs.values())
        agents = sorted(factory.agents.values(), key=lambda a: a.number)
        scores = score_cards(run.state for run in self.reader.snapshot().runs)
        return {
            "version": self.settings.version,
            "agents": [
                {
                    "score": asdict(scores[a.name]) if a.name in scores else None,
                    "number": a.number,
                    "title": a.title,
                    "model": a.model,
                    # No limit of its own: the money of a whole run, and all the time
                    # that GitHub gives a job.
                    "usd": most_usd,
                    "minutes": longest(a) // 60,
                }
                for a in agents
            ],
            "gates": [
                {"name": name, "title": gate.title}
                for name, gate in workflow.gates.items()
            ],
            "approvers": list(workflow.approvers),
            "backup": list(workflow.backup),
            "day_usd": workflow.limits.day_usd,
            "runs": {
                size: {"usd": limit.usd, "hours": limit.hours}
                for size, limit in workflow.limits.runs.items()
            },
        }

    def estimate(self) -> list[dict[str, Any]]:
        """What a new request may cost and take, from the runs that finished."""
        return views.estimate(self.reader.snapshot(), self.settings.workflow)

    def reports(self) -> list[dict[str, Any]]:
        """The messages of the factory's daily work, newest first."""
        found: list[Comment] = []
        for issue in self.remote.issues(DAILY_LABEL):
            found += self.remote.comments(issue.number)
        found.sort(key=lambda c: c.at, reverse=True)
        return [{"id": c.id, "at": c.at, "body": c.body} for c in found[:20]]

    def tickets(self) -> list[dict[str, Any]]:
        return [
            {
                "issue": i.number,
                "title": i.title,
                "body": i.body,
                "at": i.created_at,
                "taken": LABEL in i.labels,
            }
            for i in self.remote.issues(TICKET_LABEL)
        ]

    def work_on(self, issue: int) -> None:
        """Let the factory fix a ticket."""
        if issue not in {i.number for i in self.remote.issues(TICKET_LABEL)}:
            raise NotFound("There is no open ticket with this number.")
        self.remote.add_label(issue, LABEL)

    def alerts(self, app: str, signals: str) -> None:
        """Ask agent 13 to look at the signals of a running app."""
        if app not in {a.name for a in self.settings.apps}:
            raise DecisionError("The settings don't know that app.")
        if not signals.strip():
            raise DecisionError("Paste the alerts or messages first.")
        self.remote.start_workflow(OPERATE_WORKFLOW, {"app": app, "signals": signals})

    def starter_update(self, app: str) -> None:
        """Ask for the starter's later fixes, as a pull request in the app."""
        if not self.me().approver:
            raise DecisionError("Only an approver can ask for starter fixes.")
        if not any(a["name"] == app and a["starter"] for a in self.apps()):
            raise DecisionError("That app wasn't made from a starter.")
        self.remote.start_workflow(STARTER_WORKFLOW, {"app": app})

    def _order_all(self, line: str) -> None:
        if not self.me().approver:
            raise DecisionError("Only an approver can stop or restart everything.")
        snapshot = self.reader.snapshot(fresh=True)
        issue = next((r.issue for r in snapshot.runs if r.issue is not None), None)
        if issue is None:
            raise Conflict("There is no run yet, so there is nothing to stop.")
        self.remote.add_comment(issue, line)

    def _refuse_twice(self, run: Run, line: str) -> None:
        """A second press must not send the same order again.

        Once the factory has answered and the run still waits, the order was refused, or
        it wasn't enough. Then it can be sent again.
        """
        state = run.state
        since = state.waiting.since if state.waiting else ""
        since = since or (state.log[-1].at if state.log else state.started_at)
        start = datetime.fromisoformat(since)
        viewer = self.remote.viewer()
        under_way = False
        for comment in self.remote.comments(run.issue or 0):
            if comment.by == FACTORY_LOGIN:
                under_way = False
            elif comment.by == viewer and _order(comment.body) == _order(line):
                under_way = datetime.fromisoformat(comment.at) >= start
        if under_way:
            raise Conflict("You've sent this already. The factory is on it.")

    @staticmethod
    def _run(snapshot: Snapshot, run_id: str) -> Run:
        run = snapshot.run(run_id)
        if run is None:
            raise NotFound("There is no such run.")
        return run

    @staticmethod
    def _is_current(snapshot: Snapshot, run: Run) -> bool:
        newest = next((r for r in snapshot.runs if r.issue == run.issue), run)
        return newest.state.run_id == run.state.run_id


class _Files(Mapping[str, bytes]):
    """The files of a run by name. Each is read when somebody looks at it."""

    def __init__(self, reader: Reader, files: Mapping[str, str]) -> None:
        self._reader = reader
        self._files = files

    def __getitem__(self, name: str) -> bytes:
        return self._reader.blob(self._files[name])

    def __contains__(self, name: object) -> bool:
        return name in self._files

    def __iter__(self) -> Iterator[str]:
        return iter(self._files)

    def __len__(self) -> int:
        return len(self._files)


def _order(line: str) -> str:
    """What a command does. An approval may also hold what was chosen in a review."""
    words = line.split()
    return " ".join(words[:2] if words[:1] == ["/approve"] else [line.strip()])


ServiceMaker = Callable[[str], Service]
