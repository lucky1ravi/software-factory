"""The four design documents as Word files, with what the program adds to them."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import struct
import zipfile
from collections.abc import Mapping
from pathlib import Path

import pytest
from papers_example import DECIDED, full_set
from test_papers import DESIGN
from test_word import paragraphs

from factory import cli, pages
from factory.cli import main
from factory.design_set import (
    KEY,
    MERMAID,
    MOST_ON_A_SCREEN,
    PICTURES,
    Material,
    Paper,
    design_paper,
    design_set,
    drawings,
    of_run,
    on_a_screen,
    picture_of,
)
from factory.papers import ADDED, read_design, standard
from factory.state import Approval, Attempt, RunState

HOME = Path(__file__).parents[2]
PICTURE = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 1280, 800) + b"rest"
DRAWN = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 600, 400) + b"drawn"
SCREENS = {"screens": [{"name": "book", "title": "Book a room", "role": "Staff"}]}
TITLES = {
    "design-writer": "Design Writer",
    "spec-critic": "Spec Critic",
    "security-reviewer": "Security Reviewer",
}
SOLUTION, ARCHITECTURE = "documents/solution-design.md", "documents/architecture.md"


def run_state(approved: bool) -> RunState:
    state = RunState(
        "0001-rooms", "someone", "2026-12-01T08:00:00+00:00", "here", 1, 1, []
    )
    state.app = "Rooms"
    written = dict.fromkeys(
        [
            SOLUTION,
            ARCHITECTURE,
            "documents/database-design.md",
            "documents/data-protection-and-security.md",
        ],
        "first",
    )
    steps: list[tuple[str, dict[str, str]]] = [
        ("spec-critic", {"03-critique.md": "first"}),
        ("security-reviewer", {"06-threat-model.md": "first"}),
        ("design-writer", written),
    ]
    for day, (agent, files) in enumerate(steps, 1):
        at = f"2026-12-0{day}T09:00:00+00:00"
        attempt = Attempt(agent, 1, "t", at, 1, 1, ended_at=at, outcome="passed")
        attempt.files = files
        state.attempts.append(attempt)
    if approved:
        at = "2026-12-04T09:00:00+00:00"
        state.approvals.append(Approval("gate-2", "boss", at, None, state.versions))
    return state


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """The folder of a run whose documents are written."""
    run = tmp_path / "runs/0001-rooms"
    texts = {**DESIGN, "prototype/pages.json": json.dumps(SCREENS)}
    for name, text in texts.items():
        _write(run, name, text.encode())
    for name, text in full_set(read_design(run)).items():
        _write(run, name, text.encode())
    _write(run, "prototype/pictures/laptop-book.png", PICTURE)
    _write(run, "state.json", json.dumps(run_state(False).to_json()).encode())
    return run


def _write(folder: Path, name: str, data: bytes) -> None:
    (folder / name).parent.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(data)


def papers(folder: Path, state: RunState | None = None) -> dict[str, Paper]:
    found = of_run(folder, state or run_state(False), TITLES)
    assert found is not None
    return {paper.title: paper for paper in design_set(found, _photograph)}


def _photograph(drawings: Mapping[str, str]) -> dict[str, bytes]:
    assert all(svg.startswith("<svg") for svg in drawings.values())
    return dict.fromkeys(drawings, DRAWN)


def control(paper: Paper) -> dict[str, str]:
    cells = [words for style, words in paragraphs(paper.data) if style == "Cell"]
    return dict(zip(cells[:20:2], cells[1:20:2], strict=True))


def test_there_are_four_documents_and_each_opens_as_word(folder: Path) -> None:
    made = papers(folder)
    assert [paper.file for paper in made.values()] == [
        "Rooms - Solution design.docx",
        "Rooms - Architecture.docx",
        "Rooms - Database design.docx",
        "Rooms - Data protection and security.docx",
    ]
    for paper in made.values():
        styles = [style for style, _ in paragraphs(paper.data)]
        assert "CoverTitle" in styles
        assert "TOC1" in styles


def test_what_the_agent_wrote_is_there_word_for_word(folder: Path) -> None:
    text = "# Architecture\n\n## In short\nSmall.\n\n### Deep\n```sql\n## no\n```\n"
    _write(folder, ARCHITECTURE, text.encode())
    paper = papers(folder)["Architecture"]
    assert "# In short\nSmall.\n\n## Deep\n```sql\n## no\n```" in paper.text
    assert "# Architecture\n" not in paper.text


def test_every_document_says_how_to_read_it_and_where_to_sign(folder: Path) -> None:
    for paper in papers(folder).values():
        assert paper.text.startswith("# About this document")
        assert "| The design of the data | 05-data-model.md |" in paper.text
        assert "| Records of decisions (adr/1 and so on) | adr/ |" in paper.text
        assert "| Security and data protection |  |  |  |" in paper.text


def test_drawings_become_pictures(folder: Path) -> None:
    paper = papers(folder)["Architecture"]
    assert "mermaid" not in paper.text
    assert "![People ask the app](drawing-1)" in paper.text
    with zipfile.ZipFile(io.BytesIO(paper.data)) as packed:
        assert DRAWN in [packed.read(n) for n in packed.namelist() if "media" in n]


def test_every_picture_is_a_figure_with_a_number_and_what_it_shows(
    folder: Path,
) -> None:
    text = (folder / ARCHITECTURE).read_text(encoding="utf-8")
    captions = [
        words
        for style, words in paragraphs(papers(folder)["Architecture"].data)
        if style == "Caption"
    ]
    assert captions[:2] == [
        "Figure 1 \u00b7 People ask the app",
        "Figure 2 \u00b7 People ask the app",
    ]
    assert len(captions) == text.count("```mermaid")
    # A sentence that the drawing adds to its title stands below the title.
    more = "  accDescr: Nobody else [yet] does.\n  A[People]"
    _write(folder, ARCHITECTURE, text.replace("  A[People]", more, 1).encode())
    paper = papers(folder)["Architecture"]
    assert '![People ask the app](drawing-1 "Nobody else (yet) does.")' in paper.text
    assert ("CaptionMore", "Nobody else (yet) does.") in paragraphs(paper.data)
    # A drawing that doesn't say what it shows is named after its chapter.
    _write(folder, ARCHITECTURE, text.replace("  accTitle: ", "  %% ").encode())
    captions = [
        words
        for style, words in paragraphs(papers(folder)["Architecture"].data)
        if style == "Caption"
    ]
    assert captions[0] == "Figure 1 \u00b7 The system and what is around it"


def test_a_document_says_once_what_the_colours_of_its_drawings_mean(
    folder: Path,
) -> None:
    paper = papers(folder)["Architecture"]
    about = paper.text.split("\n# ")[0]
    assert "**Colours in the drawings.**" in about
    assert "![](drawing-colours)" in about
    assert paper.text.count("drawing-colours") == 1
    # Drawings that give no box a colour need no key.
    text = (folder / ARCHITECTURE).read_text(encoding="utf-8")
    _write(folder, ARCHITECTURE, re.sub(r":::\w+", "", text).encode())
    plain = papers(folder)["Architecture"].text
    assert "Colours in the drawings" not in plain
    assert "drawing-colours" not in plain
    assert "<!--" not in plain


def test_without_a_browser_a_drawing_becomes_a_table(folder: Path) -> None:
    material = Material(run_state(False), _files(folder), TITLES)
    texts = "\n".join(paper.text for paper in design_set(material))
    assert "| 1 | Staff | App | Book |" in texts
    assert "| People | App | asks |" in texts
    assert "| room | booking | has (one to many) |" in texts
    assert "mermaid" not in texts
    # What the drawing shows still stands above it.
    assert "**People ask the app**\n\n| From | To | What |" in texts


def test_a_stored_picture_needs_no_browser(folder: Path) -> None:
    text = (folder / ARCHITECTURE).read_text(encoding="utf-8")
    names = list(drawings([text]))
    assert names
    for name in names:
        _write(folder, name, PICTURE)
    found = of_run(folder, run_state(True), TITLES)
    assert found is not None
    (document,) = (one for one in standard() if one.file == ARCHITECTURE)
    paper = design_paper(found, document)
    with zipfile.ZipFile(io.BytesIO(paper.data)) as file:
        kept = [file.read(name) for name in file.namelist() if "/media/" in name]
    # One for each drawing, and the key to the colours.
    assert KEY in names
    assert kept == [PICTURE] * (text.count("```mermaid") + 1)


def test_a_set_from_before_the_colours_keeps_the_pictures_that_it_has(
    folder: Path,
) -> None:
    """Its pictures have the names that they got then, and nobody draws them again."""
    text = (folder / ARCHITECTURE).read_text(encoding="utf-8")
    sources = [found[1] for found in MERMAID.finditer(text)]
    assert sources
    for source in sources:
        name = hashlib.sha256(source.strip().encode()).hexdigest()[:16]
        assert picture_of(source, "1") == f"{PICTURES}/{name}.png"
        assert picture_of(source) != picture_of(source, "1")
        _write(folder, f"{PICTURES}/{name}.png", PICTURE)
    paper = papers(folder)["Architecture"]
    with zipfile.ZipFile(io.BytesIO(paper.data)) as file:
        kept = [file.read(name) for name in file.namelist() if "/media/" in name]
    assert kept == [PICTURE] * len(sources)
    # Those pictures have no colours, so nothing explains colours.
    assert "drawing-colours" not in paper.text


def test_the_pictures_follow_the_drawings(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[set[str]] = []

    def photograph(wanted: Mapping[str, str]) -> dict[str, bytes]:
        asked.append(set(wanted))
        return dict.fromkeys(wanted, PICTURE)

    monkeypatch.setattr(pages, "photograph", photograph)
    pages.draw(folder)
    first = {p.name for p in (folder / PICTURES).iterdir()}
    pages.draw(folder)
    # A picture that is there isn't taken again.
    assert len(asked) == 1 and len(asked[0]) == len(first) > 0
    path = folder / ARCHITECTURE
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace("```mermaid\n", "```mermaid\n%% Changed\n"), encoding="utf-8"
    )
    pages.draw(folder)
    second = {p.name for p in (folder / PICTURES).iterdir()}
    assert second != first
    texts = [p.read_text(encoding="utf-8") for p in folder.glob("documents/*.md")]
    assert second == {name.rsplit("/", 1)[1] for name in drawings(texts)}


def _files(folder: Path) -> dict[str, bytes]:
    paths = [path for path in folder.rglob("*") if path.is_file()]
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in paths}


def test_a_screen_shows_each_drawing_as_a_picture_and_needs_no_browser() -> None:
    drawn = (
        "flowchart LR\n  accTitle: People ask the app\n"
        '  accDescr: Nothing else "reaches" it.\n  A[People]:::people --> B[App]'
    )
    text = (
        f"# Architecture\n\n## Parts\n\nLook at it.\n\n```mermaid\n{drawn}\n```\n\n"
        "## Flows\n\n```mermaid\nsequenceDiagram\n  A->>B: Ask\n```\n\n"
        "```mermaid\npie title Pets\n```\n"
    )
    shown, pictures = on_a_screen(text)
    assert list(pictures) == ["drawing-1", "drawing-2", "drawing-colours"]
    for picture in pictures.values():
        start, _, held = picture.partition(",")
        assert start == "data:image/svg+xml;base64"
        assert base64.b64decode(held).startswith(b"<svg ")
    # The title stands with the picture, and the sentence below it.
    assert "![People ask the app](drawing-1 \"Nothing else 'reaches' it.\")" in shown
    # Without a title, the heading says what the picture is.
    assert "![Flows](drawing-2)" in shown
    # What can't be drawn stays as the text that it is.
    assert "```mermaid\npie title Pets\n```" in shown
    assert shown.count("```mermaid") == 1
    # What the colours mean stands once, below the title and before the first chapter.
    assert shown.count("![](drawing-colours)") == 1
    assert shown.index("# Architecture") < shown.index("**Colours in the drawings.**")
    assert shown.index("![](drawing-colours)") < shown.index("## Parts")


def test_a_screen_says_nothing_about_colours_when_no_drawing_has_them() -> None:
    plain = "# Notes\n\n```mermaid\nflowchart LR\n  A[One] --> B[Two]\n```\n"
    shown, pictures = on_a_screen(plain)
    assert list(pictures) == ["drawing-1"]
    assert "Colours" not in shown
    assert on_a_screen("# Notes\n\nNo drawing.\n") == ("# Notes\n\nNo drawing.\n", {})


def test_a_screen_draws_only_so_many_drawings_of_one_text() -> None:
    block = "```mermaid\nflowchart LR\n  A[One] --> B[Two]\n```\n\n"
    shown, pictures = on_a_screen(block * (MOST_ON_A_SCREEN + 2))
    assert len(pictures) == MOST_ON_A_SCREEN
    assert shown.count("```mermaid") == 2


def test_a_drawing_of_an_unknown_kind_stays_as_it_is(folder: Path) -> None:
    text = "# A\n\n## In short\n```mermaid\nstateDiagram\n  a --> b\n```\n"
    _write(folder, ARCHITECTURE, text.encode())
    assert "stateDiagram" in papers(folder)["Architecture"].text


def test_the_additions_are_at_the_end_of_the_architecture(folder: Path) -> None:
    made = papers(folder)
    assert "What this set adds" not in made["Architecture"].text
    row = "| B1 | An alarm | Nobody would notice | App | Architecture |"
    head = "| No | What | Why | Where | Described in |\n| --- | --- | --- | --- | --- |"
    _write(folder, ADDED, f"# Added\n\n{head}\n{row}\n".encode())
    made = papers(folder)
    assert "# What this set adds to the design" in made["Architecture"].text
    assert row in made["Architecture"].text
    assert row not in made["Database design"].text


def test_the_cover_names_who_wrote_reviewed_and_approved(folder: Path) -> None:
    draft = control(papers(folder)["Solution design"])
    assert draft["Version"] == "0.1"
    assert draft["Status"] == "Draft, not approved yet"
    assert draft["Prepared by"] == "Design Writer"
    assert draft["Reviewed by"] == (
        "Spec Critic: the requirements, 2026-12-01; "
        "Security Reviewer: the design, 2026-12-02"
    )
    assert draft["Approved by"] == "Nobody yet"
    assert draft["Decisions needed"] == "None"
    text = (folder / SOLUTION).read_text(encoding="utf-8")
    _write(folder, SOLUTION, text.replace(DECIDED, "Open").encode())
    waiting = control(papers(folder)["Solution design"])
    assert waiting["Decisions needed"].startswith("1, in the chapter")
    done = control(papers(folder, run_state(approved=True))["Solution design"])
    assert (done["Version"], done["Status"]) == ("1.0", "Approved")
    assert done["Approved by"] == "boss on 2026-12-04"


def test_a_change_after_the_approval_takes_the_approval_away(folder: Path) -> None:
    state = run_state(approved=True)
    at = "2026-12-05T09:00:00+00:00"
    late = Attempt("design-writer", 2, "t", at, 1, 1, ended_at=at, outcome="passed")
    late.files = {ARCHITECTURE: "second"}
    state.attempts.append(late)
    made = papers(folder, state)
    row = control(made["Architecture"])
    assert row["Version"] == "1.1"
    assert row["Status"] == "Draft, changed since it was approved"
    assert row["Approved by"] == "Nobody yet"
    assert control(made["Solution design"])["Version"] == "1.0"
    # At the last gate a person sees what changed, and approves them as they are.
    at = "2026-12-06T09:00:00+00:00"
    state.approvals.append(Approval("gate-4", "owner", at, None, state.versions))
    made = papers(folder, state)
    row = control(made["Architecture"])
    assert (row["Version"], row["Status"]) == ("2.0", "Approved")
    assert row["Approved by"] == "owner on 2026-12-06"
    words = [said for _, said in paragraphs(made["Architecture"].data)]
    assert "Approved at Gate 4, with the release." in words
    # A document that didn't change keeps the approval that it had.
    same = control(made["Solution design"])
    assert (same["Version"], same["Approved by"]) == ("1.0", "boss on 2026-12-04")


def test_the_screens_are_in_the_solution_design(folder: Path) -> None:
    paper = papers(folder)["Solution design"]
    drawn = (folder / SOLUTION).read_text(encoding="utf-8").count("```mermaid")
    caption = f"Figure {drawn + 1} \u00b7 Book a room, as seen by: Staff"
    assert ("Caption", caption) in paragraphs(paper.data)
    with zipfile.ZipFile(io.BytesIO(paper.data)) as packed:
        assert PICTURE in [packed.read(n) for n in packed.namelist() if "media" in n]


def _order(folder: Path, out: Path) -> list[str]:
    start = ["--home", str(HOME), "--records", str(folder.parent)]
    return [*start, "design-documents", "0001-rooms", "--out", str(out)]


def test_the_command_writes_the_files(
    folder: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli, "photograph", _photograph)
    out = tmp_path / "out"
    assert main(_order(folder, out)) == 0
    assert len(list(out.glob("*.docx"))) == 4


def test_a_run_without_documents_says_so(
    folder: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    (folder / SOLUTION).unlink()
    assert main(_order(folder, tmp_path / "out")) == 1
    assert "has no design documents" in caplog.text
