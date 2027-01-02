"""The `factory` command, for people and for GitHub Actions."""

from __future__ import annotations

import argparse
import json
import logging
import math
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path

import yaml

from factory import creating, database, design_set, health, journey, providers, several
from factory import starter_update as starter_update_files
from factory import together as together_files
from factory import watch
from factory.agent_tests import (
    CaseSet,
    Report,
    instructions_changed,
    load_cases,
    run_cases,
    score,
)
from factory.claude import Question, current_environment
from factory.commands import HELP, carry_out, read_command
from factory.config import (
    MODELS,
    App,
    Factory,
    load_apps,
    load_factory,
    load_workflow,
    read_json,
)
from factory.desk import Desk, connect
from factory.engine import Planned
from factory.errors import ConfigError, FactoryError, NotAllowedError, RecordError
from factory.github import Arrival, GoOn, NewRequest, PersonCommand, prefix, read_event
from factory.known_apps import EmptyApp, NewApp, Workshop, load_known_app
from factory.lesson_tests import (
    keep_outcomes,
    read_outcomes,
    try_lessons,
    write_outcomes,
)
from factory.lessons import LessonBook
from factory.limits import CODE_MINUTES, SPARE_MINUTES
from factory.look import PARTS, dress, look_of
from factory.messages import APP_TESTS
from factory.new_app import KITS, copy_kit, first_map, new_app, trial_app
from factory.notice import teams_message
from factory.overview import DAY, OVERVIEW, WEEK, finished_work, happened, overview
from factory.packages import listed, maven_projects
from factory.pages import (
    LOOK_MINUTES,
    has_drawings,
    open_in_browser,
    photograph,
    was_changed,
)
from factory.pending import code_order
from factory.records import Records
from factory.scan import SETTINGS, Scan, Scans, load_settings, report, scan
from factory.state import utc_now
from factory.stepfolder import AgentResult, StepFolder
from factory.uploads import sources, upload_of
from factory.workbench import (
    improve,
    java_packages,
    lay_out,
    looks_again,
    run_agent,
    try_out,
)
from factory.workers import out_of_date, worker_files
from factory.written_tests import Bench, WrittenReport, score_written

log = logging.getLogger("factory")
# What the app of a case is called that begins with a starter.
TRIAL_NAME = "Club things"
NO_CODE = (
    "The app's repository can't be read. The factory needs a GitHub token for it, "
    "saved in this repository's Actions secrets as APPS_TOKEN."
)


def scan_folder(options: argparse.Namespace) -> None:
    """Run the security checks on a folder. It fails on a serious finding."""
    settings = load_settings(options.home, utc_now().date(), options.app)
    if settings is None:
        raise ConfigError(f"There is no {SETTINGS} in {options.home}")
    folder = options.folder.resolve()
    skipped = []
    if maven_projects(folder):
        skipped.append("Java packages are listed only when an app's change is tested.")
    found = scan(folder, settings, skipped=skipped)
    # Everything counts here, but the packages aren't news.
    scans = Scans(Scan(packages=found.packages), found, settings.accepted)
    log.info("%s", report(scans))
    serious = sum(problem.serious for problem in scans.new)
    if serious:
        raise FactoryError(f"{serious} serious security findings")


def start_app(options: argparse.Namespace) -> None:
    """Start a new product from the starter kit."""
    target = options.to.resolve()
    new_app(
        options.home,
        options.name,
        options.repo,
        options.about,
        target,
        options.pack,
        options.kit,
    )
    log.info(
        "%s is in %s. Now:\n"
        "1. Make the empty repository %s on GitHub: public, or private for client "
        "work.\n"
        "2. In %s: git init -b main, git add ., git commit, git push to it.\n"
        "3. Give the factory's APPS_TOKEN access to that repository.\n"
        "4. Commit the changes in .factory/ of the factory, and merge them.",
        options.name,
        target,
        options.repo,
        target,
    )


def load_database(options: argparse.Namespace) -> None:
    """Copy the records into the PostgreSQL that DATABASE_URL names."""
    address = os.environ.get("DATABASE_URL")
    if not address:
        raise ConfigError(
            "Set DATABASE_URL, such as postgresql://user:password@localhost/factory"
        )
    try:
        import psycopg  # Only needed here, so the factory runs without it.
    except ImportError as error:
        raise ConfigError(
            "Install the extra first: pip install psycopg[binary]"
        ) from error
    records = Records(options.records)
    runs, lessons = records.all(), LessonBook(records.root).all()
    try:
        with psycopg.connect(address) as connection:
            database.load(connection, runs, lessons)
    except psycopg.Error as error:
        raise FactoryError(f"The database said no: {error}") from error
    log.info("Copied %s runs and %s lessons.", len(runs), len(lessons))


def watch_apps(options: argparse.Namespace) -> None:
    """List the apps whose packages are watched: name, repository and branch."""
    for app in load_apps(load_factory(options.home), options.settings / "apps.yaml"):
        if app.code and app.repo:
            log.info("%s\t%s\t%s", app.name, app.repo, app.code.branch)


def watch_app(options: argparse.Namespace) -> None:
    """Look for new weak points in an app's packages."""
    factory = load_factory(options.home)
    apps = load_apps(factory, options.settings / "apps.yaml")
    app = next((one for one in apps if one.name == options.app and one.code), None)
    if app is None:
        raise ConfigError(f"There is no app with code called {options.app}")
    packages, _ = listed(options.code)
    packages += java_packages(options.code, code_order(factory.agents["builder"], app))
    slug = app.name.lower().replace(" ", "-")
    seen = options.records / "watch" / f"{slug}.json"
    known = watch.read_known(seen)
    now = f"{utc_now():%Y-%m-%d %H:%M}"
    found = watch.look(packages, known, now)
    watch.write_known(seen, found.known)
    if known is None:
        log.info(
            "First look at %s: %s serious weak points are there already.",
            app.name,
            len(found.known),
        )
    if found.signals:
        data = {
            "now": now,
            "releases": [],
            "open_tickets": [],
            "signals": list(found.signals),
        }
        options.signals.write_text(yaml.safe_dump(data, sort_keys=False), "utf-8")
    log.info("%s new packages to look at in %s.", len(found.signals), app.name)
    write_outputs(options.outputs, {"found": str(bool(found.signals)).lower()})


def health_apps(options: argparse.Namespace) -> None:
    """List the running apps that are asked whether they are up."""
    for app in load_apps(load_factory(options.home), options.settings / "apps.yaml"):
        if app.health:
            log.info("%s", app.name)


def health_app(options: argparse.Namespace) -> None:
    """Ask a running app whether it is up. Writes signals when it stops answering."""
    factory = load_factory(options.home)
    apps = load_apps(factory, options.settings / "apps.yaml")
    app = next((one for one in apps if one.name == options.app and one.health), None)
    if app is None:
        raise ConfigError(f"There is no app with a health address called {options.app}")
    slug = app.name.lower().replace(" ", "-")
    seen = options.records / "health" / f"{slug}.json"
    now = f"{utc_now():%Y-%m-%d %H:%M}"
    found = health.look(app.health, health.read_down_since(seen), now)
    health.write_down_since(seen, found.down_since)
    if found.signal:
        data = {
            "now": now,
            "releases": [],
            "open_tickets": [],
            "signals": [found.signal],
        }
        options.signals.write_text(yaml.safe_dump(data, sort_keys=False), "utf-8")
    log.info("%s: %s", app.name, found.note or "It answers.")


def starter_app(options: argparse.Namespace) -> None:
    """Say where the code of an app is, for a job that updates its starter files."""
    app = _named_app(options)
    if app.repo is None or app.code is None:
        raise ConfigError(f"The settings don't say where the code of {app.name} is.")
    write_outputs(options.outputs, {"repo": app.repo, "base": app.code.branch})


def starter_update(options: argparse.Namespace) -> None:
    """Put later starter fixes into a copy of an app, as a change to propose."""
    app = _named_app(options)
    done = starter_update_files.update_app(options.home, app, options.copy)
    for name in done.left:
        log.info("Left as the app has it: %s", name)
    if not done.changed:
        if done.left:
            log.warning(
                "%s is not up to date: %d starter fixes can't be added by themselves.",
                app.name,
                len(done.left),
            )
        else:
            log.info("%s has every starter fix.", app.name)
        return
    options.out.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "-C", str(options.copy), "add", "--all"], check=True)
    patch = subprocess.run(
        ["git", "-C", str(options.copy), "diff", "--cached", "--binary"],
        check=True,
        capture_output=True,
    ).stdout
    (options.out / "change.patch").write_bytes(patch)
    (options.out / "title.txt").write_text(
        "Take the latest starter fixes\n", encoding="utf-8"
    )
    text = starter_update_files.words(app, done)
    (options.out / "body.md").write_text(text, encoding="utf-8")
    write_outputs(options.outputs, {"changed": "true"})
    log.info("Changed: %s", ", ".join(done.changed))


def together_get(options: argparse.Namespace) -> None:
    """Get the code and the contract of a run for several apps, to run them together."""
    records = Records(options.records)
    state = records.load(_run_named(records, options.run))
    if len(state.apps) < 2:
        raise ConfigError("That run changed one app only.")
    factory = load_factory(options.home)
    known = {a.name: a for a in load_apps(factory, options.settings / "apps.yaml")}
    options.work.mkdir(parents=True, exist_ok=True)
    for name in state.apps:
        app = known.get(name)
        if app is None or app.repo is None or app.code is None:
            raise ConfigError(f"The settings don't say where the code of {name} is.")
        folder = options.work / several.link_name(name)
        script = str(options.home / "scripts" / "app.sh")
        subprocess.run(
            [script, "get", app.repo, app.code.branch, str(folder)], check=True
        )
    contract = records.folder(state.run_id) / several.CONTRACT
    if not contract.is_file():
        raise ConfigError("That run has no contract between its apps yet.")
    plan = {
        "run": state.run_id,
        "apps": state.apps,
        "contract": contract.read_text("utf-8"),
    }
    (options.work / "plan.yaml").write_text(
        yaml.safe_dump(plan, sort_keys=False), "utf-8"
    )


def together(options: argparse.Namespace) -> None:
    """Start the apps of one run together, and try their calls to each other."""
    plan = yaml.safe_load((options.work / "plan.yaml").read_text("utf-8"))
    names = list(plan["apps"])
    links = [several.link_name(n) for n in names]
    keys = together_files.keys_for(links)
    setup = together_files.write_compose(
        options.work, together_files.compose(links, keys)
    )
    docker = ["docker", "compose", "-p", "together", "-f", str(setup)]
    addresses = {n: together_files.address(i) for i, n in enumerate(names)}
    try:
        subprocess.run([*docker, "up", "-d", "--build"], check=True)
        for name, url in addresses.items():
            if not together_files.wait_for(url, options.wait):
                subprocess.run([*docker, "logs", "--tail", "60"], check=False)
                raise ConfigError(f"{name} did not start.")
        results = together_files.check(addresses, keys, plan["contract"])
    finally:
        subprocess.run([*docker, "down", "--volumes"], check=False)
    text = together_files.report(results)
    (options.work / "report.md").write_text(text, "utf-8")
    log.info("%s", text)
    if any(result.outcome == together_files.FAILED for result in results):
        raise ConfigError("The apps don't work together yet. See the table above.")


def _run_named(records: Records, given: str) -> str:
    """A run by its full name or by its number."""
    if not given.isdigit():
        return given
    found = records.starting_with(f"{int(given):04d}-")
    if len(found) != 1:
        raise ConfigError(f"There is no one run with the number {given}.")
    return found[0]


def _named_app(options: argparse.Namespace) -> App:
    factory = load_factory(options.home)
    apps = load_apps(factory, options.settings / "apps.yaml")
    found = next((app for app in apps if app.name == options.app), None)
    if found is None:
        raise ConfigError(f"There is no app named {options.app}.")
    return found


def open_desk(options: argparse.Namespace) -> Desk:
    """Load the settings, and connect the parts."""
    factory = load_factory(options.home)
    workflow = load_workflow(factory, options.settings / "workflow.yaml")
    apps = load_apps(factory, options.settings / "apps.yaml")
    records = Records(options.records)
    return connect(factory, workflow, apps, records, options.files_at)


def start(options: argparse.Namespace) -> None:
    """Open a run from a text file."""
    text = options.request.read_text(encoding="utf-8")
    open_desk(options).engine.start(options.run_id, text, options.by, options.source)
    log.info("Started %s", options.run_id)


def run(options: argparse.Namespace) -> None:
    """Take steps on this computer until the run waits, stops or ends."""
    engine = open_desk(options).engine
    claude = providers.runner(options.home, current_environment())
    with tempfile.TemporaryDirectory() as scratch:
        planned = engine.plan(options.run_id, Path(scratch) / "step")
        while planned.folder:
            if planned.folder.order().code:
                raise NotAllowedError("Steps with an app's code run only on GitHub.")
            run_agent(claude, planned.folder)
            open_in_browser(planned.folder)
            if improve(claude, planned.folder):
                open_in_browser(planned.folder)
            log.info(engine.save(options.run_id, planned.folder))
            planned = engine.plan(options.run_id, Path(scratch) / "step")
    log.info(planned.message)


def do(options: argparse.Namespace) -> None:
    """Carry out a command, exactly as if it was written on the issue."""
    command = read_command(options.text)
    if command is None:
        raise NotAllowedError(HELP)
    log.info(carry_out(open_desk(options).people, options.run_id, options.by, command))


def status(options: argparse.Namespace) -> None:
    """List every run."""
    for state in Records(options.records).all():
        where = state.waiting.what if state.waiting else ""
        log.info(
            "%-50s %-8s %-18s US$%.2f",
            state.run_id,
            state.status,
            where,
            state.spent_usd,
        )


def event(options: argparse.Namespace) -> None:
    """Handle one GitHub event: start or move a run, then plan its next step."""
    arrival = read_event(options.name, read_json(options.event))
    if arrival is None:
        log.info("Nothing here for the factory.")
        write_outputs(options.outputs, {"has_step": "false", "issue": ""})
        return
    values = {"has_step": "false", "issue": str(arrival.issue), "run": ""}
    try:
        desk = open_desk(options)
        run_id, message = receive(desk, arrival, options.out, options.uploads)
        values |= {"run": run_id, **step_values(options.out)}
        values["ahead"] = " ".join(desk.engine.wanted_ahead(run_id))
        state = desk.records.load(run_id)
        values["merge"] = state.to_merge or ""
        values["commit"] = state.tested.get(values["merge"], "")
        values |= other_runs(desk, arrival, run_id)
        try:
            order = order_app(desk, arrival, run_id, options)
        except (ConfigError, NotAllowedError) as error:
            order, message = {}, f"{message}\n\n{error}"
        if order:
            values |= order
            message = (
                f"Making the app **{order['create_name']}** now, in the "
                f"{order['create_visibility']} repository "
                f"`{order['create']}`. You don't have to do anything."
            )
    except (ConfigError, NotAllowedError, RecordError) as error:
        # The person should read why, so this isn't a failed job.
        message = str(error)
    log.info(message)
    options.message.write_text(message, encoding="utf-8")
    write_outputs(options.outputs, values)


def order_app(
    desk: Desk, arrival: Arrival, run_id: str, options: argparse.Namespace
) -> dict[str, str]:
    """When a new product's run needs its app and a person asked for one, start it."""
    if not options.owner or not isinstance(arrival, PersonCommand):
        return {}
    if arrival.command.name not in ("approve", "new-app"):
        return {}
    state = desk.records.load(run_id)
    waits = state.waiting.kind if state.status == "waiting" and state.waiting else ""
    if waits != "code" or state.app is not None:
        return {}
    folder = desk.records.folder(run_id)
    if arrival.command.name == "new-app":
        app = creating.typed(arrival.command.rest)
    else:
        request = (folder / "00-request.md").read_text(encoding="utf-8")
        asked = creating.in_request(request)
        if asked is None:
            return {}
        app = asked
    repo = creating.prepare(options.home, app, options.owner, folder, options.new_app)
    # A client's work is never put where anyone can read it.
    visibility = creating.PRIVATE if state.client_work else creating.PUBLIC
    return {"create": repo, "create_name": app.name, "create_visibility": visibility}


def created(options: argparse.Namespace) -> None:
    """After the workflow made a new app's repository, connect the run to it."""
    desk = open_desk(options)
    if options.made != "success":
        message = creating.not_made(options.repo, options.visibility)
        desk.people.app_not_made(options.run_id, message)
    elif options.saved != "success":
        message = (
            f"The repository `{options.repo}` is ready, but GitHub refused the change "
            "to the factory's settings. Press **Create the app** again."
        )
        desk.people.app_not_made(options.run_id, message)
    else:
        message = desk.people.app_made(options.run_id, options.app_name)
        if desk.records.load(options.run_id).status == "ready":
            write_outputs(options.outputs, {"wake": options.run_id})
    log.info(message)
    options.message.write_text(message, encoding="utf-8")


def receive(
    desk: Desk, arrival: Arrival, out: Path, uploads: Path | None = None
) -> tuple[str, str]:
    """Do what arrived and plan the next step. Returns the run and what to say."""
    match arrival:
        case NewRequest():
            if desk.records.starting_with(prefix(arrival.issue)):
                raise NotAllowedError("This issue already has a run.")
            run_id, said = arrival.run_id, "The run has started."
            upload = upload_of(arrival.body)
            attached = sources(uploads, upload) if upload and uploads else {}
            if upload and not attached:
                raise RecordError("What came with the request isn't there.")
            if arrival.plan_first:
                desk.engine.start_duty(
                    run_id,
                    "plan",
                    {"00-request.md": arrival.text},
                    arrival.by,
                    arrival.app,
                    attached,
                )
            else:
                desk.engine.start(
                    run_id, arrival.text, arrival.by, arrival.link, attached=attached
                )
        case PersonCommand():
            found = desk.records.starting_with(prefix(arrival.issue))
            if not found:
                raise RecordError("This issue has no run yet.")
            # The issue for the daily duties has many runs, and the last one counts.
            run_id = found[-1]
            said = carry_out(desk.people, run_id, arrival.by, arrival.command)
        case GoOn():
            run_id, said = arrival.run_id, ""
    state = desk.records.load(run_id)
    if state.status != "ready" or state.to_merge:
        return run_id, said
    planned: Planned = desk.engine.plan(run_id, out)
    if planned.folder is None or isinstance(arrival, NewRequest):
        said = f"{said}\n\n{planned.message}".strip()
    return run_id, said


def other_runs(desk: Desk, arrival: Arrival, run_id: str) -> dict[str, str]:
    """After a stop, what to cancel. After `/resume all`, which runs to wake up."""
    if not isinstance(arrival, PersonCommand):
        return {}
    everything = arrival.command.rest.split(" ")[0] == "all"
    match arrival.command.name:
        case "stop":
            return {"cancel": "all" if everything else str(arrival.issue)}
        case "resume" if everything:
            ready = [s.run_id for s in desk.records.all() if s.status == "ready"]
            return {"wake": " ".join(name for name in ready if name != run_id)}
    return {}


def step_values(out: Path) -> dict[str, str]:
    """Tell the next job whether there is a step, and how long it may take."""
    if not (out / "order.json").is_file():
        return {}
    order = StepFolder(out).order()
    minutes = math.ceil(order.seconds / 60) + SPARE_MINUTES
    if order.again:
        minutes += 2 * LOOK_MINUTES
    if order.code is None:
        return {"has_step": "true", "minutes": str(minutes)}
    # Each further app may have a key of its own, so each gets its login's name.
    logins = {
        f"login_{number}": login_suffix(repo)
        for number, (_, repo, _) in enumerate(order.code.apps, 1)
    }
    return {
        **logins,
        "apps": " ".join("|".join(one) for one in order.code.apps),
        "has_step": "true",
        "minutes": str(minutes + CODE_MINUTES),
        "repo": order.code.repo,
        "branch": order.code.branch,
        "check": str(order.code.command is not None).lower(),
    }


def merged(options: argparse.Namespace) -> None:
    """Go on after a merge, or say why it didn't work."""
    desk = open_desk(options)
    refused = "GitHub refused it. Maybe the branch was changed after the tests."
    problem = "" if options.outcome == "success" else refused
    message = desk.people.merged(options.run_id, problem)
    if desk.records.load(options.run_id).status == "ready":
        desk.engine.plan(options.run_id, options.out)
    log.info(message)
    with options.message.open("a", encoding="utf-8") as file:
        file.write(f"\n\n{message}")
    values = {"has_step": "false", **step_values(options.out)}
    values["ahead"] = " ".join(desk.engine.wanted_ahead(options.run_id))
    write_outputs(options.outputs, values)


def plan_ahead(options: argparse.Namespace) -> None:
    """Prepare the build of a task before its turn."""
    desk = open_desk(options)
    planned = desk.engine.plan_ahead(options.run_id, options.task, options.out)
    log.info(planned.message)
    values = {"has_step": "false", **step_values(options.out)}
    if planned.folder is None:
        waits = desk.engine.waits_for_task(options.run_id, options.task)
        values["more"] = str(waits).lower()
    write_outputs(options.outputs, values)


def save_ahead(options: argparse.Namespace) -> None:
    """Keep the build of a task until its turn, and go on if the run waits for it."""
    folder = StepFolder(options.folder)
    waits = open_desk(options).engine.save_ahead(options.run_id, options.task, folder)
    write_outputs(options.outputs, {"more": str(waits).lower()})


def lay_out_code(options: argparse.Namespace) -> None:
    """Put a run's earlier changes on the app's code, and pack it for the agent."""
    folder = StepFolder(options.folder)
    order = folder.order().code
    if options.code.is_dir():
        lay_out(folder, options.code)
    elif not (order and order.optional):
        problem = AgentResult(ok=False, problem=NO_CODE, worth_a_retry=False)
        folder.write_result(problem)


def try_out_change(options: argparse.Namespace) -> None:
    """Test an agent's change on a clean machine. This part has no login."""
    try_out(StepFolder(options.folder))


def work(options: argparse.Namespace) -> None:
    """Run the agent of a prepared step. Only this part needs Claude access."""
    folder = StepFolder(options.folder)
    runner = providers.runner(options.home, current_environment())
    if options.again:
        improved = improve(runner, folder)
        log.info("Looked again." if improved else "There was nothing to look at.")
        return
    result = run_agent(runner, folder)
    log.info("%s", result.problem or f"Finished in {result.turns} turns.")
    pages = was_changed(folder) or has_drawings(folder)
    values = {"pages": pages, "again": looks_again(folder)}
    write_outputs(options.outputs, {k: str(v).lower() for k, v in values.items()})


def needs_browser(options: argparse.Namespace) -> None:
    """Say yes, by ending well, if the second machine will take pictures of the app."""
    order = StepFolder(options.folder).order().code
    raise SystemExit(0 if order and (order.screens or order.tour) else 1)


def look(options: argparse.Namespace) -> None:
    """Open the prototype of a step in a browser. This part needs no login."""
    open_in_browser(StepFolder(options.folder))


def save(options: argparse.Namespace) -> None:
    """Judge the result of a step, and move the run on."""
    desk = open_desk(options)
    message = desk.engine.save(options.run_id, StepFolder(options.folder))
    log.info(message)
    options.message.write_text(message, encoding="utf-8")
    ready = desk.records.load(options.run_id).status == "ready"
    values = {"more": str(ready).lower()}
    pull = desk.engine.pull_request(options.run_id)
    if pull:
        options.pull.mkdir(parents=True, exist_ok=True)
        (options.pull / "change.patch").write_text(pull.patch, encoding="utf-8")
        (options.pull / "body.md").write_text(pull.body, encoding="utf-8")
        (options.pull / "title.txt").write_text(pull.title, encoding="utf-8")
        values |= {"repo": pull.repo, "base": pull.base, "branch": pull.branch}
    described = desk.engine.new_map(
        options.run_id, StepFolder(options.folder).order().token
    )
    if described:
        app, text = described
        assert app.map is not None
        app.map.write_text(text.strip() + "\n", encoding="utf-8")
        values["map"] = app.name
    tickets = desk.engine.tickets(options.run_id)
    if tickets:
        options.tickets.mkdir(parents=True, exist_ok=True)
        values["tickets"] = str(len(tickets))
    minutes = desk.people.minutes_to_reset(options.run_id)
    if minutes:
        values["sleep"] = str(minutes)
    state = desk.records.load(options.run_id)
    if state.status in ("done", "stopped") and any(
        one.waiting and one.waiting.kind == "earlier" for one in desk.records.all()
    ):
        # A later milestone waits for this one. Wake it now, not at the next timer.
        values["sleep"] = "0"
    for number, ticket in enumerate(tickets, 1):
        (options.tickets / f"{number}.txt").write_text(ticket.title, encoding="utf-8")
        (options.tickets / f"{number}.md").write_text(ticket.text, encoding="utf-8")
    write_outputs(options.outputs, values)


def notice(options: argparse.Namespace) -> None:
    """Write the message for Teams, if the run now waits for a person."""
    factory = load_factory(options.home)
    workflow = load_workflow(factory, options.settings / "workflow.yaml")
    state = Records(options.records).load(options.run_id)
    message = teams_message(state, workflow, options.link)
    if message:
        options.out.write_text(json.dumps(message), encoding="utf-8")


def design_documents(options: argparse.Namespace) -> None:
    """Write the four design documents of a run as Word files."""
    factory = load_factory(options.home)
    records = Records(options.records)
    state = records.load(options.run_id)
    titles = {name: spec.title for name, spec in factory.agents.items()}
    found = design_set.of_run(records.folder(options.run_id), state, titles)
    if found is None:
        raise RecordError(
            "This run has no design documents. The Design Writer writes them before "
            "Gate 2."
        )
    options.out.mkdir(parents=True, exist_ok=True)
    for paper in design_set.design_set(found, photograph):
        (options.out / paper.file).write_bytes(paper.data)
        log.info("%s: %s decisions are needed", paper.file, paper.to_decide)


def proposed(options: argparse.Namespace) -> None:
    """Remember the pull request of a finished change, and add it to the message."""
    text = options.address.read_text(encoding="utf-8").strip()
    desk = open_desk(options)
    if text.startswith("https://"):
        address, _, commit = text.partition(" ")
        said = desk.people.proposed(options.run_id, address, commit)
        write_outputs(options.outputs, {"pull": address, "commit": commit})
    else:
        said = desk.people.messages.no_pull(desk.records.load(options.run_id))
    with options.message.open("a", encoding="utf-8") as file:
        file.write(f"\n\n{said}")


def app_tested(options: argparse.Namespace) -> None:
    """Remember how an app's own tests ended, and warn if they didn't pass."""
    desk = open_desk(options)
    said = desk.people.app_tested(
        options.run_id, options.address, options.commit, options.result
    )
    if said:
        options.message.write_text(said, encoding="utf-8")


def operate(options: argparse.Namespace) -> None:
    """Open a run in which agent 13 looks at the signals of an app."""
    files = {
        "13-signals.yaml": options.signals.read_text(encoding="utf-8"),
        "severity.md": (options.settings / "severity.md").read_text(encoding="utf-8"),
    }
    run_id = f"{prefix(options.issue)}operate-{utc_now():%Y%m%d-%H%M%S}"
    desk = open_desk(options)
    desk.engine.start_duty(run_id, "operate", files, options.by, options.app)
    log.info("Started %s", run_id)
    write_outputs(options.outputs, {"run": run_id})


def audit(options: argparse.Namespace) -> None:
    """Open a run in which the auditor looks at all runs, if there is anything new."""
    desk, now = open_desk(options), utc_now()
    period = WEEK if options.weekly else DAY
    # The auditor's own runs would only make noise.
    states = [state for state in desk.records.all() if state.type != "audit"]
    if not happened(states, now - period):
        log.info("Nothing has happened, so there is no report.")
        return
    settings = options.settings / "workflow.yaml"
    files = {
        OVERVIEW: overview(states, now, period, desk.flow.workflow),
        "workflow.yaml": settings.read_text(encoding="utf-8"),
    }
    if options.weekly:
        files |= finished_work(desk.records, states, now - period)
    run_id = f"{prefix(options.issue)}audit-{now:%Y%m%d-%H%M%S}"
    desk.engine.start_duty(run_id, "audit", files, options.by, None)
    log.info("Started %s", run_id)
    write_outputs(options.outputs, {"run": run_id})


def remind(options: argparse.Namespace) -> None:
    """Write a message for every decision that waits too long, and wake up runs."""
    options.out.mkdir(parents=True, exist_ok=True)
    people = open_desk(options).people
    for reminder in people.reminders():
        issue = GoOn(reminder.run_id).issue
        (options.out / f"{issue}.md").write_text(reminder.text, encoding="utf-8")
        log.info("Reminder for issue %s", issue)
    write_outputs(options.outputs, {"wake": " ".join(people.go_on())})


def provider_test(options: argparse.Namespace) -> None:
    """Ask a provider one tiny question, to see that the login works."""
    chosen, runner = providers.ready(
        options.home, current_environment(), options.provider
    )
    form = {
        "type": "object",
        "properties": {"ok": {"type": "boolean"}},
        "required": ["ok"],
        "additionalProperties": False,
    }
    model = chosen.models[0]
    question = Question(model.id, 'Answer with "ok": true.', form, usd=0.2, seconds=120)
    result = runner.ask(question)
    if not result.ok:
        raise ConfigError(f"{chosen.name} didn't answer. {result.problem}")
    log.info("%s answered with %s. The login works.", chosen.name, model.name)


def wake(options: argparse.Namespace) -> None:
    """Wake up the runs that waited for the Claude plan, when it works again."""
    people = open_desk(options).people
    write_outputs(options.outputs, {"wake": " ".join(people.go_on())})


def open_workshop(
    factory: Factory, cases: CaseSet, apps: tuple[App, ...], out: Path
) -> Workshop | None:
    """Get the app that these cases are about, if they need one."""
    if cases.app is None:
        return None
    app = next((app for app in apps if app.name == cases.app), None)
    if app is None:
        raise ConfigError(f"The settings don't know the app {cases.app}.")
    return Workshop(load_known_app(factory, app.name), app, out)


def writes_first_project(factory: Factory, cases: CaseSet) -> bool:
    """Whether the cases start from an app that has no project yet."""
    code = factory.agents[cases.agent].code
    return code is not None and code.changes == "project"


def open_empty_app(
    home: Path, cases: CaseSet, apps: tuple[App, ...]
) -> tuple[CaseSet, tuple[App, ...], Workshop]:
    """Add the app that such cases are about. Nobody keeps it."""
    trial = trial_app(home)
    shop = EmptyApp(trial, home / KITS["any"].folder)
    return replace(cases, app=trial.name), (*apps, trial), shop


def open_new_app(
    home: Path, cases: CaseSet, apps: tuple[App, ...], out: Path
) -> tuple[CaseSet, tuple[App, ...], Workshop]:
    """Make the app that such cases are about from its starter kit. Nobody keeps it."""
    kind = cases.starter or ""
    if kind not in KITS:
        raise ConfigError(f"There is no starter named {kind}.")
    name = cases.new_name or TRIAL_NAME
    trial = trial_app(home, kind, name)
    source = out / "new-app"
    kit = KITS[kind]
    copy_kit(home / kit.folder, kit, name, source)
    parts = (
        (Path(file).name, text)
        for file, text in cases.cases[0].files.items()
        if file.startswith(PARTS)
    )
    dress(source, look_of(dict(parts)), kit.painted, kit.signed)
    guides = {**trial.guides, "code-map.md": first_map(home, kind, name)}
    played = tuple(
        replace(case, files={**guides, **case.files}) for case in cases.cases
    )
    return (
        replace(cases, cases=played, app=trial.name),
        (*apps, trial),
        NewApp(trial, source),
    )


def is_only_a_form(factory: Factory, cases: CaseSet) -> bool:
    """Whether the answers can be compared field by field, without a run around them."""
    return bool(factory.agents[cases.agent].form) and not cases.grader


def test(options: argparse.Namespace) -> None:
    """Run an agent's test cases, or score answers that are already there."""
    factory = load_factory(options.home).at_most(options.model)
    cases = load_cases(factory, options.agent, options.set).only(options.only)
    model = factory.model_for(options.agent)
    passed = 0
    for _ in range(options.times):
        report = _tested(options, factory, cases)
        log.info(report.text())
        passed += report.ready
    if options.only:
        log.info("This was a part of the test, so it can't show that it's ready.")
        return
    if options.times > 1:
        log.info("All pass marks in %s of %s runs.", passed, options.times)
    if passed < options.times:
        raise FactoryError(f"{options.agent} isn't ready on {model}.")
    log.info("%s is ready on %s.", options.agent, model)


def _tested(
    options: argparse.Namespace, factory: Factory, cases: CaseSet
) -> Report | WrittenReport:
    """One run of the test cases, with its scores."""
    apps = load_apps(factory, options.home / ".factory" / "apps.yaml")
    claude = providers.runner(options.home, current_environment())
    answers = read_json(options.answers) if options.answers else None
    report: Report | WrittenReport
    with tempfile.TemporaryDirectory() as scratch:
        out = options.folder or Path(scratch)
        if is_only_a_form(factory, cases):
            if answers is None:
                answers = run_cases(factory, cases, claude, options.max_usd, out)
            report = score(factory, cases, answers, apps, out)
        else:
            if answers is None:
                settings = options.home / ".factory" / "workflow.yaml"
                workflow = load_workflow(factory, settings)
                shop: Workshop | None
                if writes_first_project(factory, cases):
                    cases, apps, shop = open_empty_app(options.home, cases, apps)
                elif cases.starter:
                    cases, apps, shop = open_new_app(options.home, cases, apps, out)
                else:
                    shop = open_workshop(factory, cases, apps, out)
                bench = Bench(factory, workflow, apps, claude, out, shop)
                answers = bench.play_all(cases, options.max_usd)
                refused = [one["note"] for one in answers.values() if one["refused"]]
                if refused:
                    raise FactoryError(f"The test can't go on. {refused[0]}")
            report = score_written(cases, answers)
    if options.keep:
        options.keep.write_text(json.dumps(answers, indent=1), encoding="utf-8")
    return report


def play_journey(options: argparse.Namespace) -> None:
    """Take a made-up product through its run and one milestone, with real agents."""
    factory = load_factory(options.home).at_most(options.model)
    apps = load_apps(factory, options.home / ".factory" / "apps.yaml")
    workflow = load_workflow(factory, options.home / ".factory" / "workflow.yaml")
    claude = providers.runner(options.home, current_environment())
    bench = Bench(factory, workflow, apps, claude, options.folder)
    report = journey.play(bench, journey.load(options.journey))
    options.keep.write_text(json.dumps(report, indent=1), encoding="utf-8")
    for name in ("product", "milestone"):
        if one := report.get(name):
            log.info(
                "%s: %s after %s steps, US$%.2f. %s",
                name,
                one["status"],
                len(one["steps"]),
                one["usd"],
                one["ended"],
            )
            log.info("  approved by the test: %s", one["gates_approved_by_the_test"])
            log.info("  without a person: %s", one["gates_without_a_person"])


def changed_agents(options: argparse.Namespace) -> None:
    """Print the agents with test cases whose instructions are among these files."""
    factory = load_factory(options.home)
    for name in instructions_changed(factory, sys.stdin.read().split()):
        sys.stdout.write(f"{name}\n")


def lesson_tests(options: argparse.Namespace) -> None:
    """Try approved lessons on the mistakes they came from."""
    records_root = Records(options.records).root
    if options.apply:
        outcomes = read_outcomes(options.apply)
    else:
        factory = load_factory(options.home)
        claude = providers.runner(options.home, current_environment())
        outcomes = try_lessons(
            factory, records_root, claude, options.max_usd, options.lesson
        )
    for one in outcomes:
        word = "passed" if one.passed else "FAILED"
        log.info("%s %s: %s", one.id, word, one.why)
    if not outcomes:
        log.info("No lesson waits for a test.")
    if options.keep:
        write_outcomes(options.keep, outcomes)
    else:
        keep_outcomes(records_root, outcomes)


def workers(options: argparse.Namespace) -> None:
    """Rebuild the worker files, or only check that they are up to date."""
    factory = load_factory(options.home)
    stale = out_of_date(factory)
    if options.check and stale:
        names = ", ".join(path.name for path in stale)
        raise ConfigError(f"Run `factory workers` first. Out of date: {names}")
    for path in stale:
        path.write_text(worker_files(factory)[path], encoding="utf-8")
        log.info("Wrote %s", path.name)


def write_outputs(path: Path | None, values: Mapping[str, str]) -> None:
    """Pass values to the next job, in the way that GitHub Actions reads them."""
    if path is None:
        return
    given = dict(values)
    # So that a workflow can take the app's own login, where there is one.
    if "repo" in given:
        given["login"] = login_suffix(given["repo"])
    if "merge" in given:
        pull = given["merge"].split("/")
        given["merge_login"] = login_suffix("/".join(pull[:-2]))
    with path.open("a", encoding="utf-8") as file:
        file.writelines(f"{name}={value}\n" for name, value in given.items())


def login_suffix(repo: str) -> str:
    """What follows APPS_TOKEN_ in the name of one app's own secret."""
    return re.sub(r"[^A-Z0-9]", "_", repo.rstrip("/").split("/")[-1].upper())


def parser() -> argparse.ArgumentParser:
    """All commands and their options."""
    top = argparse.ArgumentParser(prog="factory", description=__doc__)
    here = Path.cwd()
    top.add_argument("--home", type=Path, default=here, help="the factory's folder")
    top.add_argument("--settings", type=Path, default=here / ".factory")
    top.add_argument("--records", type=Path, default=here / ".factory" / "runs")
    top.add_argument("--files-at", default="", help="where people can open the files")
    commands = top.add_subparsers(required=True, metavar="command")

    def add(function: object, name: str) -> argparse.ArgumentParser:
        entry = commands.add_parser(name, help=str(getattr(function, "__doc__", "")))
        entry.set_defaults(function=function)
        return entry

    entry = add(start, "start")
    entry.add_argument("run_id")
    entry.add_argument("--request", type=Path, required=True)
    entry.add_argument("--by", required=True)
    entry.add_argument("--source", default="this computer")

    add(run, "run").add_argument("run_id")
    add(status, "status")
    entry = add(provider_test, "provider-test")
    entry.add_argument("provider", nargs="?", default="", help="else the chosen one")

    entry = add(do, "do")
    entry.add_argument("run_id")
    entry.add_argument("text", help="such as '/approve gate-1'")
    entry.add_argument("--by", required=True)

    entry = add(event, "event")
    entry.add_argument("name")
    entry.add_argument("event", type=Path)
    entry.add_argument("--out", type=Path, default=here / "step")
    entry.add_argument("--message", type=Path, default=here / "message.md")
    entry.add_argument("--outputs", type=Path)
    entry.add_argument("--uploads", type=Path, default=here / "uploads")
    entry.add_argument("--owner", default="", help="who owns new apps' repositories")
    entry.add_argument("--new-app", type=Path, default=here / "new-app")

    entry = add(work, "work")
    entry.add_argument("folder", type=Path)
    entry.add_argument("--again", action="store_true", help="improve the page it made")
    entry.add_argument("--outputs", type=Path)

    add(look, "look").add_argument("folder", type=Path)
    add(needs_browser, "needs-browser").add_argument("folder", type=Path)
    add(try_out_change, "try-out").add_argument("folder", type=Path)
    entry = add(start_app, "new-app")
    entry.add_argument("--name", required=True, help="such as 'Hiring Tracker'")
    entry.add_argument("--repo", required=True, help="owner/name of its repository")
    entry.add_argument("--about", required=True, help="one line: what it is for")
    entry.add_argument("--to", type=Path, required=True, help="an empty folder")
    entry.add_argument(
        "--pack",
        action="append",
        default=[],
        help="duties of this kind of app, such as hiring; see .factory/packs",
    )
    entry.add_argument(
        "--kit",
        choices=sorted(KITS),
        default="web",
        help="web: a product with screens and sign-in. agent: an AI agent with scores",
    )

    entry = add(starter_app, "starter-app")
    entry.add_argument("--app", required=True)
    entry.add_argument("--outputs", type=Path)
    entry = add(together_get, "together-get")
    entry.add_argument("--run", required=True, help="the run's number or name")
    entry.add_argument("--work", type=Path, required=True)
    entry = add(together, "together")
    entry.add_argument("--work", type=Path, required=True)
    entry.add_argument("--wait", type=float, default=600, help="seconds to start in")
    entry = add(starter_update, "starter-update")
    entry.add_argument("--app", required=True)
    entry.add_argument("--copy", type=Path, required=True, help="with its history")
    entry.add_argument("--out", type=Path, default=here / "pull")
    entry.add_argument("--outputs", type=Path)

    add(load_database, "db-load")
    add(watch_apps, "watch-list")

    entry = add(watch_app, "watch")
    entry.add_argument("--app", required=True)
    entry.add_argument("--code", type=Path, required=True, help="the app's code")
    entry.add_argument("--signals", type=Path, required=True)
    entry.add_argument("--outputs", type=Path)

    add(health_apps, "health-list")

    entry = add(health_app, "health")
    entry.add_argument("--app", required=True)
    entry.add_argument("--signals", type=Path, required=True)

    entry = add(scan_folder, "scan")
    entry.add_argument("folder", type=Path)
    entry.add_argument("--app", default="factory", help="whose accepted findings count")

    entry = add(lay_out_code, "lay-out")
    entry.add_argument("folder", type=Path)
    entry.add_argument("code", type=Path, help="the app's code, from its repository")

    entry = add(proposed, "proposed")
    entry.add_argument("run_id")
    entry.add_argument("address", type=Path, help="a file with the address")
    entry.add_argument("--message", type=Path, default=here / "message.md")

    entry.add_argument("--outputs", type=Path)

    entry = add(app_tested, "app-tested")
    entry.add_argument("run_id")
    entry.add_argument("address", help="the pull request")
    entry.add_argument("commit", help="the commit whose tests were looked at")
    entry.add_argument("result", choices=sorted(set(APP_TESTS) - {"waiting"}))
    entry.add_argument("--message", type=Path, default=here / "message.md")

    entry = add(merged, "merged")
    entry.add_argument("run_id")
    entry.add_argument("outcome", help="success, or anything else")
    entry.add_argument("--out", type=Path, default=here / "step")
    entry.add_argument("--message", type=Path, default=here / "message.md")
    entry.add_argument("--outputs", type=Path)

    entry = add(created, "created")
    entry.add_argument("run_id")
    entry.add_argument("app_name")
    entry.add_argument("repo")
    entry.add_argument("--made", required=True, help="success, or anything else")
    entry.add_argument("--visibility", default=creating.PRIVATE)
    entry.add_argument("--saved", default="", help="success, or anything else")
    entry.add_argument("--message", type=Path, default=here / "message.md")
    entry.add_argument("--outputs", type=Path)

    entry = add(plan_ahead, "ahead")
    entry.add_argument("run_id")
    entry.add_argument("task")
    entry.add_argument("--out", type=Path, default=here / "step")
    entry.add_argument("--outputs", type=Path)

    entry = add(save_ahead, "ahead-save")
    entry.add_argument("run_id")
    entry.add_argument("task")
    entry.add_argument("folder", type=Path)
    entry.add_argument("--outputs", type=Path)

    entry = add(save, "save")
    entry.add_argument("run_id")
    entry.add_argument("folder", type=Path)
    entry.add_argument("--pull", type=Path, default=here / "pull")
    entry.add_argument("--tickets", type=Path, default=here / "tickets")
    entry.add_argument("--message", type=Path, default=here / "message.md")
    entry.add_argument("--outputs", type=Path)

    entry = add(operate, "operate")
    entry.add_argument("issue", type=int, help="where the messages of the run go")
    entry.add_argument("signals", type=Path)
    entry.add_argument("--app")
    entry.add_argument("--by", required=True)
    entry.add_argument("--outputs", type=Path)

    entry = add(audit, "audit")
    entry.add_argument("issue", type=int, help="where the report goes")
    entry.add_argument("--weekly", action="store_true")
    entry.add_argument("--by", required=True)
    entry.add_argument("--outputs", type=Path)

    entry = add(remind, "remind")
    entry.add_argument("--out", type=Path, default=here / "reminders")
    entry.add_argument("--outputs", type=Path)

    entry = add(notice, "notice")
    entry.add_argument("run_id")
    entry.add_argument("--link", required=True, help="where the person can act")
    entry.add_argument("--out", type=Path, default=here / "notice.json")

    entry = add(design_documents, "design-documents")
    entry.add_argument("run_id")
    entry.add_argument("--out", type=Path, default=here / "design-documents")

    entry = add(wake, "wake")
    entry.add_argument("--outputs", type=Path)

    entry = add(test, "test")
    entry.add_argument("agent")
    entry.add_argument("--set", default="cases", help="a file in tests/<agent>/")
    entry.add_argument("--only", default="", help="names of cases, with commas")
    entry.add_argument("--answers", type=Path, help="score these answers instead")
    entry.add_argument("--keep", type=Path, help="save the answers here")
    entry.add_argument("--folder", type=Path, help="play the cases here, and stay")
    entry.add_argument("--max-usd", type=float, default=2.0)
    entry.add_argument(
        "--times",
        type=int,
        default=1,
        help="run the test this often, each with its own money",
    )
    entry.add_argument(
        "--model",
        choices=MODELS,
        default="claude-sonnet-5-6",
        help="the dearest model that an agent may use in this test",
    )

    entry = add(play_journey, "journey")
    entry.add_argument("journey", type=Path)
    entry.add_argument("--model", default="claude-sonnet-5-6")
    entry.add_argument("--keep", type=Path, default=here / "journey.json")
    entry.add_argument("--folder", type=Path, default=here / "played")
    add(changed_agents, "changed-agents")

    entry = add(lesson_tests, "lesson-test")
    entry.add_argument("--lesson", default="", help="such as L3. Empty: all untried")
    entry.add_argument("--max-usd", type=float, default=2.0)
    entry.add_argument("--keep", type=Path, help="only save the results here")
    entry.add_argument("--apply", type=Path, help="write saved results on the lessons")

    add(workers, "workers").add_argument("--check", action="store_true")
    return top


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one command. Problems are reported in one line, without a traceback."""
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
    options = parser().parse_args(arguments)
    try:
        options.function(options)
    except FactoryError as error:
        # People need the message here, not a traceback.
        log.error("%s", error)  # noqa: TRY400
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
