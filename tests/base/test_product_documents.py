"""One set of documents for a product that is built in milestones."""

from __future__ import annotations

from pathlib import Path

import yaml

from factory import milestones, product
from factory.records import Records
from factory.routes import RouteStep
from factory.state import RunState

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
