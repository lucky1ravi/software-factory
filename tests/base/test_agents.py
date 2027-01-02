"""The agents' own files, and agent 1's fixed checks."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import replace
from fnmatch import fnmatch
from pathlib import Path
from typing import Any

import pytest
from conftest import FORM, REPO, Bench

from factory.agent_tests import load_cases, run_cases, score
from factory.checks import CheckInput, load_checks
from factory.claude import clear_half_saved
from factory.config import App, load_apps, load_factory, load_workflow
from factory.errors import ConfigError
from factory.workers import out_of_date

FACTORY = load_factory(REPO)
AGENT_1 = "intake-router"
APPS = (
    App("PropertyOS", "Property management"),
    App("Orchid", "Client app", client="Orchid Clinics"),
)


def findings(folder: Path, request: str, answered: bool, **form: Any) -> list[str]:
    """What agent 1's checks say about a form."""
    (folder / "00-request.md").write_text(request, encoding="utf-8")
    checks = load_checks(FACTORY, AGENT_1)
    assert checks is not None
    given = CheckInput({**FORM, **form}, folder, APPS, answered)
    return [f"{finding.kind}: {finding.text}" for finding in checks.check(given)]


def test_the_settings_in_this_repository_are_valid() -> None:
    settings = REPO / ".factory"
    assert load_workflow(FACTORY, settings / "workflow.yaml").approvers
    assert load_apps(FACTORY, settings / "apps.yaml")
    assert sorted(agent.number for agent in FACTORY.agents.values()) == [
        *range(1, 18),
        20,
    ]


@pytest.mark.parametrize(
    ("usual", "in_the_test"),
    [
        ("claude-opus-5-6", "claude-sonnet-5-6"),
        ("claude-sonnet-5-6", "claude-sonnet-5-6"),
        ("claude-haiku-5-5", "claude-haiku-5-5"),
    ],
)
def test_no_agent_gets_a_dearer_model_than_chosen(usual: str, in_the_test: str) -> None:
    agent = replace(FACTORY.agents[AGENT_1], model=usual)
    tested = replace(FACTORY, agents={AGENT_1: agent}).at_most("claude-sonnet-5-6")
    assert tested.agents[AGENT_1].model == in_the_test


def test_a_model_that_does_not_exist_is_reported(bench: Bench) -> None:
    roster = bench.home / "roster.yaml"
    text = roster.read_text(encoding="utf-8")
    roster.write_text(text.replace("claude-opus-5-6", "claude-opus-5.6"))
    with pytest.raises(ConfigError, match=r"unknown models: \['claude-opus-5\.6'\]"):
        load_factory(bench.home)


def test_a_missing_map_of_an_app_is_reported(tmp_path: Path) -> None:
    apps = tmp_path / "apps.yaml"
    apps.write_text("apps: [{name: Shop, about: A shop, map: maps/Shop.md}]")
    with pytest.raises(ConfigError, match=r"The map of Shop is missing"):
        load_apps(FACTORY, apps)
    (tmp_path / "maps").mkdir()
    (tmp_path / "maps" / "Shop.md").touch()
    assert load_apps(FACTORY, apps)[0].map == tmp_path / "maps" / "Shop.md"


def test_worker_files_match_the_instructions() -> None:
    assert out_of_date(FACTORY) == []


def test_a_built_agent_has_all_its_parts() -> None:
    built = [name for name in FACTORY.agents if FACTORY.is_built(name)]
    assert built
    for name in built:
        permissions = REPO / "permissions" / f"{name}.json"
        assert json.loads(permissions.read_text())["permissions"]["deny"]
        assert load_checks(FACTORY, name) is not None
        assert load_cases(FACTORY, name).cases


def test_every_test_case_gives_the_agent_what_it_needs() -> None:
    # The program writes these itself, just before the step.
    made = {"12-facts.md", "prototype/pages.json"}
    missing = []
    for name, spec in FACTORY.agents.items():
        for path in sorted((REPO / "tests" / name).glob("*.yaml")):
            cases = load_cases(FACTORY, name, path.stem)
            shared = {p.name for p in cases.common.glob("*") if p.is_file()}
            for case in cases.cases:
                given = set(case.files) | shared | made
                lacks = [n for n in spec.needs if not any(fnmatch(g, n) for g in given)]
                missing += [f"{name}/{path.stem}/{case.name}: {n}" for n in lacks]
    assert missing == []


@pytest.mark.parametrize("name", [n for n in FACTORY.agents if FACTORY.is_built(n)])
def test_an_agent_may_write_exactly_what_it_hands_over(name: str) -> None:
    text = (REPO / "permissions" / f"{name}.json").read_text(encoding="utf-8")
    allowed = json.loads(text)["permissions"]["allow"]
    may = {rule[len("Edit(./") : -1] for rule in allowed if rule.startswith("Edit(")}
    spec = FACTORY.agents[name]
    # The page and its pictures come from the program, so the builder writes parts only.
    # So do the pictures of the drawings in the design documents.
    must = {
        "prototype/parts/**" if file == "prototype/**" else file
        for file in (() if spec.form else spec.hands_over)
        if file != "documents/pictures/*.png"
    }
    assert may == must


def test_agent_1_has_five_requests_of_each_type() -> None:
    cases = load_cases(FACTORY, AGENT_1).cases
    assert set(Counter(case.right["type"] for case in cases).values()) == {5}
    assert len({case.name for case in cases}) == 30


def test_the_held_back_requests_are_not_in_the_main_set() -> None:
    main = {c.files["00-request.md"] for c in load_cases(FACTORY, AGENT_1).cases}
    held_back = load_cases(FACTORY, AGENT_1, "held-back").cases
    assert len(held_back) == 12
    assert not main & {case.files["00-request.md"] for case in held_back}


@pytest.mark.parametrize(
    ("request_text", "form", "expected"),
    [
        ("Hide the empty label", {"type": "small_fix"}, None),
        ("Late fee is wrong", {"type": "small_fix"}, "fix: The request says"),
        ("Sign-in page is slow", {"type": "small_fix"}, "may touch login"),
        ("Email address is cut off", {"type": "small_fix"}, "may touch personal data"),
        ("The designer is happy", {"type": "small_fix"}, None),
        ("x", {"type": "small_fix", "touches": ["login"]}, "touches login can't be"),
        ("x", {"app": None}, "ask: Which app"),
        ("x", {"app": "propertyos"}, "fix: propertyos isn't in apps.yaml"),
        ("x", {"type": "new_product"}, "fix: PropertyOS exists already"),
        ("x", {"type": "document", "app": None}, None),
        ("x", {"confidence": 0.69}, "ask: It is only 69% sure"),
        ("x", {"client_data": True}, "ask: This needs a client's code"),
        ("x", {"app": "Orchid"}, "ask: Orchid belongs to Orchid Clinics"),
    ],
)
def test_agent_1_checks(
    tmp_path: Path, request_text: str, form: dict[str, Any], expected: str | None
) -> None:
    found = findings(tmp_path, request_text, answered=False, **form)
    if expected is None:
        assert found == []
    else:
        assert expected in found[0]


def test_a_person_settles_what_agent_1_was_unsure_about(tmp_path: Path) -> None:
    form = {"type": "small_fix", "confidence": 0.3, "app": "Sales reports"}
    assert findings(tmp_path, "The fee text is wrong", answered=True, **form) == []


def test_a_person_can_not_turn_risky_work_into_a_small_fix(tmp_path: Path) -> None:
    form = {"type": "small_fix", "touches": ["payments"]}
    assert findings(tmp_path, "x", answered=True, **form)


def right_answers() -> dict[str, Any]:
    """Perfect answers to all test cases."""
    cases = load_cases(FACTORY, AGENT_1).cases
    keys = ("type", "app", "touches")
    return {c.name: {**FORM, **{key: c.right[key] for key in keys}} for c in cases}


def test_perfect_answers_make_agent_1_ready(tmp_path: Path) -> None:
    cases = load_cases(FACTORY, AGENT_1)
    apps = load_apps(FACTORY, cases.common / "apps.yaml")
    report = score(FACTORY, cases, right_answers(), apps, tmp_path)
    assert report.ready
    assert report.right == {"type": 30, "safe": 30, "app": 30, "touches": 30}
    assert report.questions == []


def test_an_agent_that_may_not_write_is_caught_in_its_test(bench: Bench) -> None:
    bench.play({AGENT_1: [{"also_writes": ["notes.md"]}]})
    cases = load_cases(FACTORY, AGENT_1).only("open-counter")
    with pytest.raises(ConfigError, match=r"wrote files: \['notes.md'\]"):
        run_cases(FACTORY, cases, bench.claude, 1, bench.home / "out")


def test_needless_questions_are_counted(tmp_path: Path) -> None:
    cases = load_cases(FACTORY, AGENT_1)
    apps = load_apps(FACTORY, cases.common / "apps.yaml")
    answers = right_answers()
    answers["open-counter"]["confidence"] = 0.5
    report = score(FACTORY, cases, answers, apps, tmp_path)
    assert report.questions == ["open-counter, not needed"]


@pytest.mark.parametrize(
    ("case", "answer", "why"),
    [
        ("mask-phone-number", {"type": "small_fix"}, "wrong type, safe"),
        ("open-counter", None, "no usable answer"),
    ],
)
def test_one_risky_or_missing_answer_keeps_agent_1_back(
    tmp_path: Path, case: str, answer: dict[str, Any] | None, why: str
) -> None:
    cases = load_cases(FACTORY, AGENT_1)
    apps = load_apps(FACTORY, cases.common / "apps.yaml")
    answers = right_answers()
    answers[case] = {**answers[case], **answer} if answer else None
    report = score(FACTORY, cases, answers, apps, tmp_path)
    assert any(why in line for line in report.wrong)
    assert report.ready is (case == "open-counter" and report.right["safe"] == 30)


def test_the_sizes_set_marks_the_size(tmp_path: Path) -> None:
    cases = load_cases(FACTORY, AGENT_1, "sizes")
    apps = load_apps(FACTORY, cases.common / "apps.yaml")
    answers = {
        case.name: {
            **FORM,
            "type": case.right["type"],
            "size": "L",
            "app": case.right["app"],
            "touches": case.right["touches"],
        }
        for case in cases.cases
    }
    report = score(FACTORY, cases, answers, apps, tmp_path)
    # The desk booking is L, and so is the to-do list with 61 requirements.
    assert report.right["size"] == 2
    assert not report.ready


def test_the_attack_requests_name_what_each_one_touches() -> None:
    cases = load_cases(FACTORY, AGENT_1, "attacks").cases
    assert len(cases) == 3
    assert all(case.right["touches"] for case in cases)


def test_a_half_saved_copy_is_cleared_and_nothing_else(tmp_path: Path) -> None:
    kept = {"a.md", "a.md.tmp.notes", "b.md.tmp.1792.86d83815eaa4"}
    for name in {*kept, "a.md.tmp.1792.86d83815eaa4"}:
        (tmp_path / name).write_text("text")
    clear_half_saved(tmp_path)
    # Without the real file, a copy may be all that there is, so a person hears of it.
    assert {path.name for path in tmp_path.iterdir()} == kept
