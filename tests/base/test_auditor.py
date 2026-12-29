"""The Monitor's auditor: the overview by a program, the checks, and the report."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
from conftest import RAVI, REPO, RUN, Bench

from factory import cli
from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import form_problems, load_factory
from factory.overview import DAY, OVERVIEW, WEEK, finished_work, happened, overview

FACTORY = load_factory(REPO)
AUDITOR = "auditor"
POINT = {
    "kind": "waits too long",
    "run": RUN,
    "what": "It has waited for two days.",
    "next_step": "Approve Gate 1.",
}
RULE = {
    "where": "skills/builder/SKILL.md",
    "change": "Run the tests first.",
    "because": "It failed twice.",
}
GOAL = {"run": RUN, "reached": "partly", "why": "One page is missing."}
ANSWER: dict[str, Any] = {
    "summary": "One run waits.",
    "points": [POINT],
    "rules": [RULE],
    "goals": [],
}


def picture(bench: Bench, period: Any = DAY) -> str:
    """The overview of the bench's runs, as it is now."""
    states, clock = bench.records.all(), bench.clock()
    return overview(states, clock, period, bench.engine.workflow)


def test_the_overview_shows_who_waits_and_who_decided(bench: Bench) -> None:
    bench.start()
    bench.go()
    bench.clock.forward(minutes=30)
    bench.approve("gate-1")
    bench.go()
    bench.clock.forward(hours=3)
    text = picture(bench)
    assert f"| {RUN} | change | waiting | gate gate-3 | 3.0 |" in text
    assert f"| {RUN} | {RAVI} | approved gate-1 | 30.0 |" in text
    assert "Today: US$0.70 of at most US$5000" in text
    assert "## Reviews that sent work back\n\nNone" in text


def test_the_overview_counts_the_same_failure_once(bench: Bench) -> None:
    bad = {"words": "nothing"}
    bench.play({"builder": [bad, bad, bad]}, type="small_fix")
    bench.start()
    bench.go()
    assert (
        f"| builder | {RUN} | 2 | list: req_1_a_shows_the_list fails: list is missing |"
        in picture(bench)
    )


def test_old_and_finished_runs_are_left_out(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    bench.approve("gate-3")
    bench.go()
    bench.approve("gate-4")
    assert bench.state().status == "done"
    bench.clock.forward(days=2)
    states, now = bench.records.all(), bench.clock()
    assert not happened(states, now - DAY)
    assert happened(states, now - WEEK)
    assert RUN not in picture(bench)
    assert RUN in picture(bench, WEEK)
    files = finished_work(bench.records, states, now - WEEK)
    assert set(files) == {f"runs/{RUN}/{n}" for n in ("00-request.md", "gate-3.patch")}


def found(tmp_path: Path, answer: dict[str, Any], *finished: str) -> list[str]:
    """What the checks say about this report."""
    (tmp_path / OVERVIEW).write_text(f"| {RUN} | US$1.20 | US$40.00 |")
    for name in finished:
        (tmp_path / "runs" / name).mkdir(parents=True, exist_ok=True)
    assert not list(form_problems(FACTORY.form("14-report"), answer))
    checks = load_checks(FACTORY, AUDITOR)
    assert checks is not None
    return [f.text for f in checks.check(CheckInput(answer, tmp_path, (), False))]


def test_a_right_report_passes(tmp_path: Path) -> None:
    assert found(tmp_path, ANSWER) == []
    assert found(tmp_path, {**ANSWER, "summary": "US$1.2 of US$40 is used."}) == []
    assert found(tmp_path, {**ANSWER, "goals": [GOAL]}, RUN) == []


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"points": [{**POINT, "run": "0099-x"}]}, "There is no run 0099-x"),
        ({"summary": "It cost US$7."}, "US$7 isn't in 14-overview.md"),
        ({"rules": [{**RULE, "where": "skills/x.md"}]}, "There is no file skills/x.md"),
        ({"goals": [GOAL]}, "must be under goals exactly when"),
    ],
)
def test_each_rule_for_the_report(
    tmp_path: Path, change: dict[str, Any], problem: str
) -> None:
    (text,) = found(tmp_path, {**ANSWER, **change})
    assert problem in text


def test_the_score_needs_the_problem_and_no_invention() -> None:
    checks = load_checks(FACTORY, AUDITOR)
    assert checks is not None
    right = {"kinds": ["waits too long"]}
    assert checks.score(right, ANSWER) == {"found": True, "calm": True}
    more = [POINT, {**POINT, "kind": "other"}, {**POINT, "kind": "limit raised"}]
    assert checks.score(right, {**ANSWER, "points": more})["calm"] is False
    assert checks.score({"kinds": []}, ANSWER) == {"found": True, "calm": False}


def test_the_histories_are_complete() -> None:
    sets = [load_cases(FACTORY, AUDITOR, name) for name in ("cases", "held-back")]
    cases = [case for loaded in sets for case in loaded.cases]
    assert len(cases) == 10
    assert sum(not case.right["kinds"] for case in cases) == 2
    assert all({OVERVIEW, "workflow.yaml"} <= case.files.keys() for case in cases)


@pytest.mark.parametrize("weekly", [False, True])
def test_a_report_goes_to_the_daily_issue(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, weekly: bool
) -> None:
    monkeypatch.setattr("factory.cli.utc_now", bench.clock)
    stand_in.write(str(bench.home / RULE["where"]), "# Builder\n")
    settings = bench.home / ".factory"
    (settings / "apps.yaml").write_text("apps: []\n")
    outputs = tmp_path / "outputs"

    def audit() -> str:
        outputs.write_text("")
        words = ["audit", "12", "--by", RAVI, "--outputs", str(outputs)]
        places = ["--home", str(bench.home), "--settings", str(settings)]
        places += ["--records", str(settings / "runs")]
        assert cli.main([*places, *words, *(["--weekly"] if weekly else [])]) == 0
        return outputs.read_text().strip().removeprefix("run=")

    assert audit() == ""
    bench.start()
    bench.go()
    run = audit()
    assert run.startswith("0012-audit-")
    bench.play({AUDITOR: [{"answer": ANSWER}]})
    said = bench.one_step(run)
    assert "One run waits." in said
    assert f"- **Waits too long**, `{RUN}`: It has waited" in said
    assert "1. `skills/builder/SKILL.md`: Run the tests first." in said
    assert "reach its goal" not in said
    assert bench.state(run).status == "done"
    # Its own runs are no news.
    assert run not in (bench.records.folder(run) / OVERVIEW).read_text()
