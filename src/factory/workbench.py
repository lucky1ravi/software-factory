"""What each machine does with an app's code.

lay_out    the first machine: put earlier changes on the code, and pack it
run_agent  the agent's machine: let the agent work, and keep only its changes
try_out    a clean machine: run the tests on the changed code
"""

from __future__ import annotations

import logging
import shlex
import shutil
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import NamedTuple

from factory import additions, papers, product
from factory.code import (
    Code,
    CodeOrder,
    TestRun,
    environment,
    machine,
    pack,
    plan_servers,
    run_command,
    run_tests,
    set_up,
    unpack,
)
from factory.errors import RecordError, ServerBusyError
from factory.infrastructure import ServerPlan
from factory.packages import (
    Package,
    declared_maven,
    maven_projects,
    own_files,
    read_bom,
    with_changes,
)
from factory.pages import has_drawings, was_changed
from factory.providers import Runner
from factory.scan import Scan, Scans, ScanSettings, scan
from factory.screens import ScreenLook, photograph, tour_browser
from factory.second_reader import Reading, read
from factory.stepfolder import APP, AgentResult, StepFolder, StepOrder

log = logging.getLogger("factory")
SET_UP_SECONDS = 900
TEST_SECONDS = 1200
# Starting an app and photographing its screens.
TOUR_SECONDS = 1200
HISTORY = "history"
# An agent that sees its page and works on it once more gets this share the first time.
FIRST_SHARE = 0.65
# How often at most the design documents are read by somebody else, and corrected.
# In two real runs a reading found 60 places or more, then 49, 24 and 17: each one
# finds a part of what is wrong, so two were too few.
READINGS = 4
# A milestone changes some places of documents that were read so often before.
READINGS_OF_A_MILESTONE = 2
# The writer hears of at most so many points that a program measured.
MOST_MEASURED = 30
# What a person is told when the second reading could not do its work. A notice in
# an agent's report may be so long.
NOTICE = 400
UNREAD = (
    "Nobody read {name} a second time, so it is as its writer left it. "
    "The reason: {reason}"
)
UNCORRECTED = (
    "A second reader found {places} in the design documents that a reader can't "
    "rely on. The writer's correction didn't work, so they are still there. "
    "The reason: {reason}"
)
LOCK_NPM = (
    "npm install --package-lock-only --ignore-scripts --no-audit --no-fund --silent"
)
# Both only work out versions, and run nothing of the app or of its packages.
LOCK_GO = "GOTOOLCHAIN=local GOENV=off go mod download all"
LOCK_CARGO = "cargo generate-lockfile --quiet"
# Files of a Rust project that could start a program of the project's own choice.
CARGO_SETTINGS = (".cargo", "rust-toolchain", "rust-toolchain.toml")
# Lists every Java package that an app uses, with its licence.
MAVEN_LIST = "org.cyclonedx:cyclonedx-maven-plugin:2.9.1:makeAggregateBom"


def lay_out(folder: StepFolder, code: Path) -> None:
    """Put the accepted changes of earlier steps on the app's code, and pack it.

    A change that doesn't fit any more ends the step. The agent never starts then.
    """
    with tempfile.TemporaryDirectory() as place:
        order = folder.order().code
        if order and order.apps:
            # Several apps are read before any of them is changed.
            pack(code, folder.archive)
            return
        # Then the code is packed as it is merged, and the changes go on after set-up.
        later = order is not None and order.merged_set_up
        target = Path(place) / APP if later else code
        if later:
            shutil.copytree(code, target, symlinks=True)
        try:
            _earlier(folder, Code(target, Path(place) / HISTORY))
            _drop_if_it_no_longer_fits(folder, target)
        except RecordError as error:
            problem = f"Earlier work doesn't fit the app's code any more. {error}"
            folder.write_result(AgentResult(ok=False, problem=problem))
            return
    pack(code, folder.archive)


def _drop_if_it_no_longer_fits(folder: StepFolder, code: Path) -> None:
    """Work that was made earlier is thrown away if the code has changed under it.

    The agent then does the step as usual.
    """
    result = folder.result()
    if not (result and result.ok and folder.patch.is_file()):
        return
    with tempfile.TemporaryDirectory() as place:
        copy = Path(place) / APP
        shutil.copytree(code, copy, symlinks=True)
        try:
            Code(copy, Path(place) / HISTORY).apply(folder.patch)
        except RecordError:
            (folder.path / "result.json").unlink()
            folder.patch.unlink()


def unpack_laid(folder: StepFolder, target: Path) -> None:
    """The app's code as this step starts from it, with the earlier changes."""
    unpack(folder.archive, target)
    order = folder.order().code
    if order and order.merged_set_up:
        with tempfile.TemporaryDirectory() as place:
            _earlier(folder, Code(target, Path(place) / HISTORY))


def _earlier(folder: StepFolder, code: Code) -> None:
    for patch in sorted(folder.patches.glob("*.patch")):
        code.apply(patch)


def run_agent(claude: Runner, folder: StepFolder) -> AgentResult:
    """Run the session of a prepared step, with the app's code if it needs it."""
    earlier = folder.result()
    if earlier:
        return earlier
    order = folder.order().code
    if order is None or (order.optional and not folder.archive.is_file()):
        with folder.ordered(_first_share(folder.order())):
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


def _first_share(order: StepOrder) -> StepOrder:
    """The limits of the first session, if a second one follows."""
    if not order.again:
        return order
    usd, seconds = order.usd * FIRST_SHARE, round(order.seconds * FIRST_SHARE)
    return replace(order, usd=usd, seconds=seconds)


def looks_again(folder: StepFolder) -> bool:
    """Whether the agent has made a page or documents, and gets to improve them."""
    result = folder.result()
    if not (folder.order().again and result and result.ok):
        return False
    return was_changed(folder) or has_drawings(folder)


def improve(claude: Runner, folder: StepFolder) -> AgentResult | None:
    """Start the agent once more, now with pictures of its page.

    The writer of documents gets what a second reader found in them, a few times.
    What the fixed check measures goes along, so that it costs no try of its own.
    """
    if not looks_again(folder):
        return None
    if was_changed(folder):
        looked = _work_again(claude, folder, folder.order().again)
        return looked.result if looked else None
    result = None
    was_read: set[str] = set()
    reasons: dict[str, str] = {}
    still_there: tuple[int, str] | None = None
    usual = READINGS_OF_A_MILESTONE if product.number(folder.work) else READINGS
    readings = folder.order().readings or usual
    for _ in range(readings):
        found = read(claude, folder.work, folder.order().model)
        log.info("The second reader found %s places.", len(found.points))
        reasons.update(found.unread)
        was_read.update(set(papers.files()) - {name for name, _ in found.unread})
        so_far = folder.result()
        assert so_far is not None
        result = _both(so_far, so_far, found)
        folder.write_result(result)
        measured = [one.text for one in papers.problems(folder.work)]
        measured += additions.without_a_milestone(folder.work)
        if not (found.points or measured):
            break
        prompt = folder.order().again + found.task(measured[:MOST_MEASURED])
        again = _work_again(claude, folder, prompt, 1 / readings)
        if again is None:
            break
        result = again.result
        if again.problem is None:
            still_there = None
        elif found.points:
            still_there = len(found.points), again.problem
    # A line in a log tells nobody. The person at the gate has to know it.
    said = [
        UNREAD.format(name=name, reason=reasons[name])
        for name in papers.files()
        if name in reasons and name not in was_read
    ]
    if still_there:
        count, reason = still_there
        places = "1 place" if count == 1 else f"{count} places"
        said.append(UNCORRECTED.format(places=places, reason=reason))
    if said and result is not None and result.answer is not None:
        result = _told(result, said)
        folder.write_result(result)
    return result


def _told(result: AgentResult, said: Sequence[str]) -> AgentResult:
    """Put what a person has to know next to what the agent noticed itself."""
    answer = dict(result.answer or {})
    noticed = [*answer.get("noticed", []), *(one[:NOTICE] for one in said)]
    return replace(result, answer={**answer, "noticed": noticed})


class _Again(NamedTuple):
    """How one more session ended, and why it changed nothing, if it failed."""

    result: AgentResult
    problem: str | None


def _work_again(
    claude: Runner, folder: StepFolder, prompt: str, share: float = 1
) -> _Again | None:
    """One more session of the same agent, on what it has made.

    If this session fails, what the first one made counts, for that was finished.
    """
    first = folder.result()
    if first is None:
        return None
    order = folder.order()
    left = replace(
        order,
        prompt=prompt,
        usd=max(order.usd - first.usd, order.usd * (1 - FIRST_SHARE)),
        seconds=round(order.seconds * (1 - FIRST_SHARE) * share),
    )
    with tempfile.TemporaryDirectory() as place:
        before = Path(place) / "work"
        shutil.copytree(folder.work, before, symlinks=True)
        with folder.ordered(left):
            second = claude.run(folder)
        if not second.ok:
            log.warning("The second look didn't work: %s", second.problem)
            shutil.rmtree(folder.work, ignore_errors=True)
            shutil.copytree(before, folder.work, symlinks=True)
    denied = (*first.denied, *second.denied)
    result = _both(
        replace(second if second.ok else first, denied=denied), first, second
    )
    folder.write_result(result)
    problem = None if second.ok else second.problem or "It gave no reason."
    return _Again(result, problem)


def _both(
    result: AgentResult, first: AgentResult, second: AgentResult | Reading
) -> AgentResult:
    """A result that says what both sessions used."""
    return replace(
        result,
        usd=first.usd + second.usd,
        turns=first.turns + second.turns,
        models=tuple(sorted({*first.models, *second.models})),
    )


def try_out(folder: StepFolder) -> None:
    """Run the tests that decide, on a machine that the agent never saw."""
    order = folder.order().code
    if order is None or order.command is None or not folder.patch.is_file():
        return
    patches = [folder.patch, *sorted(folder.hidden.glob("*.patch"))]
    with tempfile.TemporaryDirectory() as place:
        copy = Path(place) / APP
        unpack_laid(folder, copy)
        if order.fresh:
            _try_first(folder, order, copy, Path(place) / HISTORY)
            return
        # If this fails, it isn't the agent's fault. The step gets another try.
        try:
            set_up(copy, order, SET_UP_SECONDS)
        except ServerBusyError as error:
            log.warning("%s", error)
            folder.write_busy()
            return
        if order.plan:
            _plan_out(folder, order, copy)
            return
        # The security checks come before any test of the change runs: such a test
        # could tamper with this machine.
        start = _look_first(copy, order, order.scan) if order.scan else None
        before = None
        if order.coverage:
            before = run_tests(copy, order, order.command, TEST_SECONDS)
        problems = _apply(Code(copy, Path(place) / HISTORY), patches)
        scans = None
        if start and order.scan:
            changed = not problems and folder.patch.read_text(encoding="utf-8").strip()
            after = _look_again(copy, order.scan, start) if changed else start.found
            scans = Scans(start.found, after, order.scan.accepted)
        runs = [TestRun(1, (), problem) for problem in problems] or [
            run_tests(copy, order, order.command, TEST_SECONDS)
            for _ in range(order.times)
        ]
        looked = None if problems else _look(folder, order, copy)
    folder.write_runs(runs, before, scans, looked)


def _look(folder: StepFolder, order: CodeOrder, copy: Path) -> ScreenLook | None:
    """Build the app and take pictures of its screens, if the settings say how."""
    wanted = order.screens or order.tour
    if not (order.build and wanted and folder.patch.stat().st_size):
        return None
    code, log = run_command(order.build, copy, environment(order), TEST_SECONDS)
    if code:
        return ScreenLook((f"The web page can't be built: {log[-600:]}",))
    looked = ScreenLook()
    if order.screens:
        # An app with a server is made to fail by its own tour.
        looked = photograph(copy / order.screens, storage=not order.tour)
    ready = _made_of_parts(copy)
    if not order.tour:
        return looked.judged(ready)
    with tempfile.TemporaryDirectory() as pictures:
        offered = {
            **environment(order),
            "SCREENS_DIR": pictures,
            "CHROMIUM_PATH": tour_browser(),
        }
        code, log = run_command(order.tour, copy, offered, TOUR_SECONDS)
        return looked.and_tour(Path(pictures), code, log).judged(ready)


def _made_of_parts(copy: Path) -> bool:
    """Whether the app's screens are made of its starter's ready-made parts.

    Having the parts says nothing: an older app gets them with the starter's fixes,
    and its own pages go on without them.
    """
    first = copy / "frontend/src/App.tsx"
    if not first.is_file():
        return False
    return "./kit/" in first.read_text(encoding="utf-8", errors="replace")


def _try_first(folder: StepFolder, order: CodeOrder, copy: Path, history: Path) -> None:
    """Try an app's first project: put it in, check it, and only then set it up.

    The first run is of all tests, and the second of the acceptance command alone.
    """
    start = _look_first(copy, order, order.scan) if order.scan else None
    problems = _apply(Code(copy, history), [folder.patch])
    scans, locks = None, {}
    # The files are checked before anything of the project runs.
    if start and order.scan and not problems:
        # Read before anything of the project runs, so that it can't change them.
        locks = _list_packages(copy, order)
        scans = Scans(
            start.found, _look_again(copy, order.scan, start), order.scan.accepted
        )
    if not problems:
        try:
            set_up(copy, order, SET_UP_SECONDS)
        except RecordError as error:
            # Here the agent wrote the command, so this is its own fault.
            problems = [str(error)]
    runs = [TestRun(1, (), problem) for problem in problems] or [
        run_tests(copy, order, command, TEST_SECONDS)
        for command in (order.test, order.acceptance)
    ]
    folder.write_runs(runs, None, scans, locks=locks)


def _list_packages(copy: Path, order: CodeOrder) -> dict[str, str]:
    """Note which packages would be installed, so that they can be checked.

    A first project has no lock file yet. This runs no script of any package.
    Returns the lock files that it made, to keep with the project, so that every
    later build installs the same versions.
    """
    made: dict[str, str] = {}
    kinds = (
        ("package.json", "package-lock.json", LOCK_NPM),
        ("go.mod", "go.sum", LOCK_GO),
        ("Cargo.toml", "Cargo.lock", LOCK_CARGO),
    )
    for wanted, locked, command in kinds:
        for manifest in own_files(copy, wanted):
            lock = manifest.parent / locked
            if lock.is_file():
                continue
            if command == LOCK_CARGO:
                _lock_cargo(copy, manifest.parent, order)
            else:
                run_command(command, manifest.parent, machine(order), SET_UP_SECONDS)
            if lock.is_file():
                made[lock.relative_to(copy).as_posix()] = lock.read_text("utf-8")
    return made


def _lock_cargo(copy: Path, project: Path, order: CodeOrder) -> None:
    """Make a Cargo.lock in a spare copy that has none of the project's settings."""
    with tempfile.TemporaryDirectory() as place:
        spare = Path(place) / "app"
        ignore = shutil.ignore_patterns(*CARGO_SETTINGS)
        shutil.copytree(copy, spare, symlinks=True, ignore=ignore)
        there = spare / project.relative_to(copy)
        run_command(LOCK_CARGO, there, machine(order), SET_UP_SECONDS)
        lock = there / "Cargo.lock"
        if lock.is_file() and not lock.is_symlink():
            shutil.copyfile(lock, project / "Cargo.lock")


@dataclass(frozen=True)
class _Start:
    """What the security checks saw before the change."""

    found: Scan
    java: Sequence[Package]
    declared: Mapping[str, str]


def _look_first(copy: Path, order: CodeOrder, settings: ScanSettings) -> _Start:
    java = java_packages(copy, order)
    return _Start(scan(copy, settings, java), java, declared_maven(copy))


def _look_again(copy: Path, settings: ScanSettings, start: _Start) -> Scan:
    # Maven would run what the change put into pom.xml, so the files are only read.
    java, skipped = with_changes(start.java, start.declared, declared_maven(copy))
    return scan(copy, settings, java, skipped)


def java_packages(folder: Path, order: CodeOrder) -> list[Package]:
    """Maven's full list. It needs the internet, so it sees only the unchanged code."""
    found: list[Package] = []
    for pom in maven_projects(folder):
        name = shlex.quote(pom.relative_to(folder).as_posix())
        command = (
            f"mvn -q -B -f {name} {MAVEN_LIST} -DoutputFormat=json "
            "-DoutputName=factory-bom"
        )
        code, log = run_command(command, folder, machine(order), SET_UP_SECONDS)
        if code:
            raise RecordError(f"The Java packages can't be listed: {log[-800:]}")
        found += read_bom(pom.parent / "target" / "factory-bom.json")
    return found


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
    if order.merged_set_up:
        # Nothing that only an agent has seen runs here with the internet.
        set_up(folder.app, order, SET_UP_SECONDS)
        _earlier(folder, code)
        code.remember()
        if folder.draft.is_file():
            code.apply(folder.draft)
        return code
    code.remember()
    if folder.draft.is_file():
        code.apply(folder.draft)
    set_up(folder.app, order, SET_UP_SECONDS)
    return code
