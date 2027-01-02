"""The standard of the design documents: what passes, and what is sent back."""

from __future__ import annotations

from pathlib import Path

import pytest
from papers_example import DECIDED, SAYS, full_set

from factory import drawing
from factory.checks import CheckInput, Finding, load_checks
from factory.config import load_factory
from factory.papers import (
    ADDED,
    DRAWINGS,
    PICTURES,
    Problem,
    problems,
    read_design,
    standard,
)

HOME = Path(__file__).parents[2]
SOLUTION, ARCHITECTURE, DATABASE, SECURITY = (one.file for one in standard())
DESIGN = {
    "02-prd.md": """# Rooms

## Users
- Staff: book rooms.
- Office manager: sets up rooms.

## Requirements

### REQ-1: Book
Staff book a room.

### REQ-2: See
Staff see all rooms.
""",
    "05-architecture.md": """# Design: Rooms

## API
| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `POST /api/bookings/{id}/cancel` | Staff | Cancels | 404 | REQ-1 |
""",
    "05-data-model.md": """# Data: Rooms

## Tables
### room (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key |

### booking (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key |
""",
    "06-threat-model.md": """# Threats: Rooms

## Threats

### 1. High: Somebody cancels for others
- Where: the call

### 2. Low: Somebody books every room
- Where: the call
""",
    "adr/1-one-database.md": "# 1. One database\n",
}


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A design with a full set of documents."""
    for name, text in DESIGN.items():
        _write(tmp_path, name, text)
    for name, text in full_set(read_design(tmp_path)).items():
        _write(tmp_path, name, text)
    return tmp_path


def _write(folder: Path, name: str, text: str) -> None:
    (folder / name).parent.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")


def _change(folder: Path, name: str, old: str, new: str, count: int = -1) -> None:
    text = (folder / name).read_text(encoding="utf-8")
    assert old in text
    _write(folder, name, text.replace(old, new, count))


def _one(folder: Path) -> Problem:
    (found,) = problems(folder)
    return found


def _check(folder: Path, *, failed_before: bool = False) -> list[Finding]:
    checks = load_checks(load_factory(HOME), "design-writer")
    assert checks is not None
    answer = {"status": "done", "summary": "Written."}
    given = CheckInput(answer, folder, (), False, failed_before=failed_before)
    return checks.check(given)


def test_the_standard_can_be_met(folder: Path) -> None:
    assert problems(folder) == []
    # Nobody was asked this, so the person at the gate sees it.
    noted = f"Written down as your decision Item 1: {DECIDED}"
    assert _check(folder) == [Finding("note", noted)]


def test_the_design_is_read_as_the_agents_write_it(folder: Path) -> None:
    design = read_design(folder)
    assert design.requirements == ["REQ-1", "REQ-2"]
    assert design.users == ["Staff", "Office manager"]
    assert design.calls == ["POST /api/bookings/{}/cancel"]
    assert design.tables == ["room", "booking"]
    assert design.decisions == ["1"]
    assert design.threats == ["1"]


@pytest.mark.parametrize(
    ("file", "old", "new", "says"),
    [
        (SOLUTION, "| REQ-2 |", "| Rooms |", "doesn't have REQ-2"),
        (ARCHITECTURE, "| adr/1 |", "| One |", "the record adr/1"),
        (SECURITY, "| Threat 1 |", "| 1 |", "doesn't have threat 1"),
        (DATABASE, "### booking", "### Bookings", 'needs "### booking"'),
        (DATABASE, "## Indexes", "## Speed", '"Indexes": this chapter is missing'),
    ],
)
def test_nothing_of_the_design_may_be_left_out(
    folder: Path, file: str, old: str, new: str, says: str
) -> None:
    _change(folder, file, old, new)
    found = [one for one in problems(folder) if one.serious]
    assert any(says in one.text for one in found)


@pytest.mark.parametrize(
    ("text", "says"),
    [
        ("As REQ-9 asks.", "REQ-9 isn't in 02-prd.md"),
        ("It uses `GET /api/people`.", "this call: GET /api/people"),
        ("There are 30 people (A7).", "A7 isn't in the chapter"),
        ("An alarm tells the operator (B3).", "B3 isn't in 05-additions.md"),
    ],
)
def test_what_a_document_names_has_to_exist(folder: Path, text: str, says: str) -> None:
    _change(folder, ARCHITECTURE, "This chapter says", f"{text} This chapter says", 1)
    found = _one(folder)
    assert found.serious
    assert says in found.text


def test_an_addition_makes_a_new_call_possible_and_must_be_described(
    folder: Path,
) -> None:
    row = "| B1 | `GET /api/health` | The alarm asks it | App | Architecture |"
    head = "| No | What | Why | Where | Described in |\n| --- | --- | --- | --- | --- |"
    _write(folder, ADDED, f"# Added by the design documents\n\n{head}\n{row}\n")
    assert "no document names B1" in _one(folder).text
    said = "`GET /api/health` answers the alarm (B1). This chapter says"
    _change(folder, ARCHITECTURE, "This chapter says", said, 1)
    assert problems(folder) == []
    noted = [one.text for one in _check(folder)]
    added = "Added to the design (Architecture): `GET /api/health`. The alarm asks it"
    assert added in noted


@pytest.mark.parametrize(
    ("old", "new", "says"),
    [
        (SAYS, "Read on.", "start with one"),
        ("| Item 3 | 1 of it |", "| Item 3 | |", "empty cells"),
        ("| Item 8 | 1 of it |", "| Item 8 | TBD |", 'still says "TBD"'),
        ("| Item 5 | 1 of it |", "| Item 5 | some |", "needs a figure"),
        ("```mermaid\nflowchart", "```text\nflowchart", "needs a drawing"),
        ("flowchart LR", "flowchart TB", "`flowchart LR` that has the steps in a row"),
        ("flowchart LR", "flowchart TB", "The milestones in the order of delivery."),
        ("  accTitle: People ask the app\n", "", "drawing 1: it needs a title"),
        (
            "A[People]:::people",
            "A[People]",
            'the drawing "People ask the app": these boxes need to say what they are',
        ),
        ("B[App]:::service", "B[App]:::program", "`program` is no kind of box"),
        ("### Part 4\n", "", "needs at least 4 parts"),
    ],
)
def test_a_thin_chapter_is_noticed(folder: Path, old: str, new: str, says: str) -> None:
    _change(folder, SOLUTION, old, new)
    found = problems(folder)
    assert not any(one.serious for one in found)
    assert any(says in one.text for one in found)


def test_a_drawing_that_cannot_be_drawn_goes_back_every_time(folder: Path) -> None:
    """The document would show its lines of text where the picture should be."""
    _change(folder, ARCHITECTURE, "-->|asks|", "???")
    found = problems(folder)
    assert found and all(one.serious for one in found)
    assert "this line of it can't be read" in found[0].text
    assert {one.kind for one in _check(folder, failed_before=True)} == {"fix"}


def test_every_drawing_that_is_asked_for_says_what_it_shows() -> None:
    for document in standard():
        for chapter in document.chapters:
            assert bool(chapter.picture) == bool(chapter.shows), chapter.title
    with_one = [len([c for c in one.chapters if c.picture]) for one in standard()]
    # Each of the four documents explains itself in pictures, not only the first two.
    assert min(with_one) >= 5


def test_the_writer_is_told_how_the_drawings_are_written() -> None:
    """What the program sends back, the agent can know before it writes."""
    skill = (HOME / "skills/design-writer/SKILL.md").read_text(encoding="utf-8")
    examples = DRAWINGS.findall(skill.replace("\r\n", "\n"))
    assert examples
    for example in examples:
        assert drawing.faults(example) == []
        assert drawing.draw(example)
    for kind in drawing.KINDS:
        assert f"`{kind}`" in skill
    name, below = drawing.LETTERS
    assert f"at most {name} letters" in skill
    assert f"at most {below} letters" in skill
    boxes, people = drawing.MOST["flowchart"], drawing.MOST["sequenceDiagram"]
    assert f"At most {boxes} boxes or tables, or {people} people and parts" in skill
    assert drawing.MOST["erDiagram"] == boxes
    # Every kind of picture that the standard asks for has a name in the skill.
    asked = {c.picture for one in standard() for c in one.chapters if c.picture}
    assert asked == set(PICTURES)
    for word in (
        "`flowchart TB`",
        "`flowchart LR`",
        "`sequenceDiagram`",
        "`erDiagram`",
    ):
        assert word in skill
    assert "calls this kind `row`" in skill


def test_a_dash_is_an_answer_in_a_few_places_only(folder: Path) -> None:
    _change(folder, SOLUTION, "| Item 3 | 1 of it |", "| Item 3 | - |", 1)
    assert problems(folder) == []
    for number in (1, 2, 4, 5):
        old, new = f"| Item {number} | 1 of it |", f"| Item {number} | - |"
        _change(folder, SOLUTION, old, new, 1)
    assert any("empty cells" in one.text for one in problems(folder))


def test_a_thin_chapter_goes_back_once_and_then_a_person_hears_of_it(
    folder: Path,
) -> None:
    _change(folder, SOLUTION, "### Part 4\n", "")
    assert {one.kind for one in _check(folder)} == {"fix"}
    again = _check(folder, failed_before=True)
    assert [one.kind for one in again] == ["left", "note"]


def test_something_left_out_goes_back_every_time(folder: Path) -> None:
    _change(folder, SOLUTION, "| REQ-2 |", "| Rooms |")
    assert {one.kind for one in _check(folder, failed_before=True)} == {"fix"}


def test_a_chapter_is_skipped_only_with_a_reason_and_where_that_is_possible(
    folder: Path,
) -> None:
    reason = "Doesn't apply: the product keeps nothing, so there is no such thing here."
    text = (folder / DATABASE).read_text(encoding="utf-8")
    start, end = text.index("## Indexes"), text.index("## Size")
    _write(folder, DATABASE, f"{text[:start]}## Indexes\n{reason}\n\n{text[end:]}")
    assert problems(folder) == []
    text = (folder / SECURITY).read_text(encoding="utf-8")
    start, end = text.index("## What is at stake"), text.index("## Who is responsible")
    _write(
        folder, SECURITY, f"{text[:start]}## What is at stake\n{reason}\n{text[end:]}"
    )
    assert "every product needs this chapter" in _one(folder).text


def test_a_missing_document_is_named(folder: Path) -> None:
    (folder / SECURITY).unlink()
    assert _one(folder) == Problem(f"{SECURITY} is missing.", serious=True)


def test_a_risk_has_one_severity(folder: Path) -> None:
    row = "\n| No | Severity |\n| --- | --- |\n| R77 | {} |\n"
    for document, severity in zip(standard(), ("Low", "low", "High"), strict=False):
        path = folder / document.file
        text = path.read_text(encoding="utf-8") + row.format(severity)
        path.write_text(text, encoding="utf-8")
    (one,) = (p for p in problems(folder) if "severity" in p.text)
    assert one.serious
    assert "R77" in one.text
