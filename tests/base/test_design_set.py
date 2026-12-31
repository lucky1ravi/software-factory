"""The four design documents: what they hold, their versions, and what is still open."""

from __future__ import annotations

import io
import json
import struct
import zipfile
from pathlib import Path

import pytest
from test_word import paragraphs

from factory.cli import main
from factory.design_set import Material, Paper, design_set, of_run
from factory.state import Approval, Attempt, RunState

HOME = Path(__file__).parents[2]
PICTURE = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 1280, 800) + b"rest"
FILES = {
    "02-prd.md": """# Room Booking

## Goal
Staff book a room.

## Users
- Staff: book rooms.

## Requirements

### REQ-1: Sign in
Staff sign in with a password.
- Source: 00-request.md, "sign in"
- REQ-1.a: Given a wrong password, when they sign in, then they stay out.

## Out of scope
- More than one company.

## Later
None
""",
    "05-architecture.md": """# Design: Room Booking

Only the starter was read.

## In short
One app with one database.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Runs on | AWS | Our standard |

## New in the stack
None

## Main flow
```mermaid
sequenceDiagram
  participant S as Staff
  S->>App: Book
  alt The room is free
    App-->>S: "Booked"
  else Someone was faster
    App-->>S: "Taken"
  end
```

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Data that may be lost | 15 minutes | Restore a backup |

## A heading of its own
The planner must not lose this.
""",
    "05-data-model.md": """# Data: Room Booking

## Tables
### booking (new)
| Column | Type | Rules |
| --- | --- | --- |
| id | bigint | Key, given by the database |
| room_id | bigint | Points to `room` |

## Migration
None

## Personal data
- Who booked. It is kept for 2 years.
""",
    "06-threat-model.md": """# Threats: Room Booking

## In short
Safe enough.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `POST /api/book` | Staff | Bookings | 1 |

## Threats

### 1. Low: Someone books every room
- Where: `POST /api/book`
- Kind: Block the service
- How: A member of staff books all rooms.
- Fix: None now.
- Test: None.
""",
    "adr/1-one-database.md": "# 1. One database\n\nStatus: proposed\n",
    "prototype/pages.json": json.dumps(
        {"screens": [{"name": "book", "title": "Book a room", "role": "Staff"}]}
    ),
}


def run_state(approved: bool) -> RunState:
    state = RunState(
        "0001-rooms", "someone", "2026-12-01T08:00:00+00:00", "here", 1, 1, []
    )
    state.app = "Rooms"
    made = {
        "product-analyst": ["02-prd.md"],
        "architect": [
            "05-architecture.md",
            "05-data-model.md",
            "adr/1-one-database.md",
        ],
        "security-reviewer": ["06-threat-model.md"],
    }
    for day, (agent, names) in enumerate(made.items(), 1):
        at = f"2026-12-0{day}T09:00:00+00:00"
        attempt = Attempt(agent, day, "t", at, 1, 1, ended_at=at, outcome="passed")
        attempt.files = dict.fromkeys(names, "first")
        state.attempts.append(attempt)
    if approved:
        at = "2026-12-04T09:00:00+00:00"
        state.approvals.append(Approval("gate-2", "boss", at, None, state.versions))
    return state


def papers(
    state: RunState | None = None, changed: dict[str, str] | None = None
) -> dict[str, Paper]:
    texts = {**FILES, **(changed or {})}
    files = {name: text.encode() for name, text in texts.items()}
    files["prototype/pictures/laptop-book.png"] = PICTURE
    material = Material(state or run_state(False), files, {"architect": "Architect"})
    return {paper.title: paper for paper in design_set(material)}


def control(paper: Paper) -> dict[str, str]:
    cells = [words for style, words in paragraphs(paper.data) if style == "Cell"]
    return dict(zip(cells[:20:2], cells[1:20:2], strict=True))


def test_there_are_four_documents_and_each_opens_as_word() -> None:
    made = papers()
    assert [paper.file for paper in made.values()] == [
        "Rooms - Solution design.docx",
        "Rooms - Architecture.docx",
        "Rooms - Database design.docx",
        "Rooms - Data protection and security.docx",
    ]
    for paper in made.values():
        styles = [style for style, _ in paragraphs(paper.data)]
        assert "CoverTitle" in styles
        assert "Contents1" in styles


def test_nothing_that_the_agents_wrote_gets_lost() -> None:
    made = "\n".join(paper.text for paper in papers().values())
    for wanted in (
        "Staff book a room.",
        "Given a wrong password",
        "Only the starter was read.",
        "The planner must not lose this.",
        "Points to `room`",
        "A member of staff books all rooms.",
        "One database",
    ):
        assert wanted in made


def test_an_open_topic_says_so_in_its_place_and_at_the_end() -> None:
    paper = papers()["Data protection and security"]
    assert "Laws and the rights of people: Which laws apply" in paper.open
    place, _, end = paper.text.partition("# What is still open")
    assert "Nobody has written about this yet. Needed: the countries" in place
    assert "Which laws apply | Not written yet | The countries of its users" in end
    assert control(paper)["Still open"].startswith(f"{len(paper.open)} topics")


def test_a_topic_without_a_chapter_shows_what_others_say_and_stays_open() -> None:
    paper = papers()["Data protection and security"]
    apart = paper.text.split("## How customer companies are kept apart")[1]
    apart = apart.split("\n## ")[0]
    # It stood under "Out of scope", so it must not read like a promise.
    assert "Left out: More than one company. *(requirements, Out of scope)*" in apart
    assert "Partly covered" in apart
    assert "How it is guarded: How customer companies are kept apart" in paper.open


def test_the_flow_becomes_steps_that_anyone_can_read() -> None:
    text = papers()["Architecture"].text
    assert "| 1 | Staff | App | Book |" in text
    assert "**Otherwise:** Someone was faster" in text
    assert "mermaid" not in text


def test_a_drawing_of_another_kind_stays_as_it_is() -> None:
    design = FILES["05-architecture.md"].replace("sequenceDiagram", "stateDiagram")
    assert (
        "stateDiagram"
        in papers(changed={"05-architecture.md": design})["Architecture"].text
    )


def test_versions_grow_until_a_person_approves() -> None:
    draft = control(papers()["Solution design"])
    assert (draft["Version"], draft["Approved by"]) == ("0.3", "Nobody yet")
    state = run_state(approved=True)
    done = papers(state)
    row = control(done["Solution design"])
    assert (row["Version"], row["Status"]) == ("1.0", "Approved")
    assert row["Approved by"] == "boss on 2026-12-04"
    assert "Status: approved" in done["Architecture"].text


def test_a_change_after_the_approval_takes_the_approval_away() -> None:
    state = run_state(approved=True)
    at = "2026-12-05T09:00:00+00:00"
    late = Attempt("architect", 2, "t", at, 1, 1, ended_at=at, outcome="passed")
    late.files = {"05-architecture.md": "second"}
    state.attempts.append(late)
    row = control(papers(state)["Architecture"])
    assert row["Version"] == "1.1"
    assert row["Status"] == "Draft, changed since it was approved"
    assert row["Approved by"] == "Nobody yet"


def test_an_app_without_a_database_is_not_asked_for_indexes() -> None:
    data = "# Data: X\n\n## Tables\nNone\n\n## Personal data\nNone\n"
    paper = papers(changed={"05-data-model.md": data})["Database design"]
    assert paper.open == ()
    assert "there is no database" in paper.text


def test_the_screens_are_in_the_solution_design() -> None:
    paper = papers()["Solution design"]
    assert ("Caption", "Book a room, as seen by: Staff") in paragraphs(paper.data)
    with zipfile.ZipFile(io.BytesIO(paper.data)) as packed:
        assert packed.read("word/media/1.png") == PICTURE


def test_each_app_of_a_run_gets_its_own_set(tmp_path: Path) -> None:
    state = run_state(False)
    state.apps = ["Front Desk", "Back Office"]
    (tmp_path / "02-prd.md").write_text(FILES["02-prd.md"], encoding="utf-8")
    folder = tmp_path / "apps/front-desk"
    folder.mkdir(parents=True)
    design = FILES["05-architecture.md"]
    (folder / "05-architecture.md").write_text(design, encoding="utf-8")
    found = of_run(tmp_path, state, {})
    # The other app has no design yet.
    assert [material.app for material in found] == ["Front Desk"]
    assert design_set(found[0])[0].file == "Front Desk - Solution design.docx"


def test_the_command_writes_the_files(tmp_path: Path) -> None:
    folder = tmp_path / "runs/0001-rooms"
    for name, text in FILES.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    state = json.dumps(run_state(False).to_json())
    (folder / "state.json").write_text(state, encoding="utf-8")
    start = ["--home", str(HOME), "--records", str(tmp_path / "runs")]
    out = tmp_path / "out"
    order = [*start, "design-documents", "0001-rooms", "--out", str(out)]
    assert main(order) == 0
    assert len(list(out.glob("*.docx"))) == 4


def test_a_run_without_a_design_says_so(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    folder = tmp_path / "runs/0001-rooms"
    folder.mkdir(parents=True)
    state = json.dumps(run_state(False).to_json())
    (folder / "state.json").write_text(state, encoding="utf-8")
    start = ["--home", str(HOME), "--records", str(tmp_path / "runs")]
    assert main([*start, "design-documents", "0001-rooms"]) == 1
    assert "no design yet" in caplog.text
