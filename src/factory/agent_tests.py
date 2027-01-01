"""Run an agent's test cases the way real work runs, and score the answers."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import yaml

from factory import limits
from factory.checks import CheckInput, load_checks
from factory.config import App, Factory, form_problems, read_yaml
from factory.engine import HAND_OVER_FORM
from factory.errors import ConfigError
from factory.known import known_text
from factory.known_apps import KnownApp, load_known_app
from factory.lessons import read_as
from factory.providers import Runner
from factory.stepfolder import StepFolder, StepOrder

# The one point of a case about a bug, unless the case has planted faults.
DECIDES = "tests that the agent never saw say that it's right"
# The name of each test in a file that judges an app of a starter.
JUDGED = re.compile(
    r'^\s*(?:it|test)\("([^"]+)"|^\s*@Test\s+void (\w+)\(', re.MULTILINE
)
PROMPT = (
    "Do your step. Your input files are in the current folder. Read them first.\n"
    "Answer with the filled-in form."
)


@dataclass(frozen=True)
class Case:
    """One test: the files an agent gets, and the right answer.

    `client` holds the facts that a scripted client knows, for agents that ask. `bug` is
    one of the known bugs in tests/apps/, for agents that work with code. `right` can
    also name the `verdict` that a reviewer has to reach. `judges` are test files that
    no agent sees. Each of their tests is one known point.
    """

    name: str
    files: Mapping[str, str]
    right: Mapping[str, Any]
    client: str = ""
    bug: str | None = None
    judges: tuple[Path, ...] = ()


@dataclass(frozen=True)
class CaseSet:
    """All tests of one agent, and how many must be right.

    For an agent that writes documents, `grader` says how to grade them, and `places`
    is a pattern for the headings under which a point counts. Without `places`, the
    grader names the file. `then` names the
    agents that judge the work of the first one, as in a real run. `reviews` says
    whose work a reviewer gets, if it has more than one kind of review. `app` is the
    known app in tests/apps/ that the cases are about. With `starter`, they are about a
    new app instead, made from that starter kit and called `new_name`.
    """

    agent: str
    common: Path
    ready_when: Mapping[str, float]
    cases: tuple[Case, ...]
    grader: str = ""
    places: str = ""
    then: tuple[str, ...] = ()
    reviews: str | None = None
    app: str | None = None
    starter: str | None = None
    new_name: str = ""

    def only(self, names: str) -> CaseSet:
        """Just these cases, such as "one,two". Empty text means all of them."""
        wanted = {name.strip() for name in names.split(",") if name.strip()}
        if not wanted:
            return self
        unknown = wanted - {case.name for case in self.cases}
        if unknown:
            raise ConfigError(f"There are no cases called {sorted(unknown)}")
        return replace(self, cases=tuple(c for c in self.cases if c.name in wanted))


@dataclass
class Report:
    """The scores, and every case that wasn't fully right."""

    total: int
    ready_when: Mapping[str, float]
    right: dict[str, int] = field(default_factory=dict)
    wrong: list[str] = field(default_factory=list)
    sent_back: list[str] = field(default_factory=list)
    questions: list[str] = field(default_factory=list)

    @property
    def ready(self) -> bool:
        """Whether every pass mark is reached."""
        marks = self.ready_when.items()
        return all(self.right.get(name, 0) >= least for name, least in marks)

    def text(self) -> str:
        """The report in plain words."""
        marks = [
            f"{name}: {count} of {self.total} right"
            + (f" (needs {self.ready_when[name]})" if name in self.ready_when else "")
            for name, count in self.right.items()
        ]
        return "\n".join(
            [*marks, *self.wrong]
            + [f"would go back once: {line}" for line in self.sent_back]
            + [f"question to a person: {line}" for line in self.questions]
        )


def instructions_changed(factory: Factory, files: list[str]) -> list[str]:
    """The agents with test cases whose instructions are among these files."""
    named = {
        parts[1]
        for name in files
        if len(parts := name.split("/")) > 2 and parts[0] == "skills"
    }
    return sorted(
        name
        for name in named & factory.agents.keys()
        if (factory.home / "tests" / name / "cases.yaml").is_file()
    )


def load_cases(factory: Factory, agent: str, name: str = "cases") -> CaseSet:
    """Read one set of an agent's test cases, such as tests/<agent>/cases.yaml."""
    if agent not in factory.agents:
        raise ConfigError(f"There is no agent called {agent}")
    folder = factory.home / "tests" / agent
    raw = read_yaml(folder / f"{name}.yaml")
    named = raw.get("grader")
    grader = folder / (named or "grader.md")
    app = load_known_app(factory, raw["app"]) if "app" in raw else None
    try:
        cases = tuple(
            _case(entry, folder / "common", raw, app) for entry in raw["cases"]
        )
        text = grader.read_text(encoding="utf-8") if named or grader.is_file() else ""
        return CaseSet(
            agent=agent,
            common=folder / "common",
            ready_when=raw["ready_when"],
            cases=cases,
            grader=text,
            places=raw.get("places", ""),
            then=tuple(raw.get("then", ())),
            reviews=raw.get("reviews"),
            app=raw.get("app"),
            starter=raw.get("starter"),
            new_name=raw.get("name", ""),
        )
    except (KeyError, TypeError, OSError) as error:
        raise ConfigError(f"The test cases of {agent} are wrong: {error}") from error


def _case(
    entry: Mapping[str, Any],
    common: Path,
    shared: Mapping[str, Any],
    app: KnownApp | None,
) -> Case:
    """Read one case.

    `uses` gives files that several cases share, with their places, and `base` a folder
    with a whole set of them. Both start from common/. `planted` lists faults, each with
    the changes that put it there.
    """
    # A set may have no common folder of its own, and use only files from elsewhere.
    uses = entry.get("uses", {}).items()
    paths = {name: (common / place).resolve() for name, place in uses}
    if "base" in entry:
        # Without a common/ folder, Linux finds no way through it to the others.
        base = (common / entry["base"]).resolve()
        paths |= {
            path.relative_to(base).as_posix(): path
            for path in sorted(base.rglob("*"))
            if path.is_file()
        }
    bug = entry.get("bug")
    files = app.files(bug) if app and bug else {}
    files |= {name: path.read_text(encoding="utf-8") for name, path in paths.items()}
    for name, content in entry.get("files", {}).items():
        # A form is easier to read as part of the YAML than as text inside it.
        is_text = isinstance(content, str)
        files[name] = content if is_text else yaml.safe_dump(content, sort_keys=False)
    planted = entry.get("planted", [])
    for change in (change for fault in planted for change in fault["changes"]):
        name, old = change.get("file", shared.get("document")), change["old"]
        if files[name].count(old) != 1:
            raise ConfigError(f"{entry['id']}: {name} must have this once: {old!r}")
        files[name] = files[name].replace(old, change["new"])
    known = [fault["fault"] for fault in planted] or ([DECIDES] if bug else [])
    right = {"document": shared.get("graded"), "known": known, **entry.get("right", {})}
    named = entry.get("judge", [])
    judges = [named] if isinstance(named, str) else named
    judges = tuple(common.parent / name for name in judges)
    if judges:
        # Read here, so that a wrong path shows before any money is spent.
        texts = [judge.read_text(encoding="utf-8") for judge in judges]
        right["known"] = [a or b for t in texts for a, b in JUDGED.findall(t)]
    return Case(entry["id"], files, right, entry.get("client", ""), bug, judges)


def prepare(
    factory: Factory, cases: CaseSet, case: Case, out: Path, usd: float = 0
) -> StepFolder:
    """Set up the same step folder that a real step gets."""
    spec = factory.agents[cases.agent]
    drafts = out / f"{case.name}-files"
    inputs = {p.name: p for p in sorted(cases.common.glob("*")) if p.is_file()}
    for name, text in case.files.items():
        path = drafts / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        inputs[name] = path
    # A real step reads the known mistakes too, so a test without them proves less.
    prompt = PROMPT
    told, known = read_as(spec.name), known_text(factory.known, spec.name)
    if known:
        path = drafts / told
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(known, encoding="utf-8")
        inputs[told] = path
        prompt += f"\n{told} holds lessons and known mistakes. Follow every point."
    folder = StepFolder(out / case.name)
    order = StepOrder(
        run_id=f"test-{case.name}",
        agent=spec.name,
        token="test",
        model=factory.model_for(spec.name),
        # What is left of the test's money, and enough for this one case.
        usd=max(usd, spec.usd["S"]),
        counts_usd=spec.usd["S"],
        seconds=limits.TEST_MINUTES * 60,
        tools=spec.tools,
        form=spec.form or HAND_OVER_FORM,
        prompt=prompt,
    )
    folder.prepare(order, inputs)
    return folder


def run_cases(
    factory: Factory, cases: CaseSet, claude: Runner, max_usd: float, out: Path
) -> dict[str, Any]:
    """Run every case, and stop when the money for this test is used."""
    answers: dict[str, Any] = {}
    spent = 0.0
    for case in cases.cases:
        if spent >= max_usd:
            raise ConfigError(f"The test stopped after US${spent:.2f}.")
        folder = prepare(factory, cases, case, out, max_usd - spent)
        result = claude.run(folder)
        if not result.worth_a_retry:
            raise ConfigError(f"The test can't go on. {result.problem}")
        strays = folder.changes().outside(())
        if strays:
            raise ConfigError(f"In {case.name}, the agent wrote files: {strays}")
        spent += result.usd
        answers[case.name] = result.answer
    return answers


def score(
    factory: Factory,
    cases: CaseSet,
    answers: Mapping[str, Any],
    apps: tuple[App, ...],
    out: Path,
) -> Report:
    """Compare first answers with the right ones, using the agent's own checks."""
    checks = load_checks(factory, cases.agent)
    if checks is None:
        raise ConfigError(f"{cases.agent} has no checks yet")
    form = factory.form(factory.agents[cases.agent].form or HAND_OVER_FORM)
    report = Report(len(cases.cases), cases.ready_when)
    for case in cases.cases:
        answer: Any = answers.get(case.name)
        problems = form_problems(form, answer)
        if problems:
            report.wrong.append(f"{case.name}: no usable answer ({problems[0]})")
            continue
        marks = checks.score(case.right, answer)
        for name, good in marks.items():
            report.right[name] = report.right.get(name, 0) + good
        missed = [name for name, good in marks.items() if not good]
        if missed:
            report.wrong.append(f"{case.name}: wrong {', '.join(missed)}")
        folder = prepare(factory, cases, case, out)
        given = CheckInput(answer, folder.work, apps, person_answered=False)
        found = checks.check(given)
        fixes = [finding.text for finding in found if finding.kind == "fix"]
        report.sent_back += [f"{case.name}: {text}" for text in fixes]
        asks = any(finding.kind == "ask" for finding in found)
        if asks != case.right.get("asks", False):
            verdict = "not needed" if asks else "forgotten"
            report.questions.append(f"{case.name}, {verdict}")
    return report
