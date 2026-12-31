"""The plan of a whole product settles the list of what every product has, once.

Every point that counts gets one home, and a module's own run settles only its share.
For an app that exists, the same table says what the app has and what it lacks.
"""

from __future__ import annotations

import re
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import RAVI, REPO, RUN, Bench
from test_earlier import put
from test_planner import PLAN, module
from test_standard_settled import BRIEF, LIST, PRD, changed, fixes

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.config import load_factory
from factory.documents import POINT
from factory.standard import Point, homes, module_of, read_standard, share_of

FACTORY = load_factory(REPO)
IN_A_RUN = "product-standard.md"
REQUEST = "# Shared lists\nA to-do list for friends. People sign in on any device.\n"
KIND = """
## Kind of product
| Word | Is it? | From |
| --- | --- | --- |
| accounts | Yes | 00-request.md, "People sign in on any device" |
| public | Yes | Assumed |
| sells | No | Assumed |
"""
HOMES = """
## Standard
| Point | Where | Note |
| --- | --- | --- |
| S-1 | M1 | Its questions ask who uses it |
| S-2 | M1 | |
| S-3, S-6 | Later | |
| S-4 | M2 | |
"""
MAP = (
    "# Shared lists\n\nAn admin invites people by email.\n"
    "Sign-in runs through the account service of the company.\n"
)
SHOWN = 'code-map.md, "An admin invites people by email"'
REPORT = f"""
## Standard

### Accounts
| Point | The app today | Shown by |
| --- | --- | --- |
| S-1: who uses it | Has it | {SHOWN} |
| S-2: a way back for a forgotten password | Missing: M1 adds it | |
| S-3: sign in with Google | Its own way: people sign in with the company's account \
| code-map.md, "Sign-in runs through the account service" |
| S-4: who may join | Can't tell: the map doesn't say who may invite | |
| S-6: save a list as a file | Doesn't apply: the app keeps no lists at all | |
"""
# What an app answers now to a point that asks a question.
TODAY = f"| S-4: who may join | Today: by invitation only | {SHOWN} |"


def brings(name: str, *points: str, **more: Any) -> dict[str, Any]:
    return {**module(name, **more), "standard": list(points)}


FIRST, SECOND = brings("M1", "S-1", "S-2"), brings("M2", "S-4", release=2)


def findings(
    folder: Path, plan: str, *modules: dict[str, Any], kind: str = "fix", **files: Any
) -> list[str]:
    """What the planner's check says about a plan whose run has the list."""
    given = {IN_A_RUN: LIST, "00-request.md": REQUEST, "15-product-plan.md": plan}
    given["15-modules.yaml"] = yaml.safe_dump({"modules": list(modules)})
    for name, text in (given | files).items():
        if text is not None:
            (folder / name).write_text(text, encoding="utf-8")
    checks = load_checks(FACTORY, "product-planner")
    assert checks is not None
    found = checks.check(CheckInput({"status": "done"}, folder, (), False))
    return [finding.text for finding in found if finding.kind == kind]


def test_a_plan_that_gives_every_point_a_home_passes(tmp_path: Path) -> None:
    assert findings(tmp_path, PLAN + KIND + HOMES, FIRST, SECOND) == []


def test_what_a_plan_assumes_about_the_product_goes_to_the_person(
    tmp_path: Path,
) -> None:
    notes = findings(tmp_path, PLAN + KIND + HOMES, FIRST, SECOND, kind="note")
    assert notes == [
        "Assumption: Kind of product: is open to everybody: Yes",
        "Assumption: Kind of product: takes money: No",
    ]


def test_a_plan_of_a_run_without_the_list_passes_as_before(tmp_path: Path) -> None:
    files: dict[str, Any] = {IN_A_RUN: None}
    assert findings(tmp_path, PLAN, module("M1"), **files) == []


@pytest.mark.parametrize(
    ("old", "new", "said"),
    [
        (KIND, "", '15-product-plan.md needs a table under "## Kind of product"'),
        (HOMES, "", '15-product-plan.md needs a table under "## Standard"'),
        ("| S-4 | M2 | |\n", "", 'have no row under "## Standard": S-4. Give'),
        ("| S-4 | M2 |", "| S-4 | M9 |", "names M9, which isn't a module in"),
        ("| S-2 | M1 |", "| S-2 | Later |", 'S-2 under "## Standard" can\'t wait'),
        ("S-6 | Later", "S-6 | Doesn't apply", '"Doesn\'t apply" needs the reason'),
        ("| S-4 | M2 |", "| S-4 | Missing |", 'says "Missing" and names no module'),
        ("| S-4 | M2 |", "| S-4 | Soon |", 'says "Soon". It needs one of: a module'),
        ("| S-2 | M1 | |", "| S-2 | M1 | |\n| S-2 | M2 | |", "S-2 under"),
        ("| S-2 | M1 | |", "| S-2 | M1 | |\n| S-5 | M1 | |", "names S-5, which counts"),
        ("| S-4 | M2 |", "| S-4 | Taken out |", "It needs a file and the exact"),
        ("| S-4 | M2 | |", "| M2 | S-4 | |", "starts with a point, such as S-13"),
    ],
)
def test_a_point_without_a_true_home_goes_back(
    tmp_path: Path, old: str, new: str, said: str
) -> None:
    plan = changed(PLAN + KIND + HOMES, old, new)
    found = "\n".join(findings(tmp_path, plan, FIRST, SECOND))
    assert said in found, found


def test_only_the_person_takes_out_what_every_product_has(tmp_path: Path) -> None:
    mine = '00-request.md, "People sign in on any device"'
    taken_out = f"| S-2 | Taken out | {mine} |"
    plan = changed(PLAN + KIND + HOMES, "| S-2 | M1 | |", taken_out)
    assert findings(tmp_path, plan, brings("M1", "S-1"), SECOND) == []


def test_a_module_lists_the_points_that_the_plan_gives_it(tmp_path: Path) -> None:
    plan = PLAN + KIND + HOMES
    found = "\n".join(findings(tmp_path, plan, brings("M1", "S-1", "S-4"), SECOND))
    assert '15-modules.yaml: M1 must list S-2 under "standard"' in found
    assert '15-modules.yaml: M1 lists S-4 under "standard", but' in found
    found = "\n".join(findings(tmp_path, plan, FIRST, brings("M2", "S-9", release=2)))
    assert "M2 needs a list of points of product-standard.md" in found


def test_a_report_on_an_app_says_what_it_has_and_what_it_lacks(tmp_path: Path) -> None:
    files = {"code-map.md": MAP}
    assert findings(tmp_path, PLAN + KIND + REPORT, brings("M1", "S-2"), **files) == []
    given = homes(PLAN + KIND + REPORT)
    assert given == {"S-1": "", "S-2": "M1", "S-3": "", "S-4": "", "S-6": ""}


OWN_WAY = "Its own way: people sign in with the company's account"
UNKNOWN = "Can't tell: the map doesn't say who may invite"


@pytest.mark.parametrize(
    ("old", "new", "said"),
    [
        (SHOWN, "", "needs the file and the exact words that show it"),
        (SHOWN, 'code-map.md, "People reset a password"', "isn't in code-map.md"),
        (SHOWN, '15-product-plan.md, "Goal"', "isn't a file that shows what the app"),
        (OWN_WAY, "Its own way", '"Its own way" needs what the app does instead'),
        (UNKNOWN, "Can't tell", "needs what somebody would have to look at"),
        (f"{UNKNOWN} | |", "Today | |", '"Today" needs the answer that the app gives'),
        (f"{UNKNOWN} | |", "Today: by invitation | |", "needs the file and the exact"),
    ],
)
def test_what_an_app_has_is_shown_and_not_guessed(
    tmp_path: Path, old: str, new: str, said: str
) -> None:
    plan = changed(PLAN + KIND + REPORT, old, new)
    files = {"code-map.md": MAP}
    found = "\n".join(findings(tmp_path, plan, brings("M1", "S-2"), **files))
    assert said in found, found


def test_a_question_is_answered_by_what_the_app_does_today(tmp_path: Path) -> None:
    row = "| S-4: who may join | Can't tell: the map doesn't say who may invite | |"
    plan = changed(PLAN + KIND + REPORT, row, TODAY)
    files = {"code-map.md": MAP}
    assert findings(tmp_path, plan, brings("M1", "S-2"), **files) == []
    # It is no gap, so no module brings it.
    assert (homes(plan) or {}).get("S-4") == ""


def test_an_app_that_lacks_nothing_needs_no_module(tmp_path: Path) -> None:
    whole = changed(REPORT, "Missing: M1 adds it | |", f"Has it | {SHOWN} |")
    files: dict[str, Any] = {"code-map.md": MAP}
    assert findings(tmp_path, PLAN + KIND + whole, **files) == []
    # Without the list, a plan without modules is no plan.
    older = tmp_path / "older"
    older.mkdir()
    files[IN_A_RUN] = None
    found = findings(older, PLAN, **files)
    assert "15-modules.yaml needs at least one module, and each id once." in found


@pytest.mark.parametrize(
    ("title", "wanted"),
    [
        ("# Shared lists M2: invitations", "M2"),
        ("Shared lists m12", "M12"),
        ("M3: candidates", "M3"),
        ("# Shared lists", ""),
        ("# Shared lists: move M2 to the next release", ""),
        ("# Another app M2: invitations", ""),
        ("# Make it faster", ""),
    ],
)
def test_a_modules_run_is_known_by_its_title(title: str, wanted: str) -> None:
    assert module_of(f"{title}\n\nM7 comes later.", ["Shared lists", "Lists"]) == wanted


def a_module(folder: Path, title: str, plan: str | None = PLAN + KIND + HOMES) -> None:
    (folder / "00-request.md").write_text(f"# {title}\n\nPlease.\n", encoding="utf-8")
    if plan is not None:
        (folder / "product-plan.md").write_text(plan, encoding="utf-8")


def test_a_module_gets_the_share_that_the_plan_gives_it(tmp_path: Path) -> None:
    a_module(tmp_path, "Shared lists M1: sign-in")
    assert share_of(tmp_path, ["Shared lists"]) == frozenset({"S-1", "S-2"})
    a_module(tmp_path, "Shared lists M3: later")
    assert share_of(tmp_path, ["Shared lists"]) == frozenset()
    # Any other request, and a plan from before the list, bind nobody.
    a_module(tmp_path, "Shared lists: a faster search")
    assert share_of(tmp_path, ["Shared lists"]) is None
    a_module(tmp_path, "Shared lists M1: sign-in", PLAN)
    assert share_of(tmp_path, ["Shared lists"]) is None
    (tmp_path / "product-plan.md").unlink()
    assert share_of(tmp_path, ["Shared lists"]) is None


KIND_FROM_THE_PLAN = (
    "| accounts | Yes | product-plan.md |\n"
    "| public | Yes | product-plan.md |\n"
    "| sells | No | product-plan.md |"
)


def of_a_module(prd: str) -> str:
    """Requirements for the module that brings the forgotten password, and no more."""
    start, end = prd.index("| accounts | Yes |"), prd.index("\n\n## Targets")
    prd = prd[:start] + KIND_FROM_THE_PLAN + prd[end:]
    return changed(prd, "- Standard: S-4\n", "")


def as_module(folder: Path, kind: str, **files: Any) -> list[str]:
    """What the analyst has to correct in the run of M2, which brings only S-4."""
    plan = changed(PLAN + KIND + HOMES, "| S-2 | M1 |", "| S-2 | M2 |")
    plan = changed(plan, "| S-4 | M2 |", "| S-4 | M1 |")
    (folder / "product-plan.md").write_text(plan, encoding="utf-8")
    given = {"request": "# M2: a way back\n\nPlease.\n", "intake": f"type: {kind}\n"}
    return fixes(folder, **(given | files))


@pytest.mark.parametrize("kind", ["new_product", "change"])
def test_a_module_settles_its_share_and_nothing_else(tmp_path: Path, kind: str) -> None:
    prd = of_a_module(PRD)
    # REQ-1 quotes the first request, which this module's own request isn't.
    prd = changed(prd, '00-request.md, "A to-do list for me and my friends"', "x")
    prd = changed(prd, "- Source: x", '- Source: 00-answers.md, "Only by invitation"')
    assert as_module(tmp_path, kind, prd=prd) == []
    # S-1, S-3, S-4 and S-6 belong to other modules, so no row and no question.
    lean = prd[: prd.index("## Standard")] + prd[prd.index("## Out of scope") :]
    lean = changed(lean, "- Standard: S-6\n", "")
    assert as_module(tmp_path, kind, prd=lean) == []
    gap = changed(lean, "- Standard: S-2\n", '- Source: 00-answers.md, "4: Save"\n')
    said = "\n".join(as_module(tmp_path, kind, prd=gap))
    assert "are this module's share in product-plan.md and aren't settled: S-2." in said


def test_a_module_keeps_the_kind_of_product_of_the_plan(tmp_path: Path) -> None:
    prd = of_a_module(PRD)
    prd = changed(prd, '00-request.md, "A to-do list for me and my friends"', "x")
    prd = changed(prd, "- Source: x", '- Source: 00-answers.md, "Only by invitation"')
    other = changed(prd, "| sells | No | product-", "| sells | Yes | product-")
    said = "\n".join(as_module(tmp_path, "change", prd=other))
    assert '"sells" under "## Kind of product" says otherwise than the approved' in said


def test_a_modules_questions_ask_only_its_share(tmp_path: Path) -> None:
    start, end = BRIEF.index("| accounts | Yes |"), BRIEF.index("\n\n## Standard")
    brief = BRIEF[:start] + KIND_FROM_THE_PLAN + BRIEF[end:]
    # M1 is given S-4 here, which the person decides. Nothing else is its own.
    brief = changed(brief, "| S-1 | Questions 1 and 2 |\n", "")
    brief = changed(brief, "| S-3, S-6 | Question 4 |\n", "")
    files = {"request": "# M1: who may join\n\nPlease.\n", "intake": "type: change\n"}
    plan = changed(PLAN + KIND + HOMES, "| S-2 | M1 |", "| S-2 | M2 |")
    plan = changed(plan, "| S-4 | M2 |", "| S-4 | M1 |")
    plan = changed(plan, "| S-1 | M1 |", "| S-1 | M2 |")
    (tmp_path / "product-plan.md").write_text(plan, encoding="utf-8")
    assert fixes(tmp_path, "needs_answer", brief=brief, **files) == []
    silent = changed(brief, "| S-4 | Question 3 |\n", "| S-3 | Question 3 |\n")
    said = "\n".join(fixes(tmp_path, "needs_answer", brief=silent, **files))
    assert "they are this module's share in product-plan.md: S-4. Ask each one" in said


def test_a_change_that_is_no_module_settles_nothing(tmp_path: Path) -> None:
    (tmp_path / "product-plan.md").write_text(PLAN + KIND + HOMES, encoding="utf-8")
    files = {"request": "# Shared lists: a faster search\n", "intake": "type: change\n"}
    # The plan gives S-2 to a module, but this run is none of its modules.
    lean = PRD[: PRD.index("## Standard")] + PRD[PRD.index("## Out of scope") :]
    lean = changed(lean, "- Standard: S-2\n", '- Source: 00-answers.md, "3: Only"\n')
    said = fixes(tmp_path, prd=lean, **files)
    assert not any("product-standard.md" in one for one in said), said


def test_a_plan_keeps_a_copy_of_the_list_from_its_start(bench: Bench) -> None:
    bench.engine.start_duty(RUN, "plan", {"00-request.md": "# Big\n"}, RAVI, None)
    assert IN_A_RUN in bench.files()
    folder = bench.plan().folder
    assert folder is not None
    assert (folder.work / IN_A_RUN).is_file()
    assert read_standard(folder.work / IN_A_RUN).points


def test_a_plan_from_before_the_list_gets_it_when_it_is_sent_back(bench: Bench) -> None:
    bench.engine.start_duty(RUN, "plan", {"00-request.md": "# Big\n"}, RAVI, None)
    (bench.records.folder(RUN) / IN_A_RUN).unlink()
    bench.people._give_the_list(bench.state(), "architect")
    assert IN_A_RUN not in bench.files()
    bench.people._give_the_list(bench.state(), "product-planner")
    assert IN_A_RUN in bench.files()


def test_a_plan_for_an_app_sees_what_finished_work_did(bench: Bench) -> None:
    put(bench.records, "0001-a", "done", "PropertyOS", "# PropertyOS M1: sign-in\n")
    bench.engine.start_duty(
        RUN, "plan", {"00-request.md": "# Big\n"}, RAVI, "PropertyOS"
    )
    folder = bench.plan().folder
    assert folder is not None
    told = (folder.work / "earlier-work.md").read_text(encoding="utf-8")
    assert "## PropertyOS M1: sign-in" in told and "Rule of 0001-a" in told


# The factory's own list, as every plan run gets it.
REAL = read_standard(REPO / ".factory" / IN_A_RUN)
TOOL_SHED = REPO / "tests" / "product-planner" / "common" / "tool-shed" / "code-map.md"
FROM_THE_MAP = {
    "accounts": 'code-map.md, "People sign in with their email address"',
    "messages": 'code-map.md, "the app sends three"',
    "files": 'code-map.md, "which a tool keeper uploads"',
}
THE_APP_TODAY = {
    "S-13": ("Missing: M1", ""),
    "S-51": ("Missing: M2", ""),
    "S-14": (
        "Its own way: the admin pages open only from one computer",
        'code-map.md, "they open only from the computer in the club house"',
    ),
    "S-72": ("Has it", 'code-map.md, "After 5 wrong passwords in a row"'),
}


def whole_plan(yes: dict[str, str], rows: Callable[[Point], tuple[str, str]]) -> str:
    """A plan that settles the real list, with a small table for each of its areas."""
    kind = "\n## Kind of product\n| Word | Is it? | From |\n| --- | --- | --- |\n"
    for word in REAL.words:
        if word != "every":
            said = f"Yes | {yes[word]}" if word in yes else "No | Assumed"
            kind += f"| {word} | {said} |\n"
    text = PLAN + kind + "\n## Standard\nWhat the person should take from it.\n"
    counting = REAL.for_product(list(yes))
    for area in REAL.areas:
        if own := [point for point in counting if point.area == area]:
            text += f"\n### {area}\n| Point | Where | Note |\n| --- | --- | --- |\n"
            for point in own:
                how, note = rows(point)
                text += f"| {point.number}: in everyday words | {how} | {note} |\n"
    return text


def test_a_report_on_a_made_up_app_settles_the_factorys_own_list(
    tmp_path: Path,
) -> None:
    unseen = ("Can't tell: the map says nothing about it", "")
    plan = whole_plan(FROM_THE_MAP, lambda p: THE_APP_TODAY.get(p.number, unseen))
    files: dict[str, Any] = {"code-map.md": TOOL_SHED.read_text(encoding="utf-8")}
    files[IN_A_RUN] = None
    shutil.copyfile(REPO / ".factory" / IN_A_RUN, tmp_path / IN_A_RUN)
    gaps = brings("M1", "S-13"), brings("M2", "S-51")
    assert findings(tmp_path, plan, *gaps, **files) == []
    # However long the list gets: every point that counts has a row, area by area.
    counting = REAL.for_product(list(FROM_THE_MAP))
    assert set(homes(plan) or {}) == {point.number for point in counting}
    assert plan.count("\n### ") == len({point.area for point in counting})
    silent = changed(
        plan, "| S-29: in everyday words | Can't tell: the map says", "| x |"
    )
    found = "\n".join(findings(tmp_path, silent, *gaps, **files))
    assert 'have no row under "## Standard": S-29. Give' in found
    guessed = changed(plan, "After 5 wrong passwords in a row", "A code by SMS")
    found = "\n".join(findings(tmp_path, guessed, *gaps, **files))
    assert '"A code by SMS" isn\'t in code-map.md' in found


def test_a_plan_for_customer_companies_that_sells_settles_the_factorys_own_list(
    tmp_path: Path,
) -> None:
    said = '00-request.md, "People sign in on any device"'
    words = ("accounts", "customers", "sells", "messages", "services")
    yes = dict.fromkeys(words, said)
    homes_ = {"always": "M1", "asked": "M2", "offered": "Later"}
    plan = whole_plan(yes, lambda point: (homes_[point.kind], ""))
    counting = REAL.for_product(list(yes))
    assert {"S-2", "S-13", "S-38", "S-67"} <= {point.number for point in counting}
    first = brings("M1", *(p.number for p in counting if p.kind == "always"))
    second = brings("M2", *(p.number for p in counting if p.kind == "asked"))
    shutil.copyfile(REPO / ".factory" / IN_A_RUN, tmp_path / IN_A_RUN)
    files: dict[str, Any] = {IN_A_RUN: None}
    assert findings(tmp_path, plan, first, second, **files) == []
    late = changed(plan, "| S-38: in everyday words | M1 |", "| S-38: x | Later |")
    found = "\n".join(findings(tmp_path, late, first, second, **files))
    assert 'S-38 under "## Standard" can\'t wait for later' in found
    assert '15-modules.yaml: M1 lists S-38 under "standard", but' in found


def test_the_real_claude_gets_the_request_that_the_button_writes() -> None:
    cases = load_cases(FACTORY, "product-planner", "standard")
    assert [case.name for case in cases.cases] == ["workshop-desk", "tool-shed"]
    assert cases.grader and all(case.right["known"] for case in cases.cases)
    assert {case.right["document"] for case in cases.cases} == {"15-product-plan.md"}
    numbers = {point.number for point in REAL.points}
    named = {n for case in cases.cases for n in POINT.findall(str(case.right))}
    assert named and named <= numbers
    asked = cases.cases[1].files["00-request.md"]
    card = REPO / "web" / "src" / "features" / "products" / "CompareCard.tsx"
    written = card.read_text(encoding="utf-8")
    title = re.search(r"title: `(.+?)`", written)
    first = re.search(r"^\s+`(Compare .+)`,$", written, re.MULTILINE)
    others = re.findall(r'^\s+"(.+)",$', written, re.MULTILINE)
    assert title and first and len(others) == 2
    for words in (title[1], first[1], *others):
        assert words.replace("${app}", "Tool Shed") in asked, words
    assert "### Plan first\n\nyes" in asked
