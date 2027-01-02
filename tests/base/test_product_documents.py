"""One set of documents for a product that is built in milestones."""

from __future__ import annotations

from pathlib import Path

import yaml
from conftest import REPO

from factory import (
    additions,
    decisions,
    design_set,
    documents,
    journey,
    milestones,
    papers,
    product,
)
from factory.checks import CheckInput, load_checks
from factory.config import load_factory
from factory.records import Records
from factory.routes import RouteStep
from factory.state import Approval, Attempt, RunState

WHOLE = """# Requirements

## Goal
A desk for tasks.

## Requirements

### REQ-1: Sign in
- Screen: yes
- REQ-1.a: Given a person, when they sign in, then they are in.

### REQ-2: Share a task
- Screen: yes
- REQ-2.a: Given a task, when it is shared, then the other person sees it.

## Out of scope
- Teams.
"""
PLAN = {
    "modules": [
        {"id": "M1", "name": "Base", "requirements": ["REQ-1"], "request": "x"},
        {
            "id": "M2",
            "name": "Sharing",
            "requirements": ["REQ-2"],
            "depends_on": ["M1"],
            "done_when": ["A person shares a task."],
            "request": "y",
        },
    ]
}


def run(records: Records, run_id: str, title: str, route: list[RouteStep]) -> RunState:
    state = RunState(run_id, "ann", "2026-01-01", "test", 40, 360, route)
    state.app, state.type = "Task Desk", "change"
    records.save(state)
    (records.folder(run_id) / "00-request.md").write_text(f"# {title}\n\nText.\n")
    return state


def the_product(tmp_path: Path) -> Records:
    """A product whose run ended after its design, with its documents kept."""
    records = Records(tmp_path)
    ends = [RouteStep("gate", "gate-1"), RouteStep("gate", "gate-2")]
    state = run(records, "0001-whole", "A desk for tasks", ends)
    folder = records.folder("0001-whole")
    (folder / "02-prd.md").write_text(WHOLE)
    (folder / "15-modules.yaml").write_text(yaml.safe_dump(PLAN))
    (folder / "prototype").mkdir()
    (folder / "prototype" / "index.html").write_text("<p>whole</p>")
    (folder / "05-architecture.md").write_text("# Design\n\n## Parts\nOne.\n")
    (folder / "adr").mkdir()
    (folder / "adr" / "0001-database.md").write_text("# One database\n")
    kept = milestones.kept(records, "Task Desk")
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(yaml.safe_dump(PLAN))
    state.position, state.status = 2, "done"
    assert product.ended(records, state, folder) == [
        "its documents are now the documents of Task Desk"
    ]
    return records


def test_a_milestone_gets_the_products_documents(tmp_path: Path) -> None:
    records = the_product(tmp_path)
    kept = product.store(records, "Task Desk")
    assert (kept / "02-prd.md").read_text() == WHOLE
    assert (kept / "prototype" / "index.html").is_file()
    run(records, "0002-m2", "Task Desk M2: Sharing", [])
    folder = records.folder("0002-m2")
    assert product.give(records, "Task Desk", "M2", folder)
    # All requirements to read, and the prototype and the design to go on with.
    assert (folder / "product" / "02-prd.md").read_text() == WHOLE
    assert (folder / "prototype" / "index.html").read_text() == "<p>whole</p>"
    assert (folder / "05-architecture.md").is_file()
    assert not (folder / "02-prd.md").exists()
    about = (folder / "product" / "milestone.md").read_text()
    assert "builds milestone M2 of Task Desk" in about
    assert "- REQ-2: Share a task" in about and "- M1: Base" in about
    assert "- M1: Base (REQ-1)" in about
    assert product.asked(folder) == ["REQ-2"]
    # A product without kept documents gives nothing.
    assert not product.give(records, "Other", "M1", folder)


def test_a_finished_milestone_writes_into_the_one_set(tmp_path: Path) -> None:
    records = the_product(tmp_path)
    state = run(records, "0002-m2", "Task Desk M2: Sharing", [])
    folder = records.folder("0002-m2")
    product.give(records, "Task Desk", "M2", folder)
    (folder / "02-prd.md").write_text(
        "## Requirements\n\n### REQ-2: Share a task\n- Screen: yes\n"
        "- REQ-2.a: Given a task, when it is shared, then both see it.\n\n"
        "### REQ-3: Stop sharing\n- Screen: yes\n\n"
        "## Changed for the product\n- REQ-3: new.\n"
    )
    (folder / "prototype" / "index.html").write_text("<p>whole, and sharing</p>")
    (folder / "adr" / "0002-links.md").write_text("# Links\n")
    state.status = "done"
    said = product.ended(records, state, folder)
    # What it added is on its own list, so the next milestones know whose it is.
    plan = yaml.safe_load(milestones.kept(records, "Task Desk").read_text())
    lists = {one["id"]: one["requirements"] for one in plan["modules"]}
    assert lists == {"M1": ["REQ-1"], "M2": ["REQ-2", "REQ-3"]}
    assert "the requirements of Task Desk now have what M2 changed" in said
    kept = product.store(records, "Task Desk")
    whole = (kept / "02-prd.md").read_text()
    # One document still: REQ-1 as it was, REQ-2 as M2 left it, REQ-3 after it.
    assert whole.count("### REQ-") == 3 and "then they are in" in whole
    assert "then both see it" in whole and "the other person sees it" not in whole
    assert whole.index("### REQ-3") < whole.index("## Out of scope")
    assert "Changed for the product" not in whole
    assert (
        kept / "prototype" / "index.html"
    ).read_text() == "<p>whole, and sharing</p>"
    assert sorted(p.name for p in (kept / "adr").iterdir()) == [
        "0001-database.md",
        "0002-links.md",
    ]
    assert not (kept / "to-join.md").exists()


def test_two_milestones_at_once_lose_nothing(tmp_path: Path) -> None:
    records = the_product(tmp_path)
    two = run(records, "0002-m2", "Task Desk M2: Sharing", [])
    three = run(records, "0003-m3", "Task Desk M3: Money", [])
    first, second = records.folder("0002-m2"), records.folder("0003-m3")
    product.give(records, "Task Desk", "M2", first)
    product.give(records, "Task Desk", "M3", second)
    (first / "05-architecture.md").write_text("# Design\n\n## Parts\nOne, sharing.\n")
    (second / "05-architecture.md").write_text("# Design\n\n## Parts\nOne, money.\n")
    (second / "adr" / "0002-provider.md").write_text("# Provider\n")
    two.status = three.status = "done"
    product.ended(records, two, first)
    said = product.ended(records, three, second)
    kept = product.store(records, "Task Desk")
    # The product keeps the first one's, and the second one's is beside it.
    assert "sharing" in (kept / "05-architecture.md").read_text()
    assert "money" in (kept / "05-architecture.M3.md").read_text()
    assert (kept / "adr" / "0002-provider.md").is_file()
    assert any("changed by two milestones" in one for one in said)
    assert "`05-architecture.md`" in (kept / "to-join.md").read_text()
    # The next run is told to join them, and gets both versions.
    four = run(records, "0004-m4", "Task Desk M4: Reports", [])
    last = records.folder("0004-m4")
    product.give(records, "Task Desk", "M4", last)
    assert (last / "product" / "to-join.md").is_file()
    assert "money" in (last / "05-architecture.M3.md").read_text()
    (last / "05-architecture.md").write_text("# Design\n\n## Parts\nOne, both.\n")
    four.status = "done"
    said = product.ended(records, four, last)
    assert "M4 joined 1 files that two had changed" in said
    # One design again, and nothing left to join.
    assert "both" in (kept / "05-architecture.md").read_text()
    assert not (kept / "05-architecture.M3.md").exists()
    assert not (kept / "to-join.md").exists()


def test_a_gate_stops_only_for_what_is_new(tmp_path: Path) -> None:
    records = the_product(tmp_path)
    state = run(records, "0002-m2", "Task Desk M2: Sharing", [])
    folder = records.folder("0002-m2")
    product.give(records, "Task Desk", "M2", folder)
    prd = "## Requirements\n\n### REQ-2: Share a task\n\n## Changed for the product\n"
    (folder / "02-prd.md").write_text(prd + "- REQ-2: also by link.\n")
    assert product.nothing_new(state, folder, "gate-1") == ""
    (folder / "02-prd.md").write_text(prd + "Nothing.\n")
    assert "as you approved them" in product.nothing_new(state, folder, "gate-1")
    # A changed or a new screen is for the person to see.
    (folder / "prototype" / "new.html").write_text("<p>new</p>")
    assert product.nothing_new(state, folder, "gate-1") == ""
    design = "# Design\n\n## Parts\nOne.\n\n## Changes\n"
    (folder / "05-architecture.md").write_text(design + "Nothing changed. It adds.\n")
    (folder / "01-intake.yaml").write_text("touches: []\n")
    assert "only adds" in product.nothing_new(state, folder, "gate-2")
    (folder / "05-architecture.md").write_text(design + "- One database became two.\n")
    assert product.nothing_new(state, folder, "gate-2") == ""
    # Sign-in, payments and personal data always go to the person.
    (folder / "05-architecture.md").write_text(design + "Nothing changed.\n")
    (folder / "01-intake.yaml").write_text("touches: [payments]\n")
    assert product.nothing_new(state, folder, "gate-2") == ""
    # A run that is no milestone stops at every gate.
    other = run(records, "0005-x", "Change a word", [])
    assert product.nothing_new(other, records.folder("0005-x"), "gate-1") == ""


# The four design documents, of which a product also has one set.

ADDED = """# Added by the design documents

| No | What has to be built | Why | Where | Described in | Milestone |
| --- | --- | --- | --- | --- | --- |
| B1 | An alarm for errors | Nobody would notice | `infra/` | Architecture | M1 |
| B2 | An index for shared tasks | Slow without it | Migration | Database | M2 |
"""
OPEN = """## Decisions needed

| No | Decision | Why it matters | Suggestion |
|---|---|---|---|
"""


def written(day: str) -> Attempt:
    """The Design Writer's work on one day of January."""
    return Attempt("design-writer", 1, "t", f"2026-01-{day}T08:00:00+00:00", 1, 60)


REGION = "| D1 | Which region? | x | EU |\n"


def documented(tmp_path: Path) -> Records:
    """The same product, whose run also had its four documents written and approved."""
    records = the_product(tmp_path)
    state, folder = records.load("0001-whole"), records.folder("0001-whole")
    (folder / "documents").mkdir()
    for name in papers.files():
        (folder / name).write_text(f"# Document\n\n{OPEN}{REGION}")
    (folder / "05-additions.md").write_text(ADDED)
    wrote = written("02")
    wrote.files = {name: "first" for name in papers.files()}
    state.attempts.append(wrote)
    state.approvals.append(
        Approval("gate-2", "ann", "2026-01-03T08:00:00+00:00", None, state.versions)
    )
    product.ended(records, state, folder)
    return records


def a_milestone(records: Records, run_id: str, number: str) -> tuple[RunState, Path]:
    state = run(records, run_id, f"Task Desk {number}: Something", [])
    product.give(records, "Task Desk", number, records.folder(run_id))
    return state, records.folder(run_id)


def test_each_milestone_builds_its_own_promises(tmp_path: Path) -> None:
    records = documented(tmp_path)
    # The product's run builds nothing, and nothing of it is left open.
    whole = records.folder("0001-whole")
    assert list(additions.without_a_milestone(whole)) == []
    assert additions.nobody_builds(whole, ["gate-2"], whole) == []
    (whole / "05-additions.md").write_text(ADDED.replace("| M1 |", "|  |"))
    (problem,) = additions.without_a_milestone(whole)
    assert "B1 of 05-additions.md doesn't say which milestone builds it" in problem
    _, folder = a_milestone(records, "0002-m2", "M2")
    assert product.number(folder) == "M2"
    assert list(additions.promised(folder)) == ["B2"]
    assert list(additions.without_a_milestone(folder)) == []
    plan = {"tasks": [{"id": "T-001", "additions": ["B1", "B2"]}]}
    (problem,) = additions.without_a_place(plan, additions.promised(folder), False)
    assert "B1" in problem and "another milestone builds it" in problem


def test_a_milestone_adds_only_its_own_lines(tmp_path: Path) -> None:
    _, folder = a_milestone(documented(tmp_path), "0002-m2", "M2")
    path = folder / "05-additions.md"
    new = "| B3 | A limit on sharing | Abuse | Server | Architecture | {} |\n"
    path.write_text(ADDED + new.format("M2"))
    assert list(additions.without_a_milestone(folder)) == []
    path.write_text(ADDED + new.format("M1"))
    (problem,) = additions.without_a_milestone(folder)
    assert "B3 of 05-additions.md is new, so M2 builds it" in problem
    gone = "\n".join(line for line in ADDED.splitlines() if "B1" not in line)
    path.write_text(gone)
    (problem,) = additions.without_a_milestone(folder)
    assert "B1 is gone" in problem and "M1 builds it" in problem


def test_the_documents_may_name_the_whole_product(tmp_path: Path) -> None:
    _, folder = a_milestone(documented(tmp_path), "0002-m2", "M2")
    (folder / "02-prd.md").write_text(
        "## Requirements\n\n### REQ-2: Share a task\n\n### REQ-3: Stop sharing\n"
    )
    assert papers.read_design(folder).requirements == ["REQ-2", "REQ-3", "REQ-1"]
    (folder / papers.files()[0]).write_text("# Document\n\nREQ-1, REQ-3 and REQ-9.\n")
    unknown = [p.text for p in papers.problems(folder) if "isn't in 02-prd" in p.text]
    assert unknown == ["REQ-9 isn't in 02-prd.md."]


def test_a_new_decision_goes_to_the_person(tmp_path: Path) -> None:
    state, folder = a_milestone(documented(tmp_path), "0002-m2", "M2")
    design = "# Design\n\n## Parts\nOne.\n\n## Changes\nNothing changed.\n"
    (folder / "05-architecture.md").write_text(design)
    (folder / "01-intake.yaml").write_text("touches: []\n")
    # The decision that the person has seen before doesn't stop the run again.
    assert "only adds" in product.nothing_new(state, folder, "gate-2")
    path = folder / papers.files()[0]
    path.write_text(
        path.read_text() + "| D2 | How long do links last? | x | 7 days |\n"
    )
    assert product.nothing_new(state, folder, "gate-2") == ""


def test_versions_go_on_from_milestone_to_milestone(tmp_path: Path) -> None:
    records = documented(tmp_path)
    two, first = a_milestone(records, "0002-m2", "M2")
    three, second = a_milestone(records, "0003-m3", "M3")
    titles = {"design-writer": "Design Writer"}
    architecture = papers.standard()[1]

    def table(state: RunState, folder: Path) -> list[tuple[str, str, str, str]]:
        found = design_set.of_run(folder, state, titles)
        assert found is not None
        return design_set._history(found, architecture, [architecture.file])

    before = [
        ("0.1", "2026-01-02", "Design Writer", "Wrote the document."),
        ("1.0", "2026-01-03", "ann", "Approved at Gate 2, before building."),
    ]
    assert table(two, first) == before
    for state, folder, day in ((two, first, "05"), (three, second, "06")):
        wrote = written(day)
        wrote.files = {architecture.file: day}
        (folder / architecture.file).write_text(f"# Document\n\nAs of {day}.\n")
        state.attempts.append(wrote)
        state.status = "done"
    changed = (
        "1.1",
        "2026-01-05",
        "Design Writer",
        "Changed the document for milestone M2.",
    )
    assert table(two, first) == [*before, changed]
    # Both were built at the same time, and the product's list has both.
    product.ended(records, two, first)
    product.ended(records, three, second)
    four, last = a_milestone(records, "0004-m4", "M4")
    assert [row[0] for row in table(four, last)] == ["0.1", "1.0", "1.1", "1.2"]
    joined = (product.store(records, "Task Desk") / "to-join.md").read_text()
    assert "`documents/architecture.md`" in joined and "versions" not in joined
    # A run that ends once more is written down once.
    product.ended(records, three, second)
    five, again = a_milestone(records, "0005-m5", "M5")
    assert len(table(five, again)) == 4


# What a milestone's agents may not do to the product's documents.


def requirements_of(folder: Path, requirement: str, changed: str = "Nothing.") -> None:
    """A milestone's requirements document that is good apart from this."""
    (folder / "02-prd.md").write_text(
        "# Sharing\n\n## Requirements\n\n"
        f"{requirement}\n\n## Changed for the product\n{changed}\n"
    )


def analyst_says(folder: Path) -> list[str]:
    """What the analyst's check says about one requirement and its approved words."""
    checks = load_checks(load_factory(REPO), "product-analyst")
    assert checks is not None
    answer = {"status": "done", "summary": "x"}
    found = checks.check(CheckInput(answer, folder, (), person_answered=False))
    return [one.text for one in found if one.text.startswith("REQ-2")]


APPROVED = """### REQ-2: Share a task
- Screen: yes
- REQ-2.a: Given a task, when it is shared, then the other person sees it.
- REQ-2.b: Given a shared task, when it is done, then both see that."""


def sharing(tmp_path: Path) -> Path:
    """Milestone M2 of a product whose REQ-2 has a source and two checks."""
    records = the_product(tmp_path)
    kept = product.store(records, "Task Desk") / "02-prd.md"
    text = kept.read_text()
    old = text[text.index("### REQ-2") : text.index("## Out of scope")]
    source = '- Source: 00-answers.md, "People share tasks."\n- Screen: yes'
    new = APPROVED.replace("- Screen: yes", source)
    kept.write_text(text.replace(old, f"{new}\n\n"))
    plan = {"modules": [*PLAN["modules"], {"id": "M3", "requirements": []}]}
    milestones.kept(records, "Task Desk").write_text(yaml.safe_dump(plan))
    return a_milestone(records, "0002-m2", "M2")[1]


def test_approved_words_stay_or_the_person_hears_of_it(tmp_path: Path) -> None:
    folder = sharing(tmp_path)
    approved = product.whole(folder)
    mine = approved[approved.index("### REQ-2") : approved.index("## Out of scope")]
    more = "- REQ-2.c: Given a stranger, when they open it, then it is refused."
    # A line of its own is no change, and the source may name a file that isn't here.
    requirements_of(folder, f"{mine.strip()}\n{more}")
    assert analyst_says(folder) == []
    other = mine.replace("then both see that", "then the owner sees that")
    requirements_of(folder, other)
    (problem,) = analyst_says(folder)
    assert "doesn't have these approved words" in problem and "REQ-2.b" in problem
    requirements_of(folder, other, "- REQ-2: only the owner sees that it is done.")
    assert analyst_says(folder) == []
    # Where a requirement came from stays, whatever is listed.
    requirements_of(folder, mine.replace("People share", "We share"), "- REQ-2: x.")
    (problem,) = analyst_says(folder)
    assert "keep this line as it is approved" in problem and "People share" in problem


def test_a_part_that_waits_goes_to_the_milestone_that_builds_it(tmp_path: Path) -> None:
    folder = sharing(tmp_path)
    records = Records(tmp_path)
    waits = "- Not yet: REQ-2.b, the sign that a task is done (M3)"
    more = "- REQ-2.c: Given a stranger, when they open it, then it is refused."
    approved = product.whole(folder)
    mine = approved[approved.index("### REQ-2") : approved.index("## Out of scope")]
    requirements_of(folder, f"{mine.strip()}\n{more}\n{waits}")
    (problem,) = analyst_says(folder)
    assert "REQ-2 leaves something to M3" in problem
    requirements_of(folder, f"{mine.strip()}\n{more}\n{waits}", "- REQ-2: part in M3.")
    assert analyst_says(folder) == []
    # Nobody has to test or plan the check that waits.
    (one,) = documents.requirements((folder / "02-prd.md").read_text())
    assert [letter for _, letter, _ in one.checks] == ["a", "c"]
    state = records.load("0002-m2")
    state.status = "done"
    assert "M2 left 1 things to later milestones" in product.ended(
        records, state, folder
    )
    # The product still asks for all of it, and the next milestone is told.
    kept = (product.store(records, "Task Desk") / "02-prd.md").read_text()
    assert "REQ-2.b" in kept and "REQ-2.c" in kept and "Not yet" not in kept
    _, later = a_milestone(records, "0003-m3", "M3")
    about = (later / "product" / "milestone.md").read_text()
    assert "- REQ-2: REQ-2.b, the sign that a task is done (from M2)" in about
    assert product.asked(later) == []


def test_the_prototype_and_the_design_show_the_whole_product(tmp_path: Path) -> None:
    folder = sharing(tmp_path)
    requirements_of(folder, "### REQ-3: Stop sharing\n- Screen: yes")
    names = [one.name for one in documents.requirements(product.whole(folder))]
    assert names == ["REQ-1", "REQ-2", "REQ-3"]
    # A run that is no milestone has only its own.
    (folder / "product" / "milestone.md").unlink()
    names = [one.name for one in documents.requirements(product.whole(folder))]
    assert names == ["REQ-3"]


def test_a_milestone_asks_only_about_its_own_decisions(tmp_path: Path) -> None:
    _, folder = a_milestone(documented(tmp_path), "0002-m2", "M2")
    checks = load_checks(load_factory(REPO), "design-writer")
    assert checks is not None
    path = folder / papers.files()[0]
    path.write_text(
        path.read_text() + "| D2 | How long do links last? | x | 7 days |\n"
    )
    given = CheckInput({"status": "done"}, folder, (), False, earlier=folder)
    said = decisions.said("")
    found = list(vars(checks)["_to_decide"](given, said))
    # The first one was asked for the whole product. It stays on the list, unasked.
    assert [one.kind for one in found] == ["left", "ask"]
    assert "Which region?" in found[0].text and "How long do links" in found[1].text
    added = list(vars(checks)["_added"](given))
    assert len(added) == 1 and "An index for shared tasks" in added[0]


def test_documents_written_after_the_end_are_not_approved(tmp_path: Path) -> None:
    """Gate 2 was before them, so nobody has approved a word of them."""
    records = the_product(tmp_path)
    state, folder = records.load("0001-whole"), records.folder("0001-whole")
    at = "2026-01-01T08:00:00+00:00"
    design = {"05-architecture.md": "first"}
    state.approvals.append(Approval("gate-2", "ann", at, None, design))
    wrote = written("02")
    wrote.files = {name: "first" for name in papers.files()}
    state.attempts.append(wrote)
    (folder / "documents").mkdir()
    for name in papers.files():
        (folder / name).write_text(f"# Document\n\n{OPEN}{REGION}")
    product.ended(records, state, folder)
    kept = product.store(records, "Task Desk") / design_set.VERSIONS
    for events in yaml.safe_load(kept.read_text()).values():
        assert [one["what"] for one in events] == ["Wrote the document."]


def test_a_journey_plays_a_milestone_again_once_there_are_documents(
    tmp_path: Path,
) -> None:
    records = documented(tmp_path)
    first = "0002-milestone"
    assert journey._milestone_run(records) == first
    _, folder = a_milestone(records, first, "M1")
    # It has the documents, so a journey that was cut off goes on with it.
    assert journey._milestone_run(records) == first
    for name in papers.files():
        (folder / name).rename(folder / f"{Path(name).stem}.old")
    assert journey._milestone_run(records) == "0003-milestone"
