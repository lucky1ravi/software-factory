"""Writes a set of design documents that has everything the standard asks for.

The words mean nothing. The tests use it to see that a full set passes, and that a set
fails once something is taken out of it.
"""

from __future__ import annotations

from factory.papers import ADDED, Chapter, Design, Wanted, standard

SAYS = "This chapter says in one or two sentences what a reader wants to know first."
MORE = "Then it explains how it works, why it is this way, and what to watch. " * 4
DRAWINGS = {
    "parts": (
        "flowchart TB\n  accTitle: People ask the app\n"
        "  A[People]:::people -->|asks| B[App]:::service"
    ),
    "row": (
        "flowchart LR\n  accTitle: One step follows the other\n"
        "  first[Asked]:::waiting --> then[Done]:::good"
    ),
    "steps": "sequenceDiagram\n  accTitle: Staff book a room\n  Staff->>App: Book",
    "data": "erDiagram\n  accTitle: A room has bookings\n  room ||--o{ booking : has",
}
NOTHING_ADDED = "# Added by the design documents\n\nNone\n"
# No decision of the example is open, so that nobody has to be asked.
DECIDED = "Decided on 1 March 2027, in the answer to our question: as suggested"


def full_set(design: Design) -> dict[str, str]:
    """The four documents for this design, and the file with the additions."""
    found = {ADDED: NOTHING_ADDED}
    for document in standard():
        chapters = [_chapter(chapter, design) for chapter in document.chapters]
        found[document.file] = f"# {document.title}\n\n" + "\n\n".join(chapters) + "\n"
    return found


def _chapter(chapter: Chapter, design: Design) -> str:
    lines = [f"## {chapter.title}", "", SAYS, ""]
    in_parts = [one for one in chapter.tables if one.in_parts]
    if isinstance(chapter.parts, str):
        names = design.named(chapter.parts)
    else:
        names = [f"Part {number}" for number in range(1, chapter.parts + 1)]
    for name in names:
        lines += [f"### {name}", "", MORE, ""]
        lines += [line for one in in_parts for line in _table(one, design)]
    for one in chapter.tables:
        if one not in in_parts:
            lines += _table(one, design)
    if chapter.picture:
        lines += ["```mermaid", DRAWINGS[chapter.picture], "```", ""]
    return "\n".join(lines)


def _table(wanted: Wanted, design: Design) -> list[str]:
    across = design.named(wanted.across) if wanted.across else []
    columns = [*wanted.columns, *across]
    items = (
        [_item(wanted.each, one) for one in design.named(wanted.each)]
        if (wanted.each)
        else []
    )
    items += [f"Item {n}" for n in range(len(items) + 1, wanted.rows + 1)]
    rows = [[item, *(f"{n} of it" for n in range(1, len(columns)))] for item in items]
    if "State" in columns:
        at = columns.index("State")
        rows = [[*row[:at], DECIDED, *row[at + 1 :]] for row in rows]
    if columns[0] in wanted.numbers:
        rows = [[f"10 {row[0]}", *row[1:]] for row in rows]
    cells = [columns, ["---"] * len(columns), *rows]
    return [*(f"| {' | '.join(row)} |" for row in cells), ""]


def _item(what: str, name: str) -> str:
    return {"decisions": f"adr/{name}", "threats": f"Threat {name}"}.get(what, name)
