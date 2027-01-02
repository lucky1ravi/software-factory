"""The plan of a large product: what the program checks, and what later runs read."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml
from conftest import RAVI, REPO, RUN, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, load_checks
from factory.cli import is_only_a_form, receive
from factory.commands import carry_out, read_command
from factory.config import load_factory
from factory.desk import Desk
from factory.github import NewRequest

PARTS = (
    "Goal",
    "Who uses it",
    "Releases",
    "Scope",
    "Terms",
    "Data",
    "Roles and rights",
    "Decisions",
    "Left out",
    "Open questions",
)
PLAN = "# Plan\n" + "".join(f"\n## {name}\nM1 M2 M3\n" for name in PARTS)


def module(name: str, release: int = 1, needs: tuple[str, ...] = ()) -> dict[str, Any]:
    return {
        "id": name,
        "name": name,
        "release": release,
        "size": "M",
        "depends_on": list(needs),
        "in": ["Candidates"],
        "out": ["Matching"],
        "done_when": ["A recruiter adds one."],
        "request": "Recruiters add candidates and see them in one list by status.",
    }


def problems(folder: Path, plan: str, *modules: dict[str, Any]) -> list[str]:
    (folder / "15-product-plan.md").write_text(plan)
    (folder / "15-modules.yaml").write_text(yaml.safe_dump({"modules": list(modules)}))
    checks = load_checks(load_factory(REPO), "product-planner")
    assert checks
    given = CheckInput({"status": "done"}, folder, (), False)
    return [finding.text for finding in checks.check(given)]


def test_a_whole_plan_passes(tmp_path: Path) -> None:
    assert problems(tmp_path, PLAN, module("M1"), module("M2", 2, ("M1",))) == []


def test_missing_parts_and_a_wrong_order_are_found(tmp_path: Path) -> None:
    said = problems(
        tmp_path,
        PLAN.replace("## Terms\nM1 M2 M3\n", ""),
        module("M1", 1, ("M2",)),
        module("M2", 2, ("M1",)),
        {**module("M3"), "size": "L", "request": "Do it."},
    )
    text = "\n".join(said)
    assert '"## Terms"' in text
    assert "M1 depends on M2, which comes in a later release." in text
    assert "M1 depends on itself" in text
    assert "M3 must have size S or M" in text and "M3 needs a request" in text


CUT_PLAN = PLAN.replace("## Releases", "## Milestones")


def cut(name: str, *built: str, needs: tuple[str, ...] = ()) -> dict[str, Any]:
    made = {**module(name, needs=needs), "requirements": list(built)}
    del made["release"]
    return made


def test_a_cut_gives_every_written_requirement_one_milestone(tmp_path: Path) -> None:
    written = "".join(f"### REQ-{n}: Thing {n}\n\nText.\n\n" for n in (1, 2, 3))
    (tmp_path / "02-prd.md").write_text(f"## Requirements\n\n{written}")
    good = (cut("M1", "REQ-1", "REQ-2"), cut("M2", "REQ-3", needs=("M1",)))
    assert problems(tmp_path, CUT_PLAN, *good) == []
    # A milestone is its own release, so the plan lists milestones and no releases.
    assert '"## Milestones"' in "\n".join(problems(tmp_path, PLAN, *good))
    dropped = (cut("M1", "REQ-1"), cut("M2", "REQ-3"))
    assert "No module builds REQ-2." in "\n".join(
        problems(tmp_path, CUT_PLAN, *dropped)
    )
    twice = (cut("M1", "REQ-1", "REQ-2"), cut("M2", "REQ-2", "REQ-3", "REQ-9"))
    said = "\n".join(problems(tmp_path, CUT_PLAN, *twice))
    assert "More than one module builds REQ-2 (M1 and M2)." in said
    assert "02-prd.md doesn't have: REQ-9." in said
    circle = (
        cut("M1", "REQ-1", needs=("M2",)),
        cut("M2", "REQ-2", "REQ-3", needs=("M1",)),
    )
    said = "\n".join(problems(tmp_path, CUT_PLAN, *circle))
    assert "M1 depends on itself" in said and "none can be built first" in said
    # Requirements that didn't settle the list of what every product has: the cut
    # adds nothing from it, so the plan needs no part about it.
    shutil.copy(REPO / ".factory" / "product-standard.md", tmp_path)
    assert problems(tmp_path, CUT_PLAN, *good) == []
    (tmp_path / "product-standard.md").unlink()
    none = (cut("M1", "REQ-1", "REQ-2", "REQ-3"), {**cut("M2"), "size": "L"})
    said = "\n".join(problems(tmp_path, CUT_PLAN, *none))
    assert 'M2 needs a list under "requirements"' in said and "size" not in said


def test_the_size_of_the_product_sets_the_number_of_milestones(tmp_path: Path) -> None:
    written = "".join(f"### REQ-{n}: Thing {n}\n\nText.\n\n" for n in range(1, 5))
    (tmp_path / "02-prd.md").write_text(f"## Requirements\n\n{written}")
    (tmp_path / "cut-size.yaml").write_text("requirements: 4\nleast: 1\nmost: 2\n")
    four = [cut("M1", "REQ-1"), cut("M2", "REQ-2"), cut("M3", "REQ-3", "REQ-4")]
    said = "\n".join(problems(tmp_path, CUT_PLAN, *four))
    assert "is cut into 1 to 2 milestones, and this plan has 3" in said
    assert (
        problems(
            tmp_path, CUT_PLAN, cut("M1", "REQ-1", "REQ-2"), cut("M2", "REQ-3", "REQ-4")
        )
        == []
    )
    # With a reason it passes, and the person reads the reason before they approve.
    listed = {"why_this_many": "Four offices go live one by one.", "modules": four}
    (tmp_path / "15-modules.yaml").write_text(yaml.safe_dump(listed))
    checks = load_checks(load_factory(REPO), "product-planner")
    assert checks
    found = checks.check(CheckInput({"status": "done"}, tmp_path, (), False))
    assert [(one.kind, one.text) for one in found] == [
        (
            "note",
            "Assumption: The plan has 3 milestones, where a product of this size "
            "gets 1 to 2: Four offices go live one by one.",
        )
    ]


def test_a_plan_looked_at_again_keeps_what_is_built(tmp_path: Path) -> None:
    (tmp_path / "product-plan.md").write_text(PLAN)
    (tmp_path / "earlier-work.md").write_text("## Shop M1: sign-in\n\n## Fix a typo\n")
    said = "\n".join(problems(tmp_path, PLAN, module("M2")))
    assert "M1 is built already" in said and '"## Changed since the last plan"' in said
    changed = PLAN + "\n## Changed since the last plan\nNothing\n"
    assert problems(tmp_path, changed, module("M1")) == []


def test_a_request_that_says_plan_first_goes_to_the_planner(
    bench: Bench, tmp_path: Path
) -> None:
    body = "### Which app is it about?\n\nPropertyOS\n\n### Plan first\n\nyes"
    request = NewRequest(42, "Big product", body, RAVI, "a test")
    desk = Desk(bench.engine.flow, bench.engine, bench.people, bench.records)
    run, _ = receive(desk, request, tmp_path / "step")
    state = bench.state(run)
    assert (state.type, state.app) == ("plan", "PropertyOS")
    assert [step.name for step in state.route] == ["product-planner", "gate-1"]


def test_an_approved_plan_is_read_by_later_runs(bench: Bench) -> None:
    bench.engine.start_duty(
        RUN, "plan", {"00-request.md": "# Big\n"}, RAVI, "PropertyOS"
    )
    folder = bench.records.folder(RUN)
    (folder / "15-product-plan.md").write_text(PLAN)
    state = bench.records.load(RUN)
    state.position = 1
    bench.engine.flow.settle(state, folder)
    bench.records.save(state)
    found = read_command("/approve gate-1")
    assert found
    carry_out(bench.people, RUN, RAVI, found)
    assert bench.records.memory("PropertyOS").read_text() == PLAN
    bench.play({}, type="small_fix")
    bench.start("0043-next")
    bench.go("0043-next")
    assert bench.records.folder("0043-next").joinpath("product-plan.md").is_file()


def test_every_case_file_has_the_pass_marks_that_its_report_reads() -> None:
    """A wrong key shows up only after real sessions are paid for."""
    factory = load_factory(REPO)
    for path in sorted((REPO / "tests").glob("*/*.yaml")):
        agent = path.parent.name
        if agent not in factory.agents:
            continue
        cases = load_cases(factory, agent, path.stem)
        if not is_only_a_form(factory, cases):
            assert set(cases.ready_when) == {"known", "wrong"}, path


def test_the_plan_of_a_new_product_is_read_by_the_run_that_creates_it(
    bench: Bench,
) -> None:
    asked = (
        "# Big\n\n### New app name\n\nBench Tracker\n\n"
        "### New app kind\n\nWeb app with sign-in and a database\n"
    )
    bench.engine.start_duty(RUN, "plan", {"00-request.md": asked}, RAVI, None)
    folder = bench.records.folder(RUN)
    (folder / "15-product-plan.md").write_text(PLAN)
    state = bench.records.load(RUN)
    state.position = 1
    bench.engine.flow.settle(state, folder)
    bench.records.save(state)
    found = read_command("/approve gate-1")
    assert found
    carry_out(bench.people, RUN, RAVI, found)
    assert bench.records.memory("Bench Tracker").read_text() == PLAN
    bench.play({}, type="new_product", app=None)
    bench.start("0043-next")
    (bench.records.folder("0043-next") / "00-request.md").write_text(asked)
    bench.go("0043-next")
    assert bench.records.folder("0043-next").joinpath("product-plan.md").is_file()
