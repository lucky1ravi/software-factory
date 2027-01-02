"""The four design documents of a product, and the standard that they have to reach.

An agent writes them for the people who approve a design. `standard.yaml` says what each
chapter must hold. The agent gets that file, and `problems` measures its documents with
the same one, so that both always mean the same thing.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

import yaml

from factory import documents, drawing

STANDARD = Path(__file__).with_name("standard.yaml")
# How the agent sees that file.
STANDARD_FILE = "document-standard.yaml"
# What the documents promise and the design doesn't have yet. Its name lets every agent
# that reads the design read it too.
ADDED = "05-additions.md"
FOLDER = "documents"
PRD = "02-prd.md"
# In the run of one milestone, the requirements of the whole product. The documents
# describe the whole product, and that run's own file has only what it builds.
WHOLE = "product/02-prd.md"
DESIGN, DATA, THREATS = "05-architecture.md", "05-data-model.md", "06-threat-model.md"
CONTRACT = "05-contract.md"
# Without these there is nothing to write about.
MADE_FROM_A_DESIGN = (PRD, DESIGN, DATA)

# A chapter opens with its answer, and a part says more than its heading.
OPENING, PART = 6, 40
# A dash is an answer in a few places, such as a line with the sum.
MOST_DASHES = 1 / 3
ROW = re.compile(r"^\s*\|.*\|\s*$")
EDGE = re.compile(r"(?<!\\)\|")
RULE = re.compile(r"^[\s|:-]+$")
SKIPPED = re.compile(r"^Doesn['\u2019]t apply: \S.{30,}", re.MULTILINE)
UNFINISHED = re.compile(
    r"\bTBD\b|\bTODO\b|\bto be (?:determined|defined)\b|\blorem ipsum\b",
    re.IGNORECASE,
)
FIGURE = re.compile(r"\d|^(?:none|no|not|zero|one|two|three)\b", re.IGNORECASE)
CALL = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE) (/[^\s?`|,;*)]*)")
TABLE = re.compile(r"^### +`?([\w.]+)`?", re.MULTILINE)
RECORD = re.compile(r"(\d+)-[\w-]+\.md")
THREAT = re.compile(r"^### (\d+)\. (High|Medium|Low): (.+)$", re.MULTILINE)
USER = re.compile(r"^- ([^:\n]{2,60}):", re.MULTILINE)
SPAN = re.compile(r"REQ-(\d+)(?:\s*(?:to|\u2013|-|until)\s*REQ-(\d+))?")
ASSUMED = re.compile(r"(?:\(|\b[Aa]ssumptions? )(A\d+)\b(?! (?:page|paper|sheet))")
RISK = re.compile(r"R\d+")
ADDITION = re.compile(r"\bB\d+\b")
PICTURES = {
    "parts": r"^```mermaid\s+(?:flowchart|graph)\b",
    "row": r"^```mermaid\s+(?:flowchart|graph)[ \t]+(?:LR|RL)\b",
    "steps": r"^```mermaid\s+sequenceDiagram\b",
    "data": r"^```mermaid\s+erDiagram\b",
}
DRAWN = {
    "parts": "a `flowchart`",
    "row": "a `flowchart LR` that has the steps in a row",
    "steps": "a `sequenceDiagram`",
    "data": "an `erDiagram`",
}
DRAWINGS = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)


@dataclass(frozen=True)
class Wanted:
    """One table that a chapter needs."""

    columns: tuple[str, ...]
    rows: int = 1
    each: str = ""
    across: str = ""
    numbers: tuple[str, ...] = ()
    in_parts: bool = False


@dataclass(frozen=True)
class Chapter:
    """What one chapter has to hold."""

    title: str
    holds: str
    tables: tuple[Wanted, ...] = ()
    # At least so many `###` parts, or one for each item of a list from the design.
    parts: int | str = 0
    picture: str = ""
    skip: bool = False
    # What the drawing of this chapter shows.
    shows: str = ""


@dataclass(frozen=True)
class Document:
    """One of the four documents."""

    file: str
    title: str
    readers: str
    chapters: tuple[Chapter, ...]


@dataclass(frozen=True)
class Problem:
    """What a document lacks.

    One that is `serious` leaves something of the design out, or says something that
    isn't true. The others mean that a chapter is thinner than it should be.
    """

    text: str
    serious: bool


@dataclass(frozen=True)
class _Table:
    head: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]

    def has(self, columns: tuple[str, ...]) -> bool:
        return {_same(one) for one in columns} <= {_same(one) for one in self.head}

    def column(self, name: str) -> list[str]:
        at = [_same(one) for one in self.head].index(_same(name))
        return [row[at] if at < len(row) else "" for row in self.rows]


@dataclass
class Design:
    """The lists that the documents have to cover, read from the design itself."""

    requirements: list[str] = field(default_factory=list)
    users: list[str] = field(default_factory=list)
    calls: list[str] = field(default_factory=list)
    tables: list[str] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    threats: list[str] = field(default_factory=list)

    def named(self, what: str) -> list[str]:
        """One of the lists, by its name in the standard."""
        found: list[str] = getattr(self, what)
        return found


@cache
def standard() -> tuple[Document, ...]:
    """The four documents, with everything that each has to hold."""
    data = yaml.safe_load(STANDARD.read_text(encoding="utf-8"))
    return tuple(
        Document(
            one["file"],
            one["title"],
            one["readers"],
            tuple(_chapter(chapter) for chapter in one["chapters"]),
        )
        for one in data
    )


def _chapter(raw: Mapping[str, Any]) -> Chapter:
    tables = tuple(
        Wanted(
            _split(one["columns"]),
            one.get("rows", 1),
            one.get("each", ""),
            one.get("across", ""),
            _split(one.get("numbers", "")),
            one.get("in_parts", False),
        )
        for one in raw.get("tables", ())
    )
    return Chapter(
        raw["title"],
        raw["holds"],
        tables,
        raw.get("parts", 0),
        raw.get("picture", ""),
        raw.get("skip", False),
        raw.get("shows", ""),
    )


def _split(columns: str) -> tuple[str, ...]:
    return tuple(one.strip() for one in columns.split("|") if one.strip())


def standard_files() -> dict[str, Path]:
    """The standard as an agent gets it."""
    return {STANDARD_FILE: STANDARD}


def read_design(folder: Path) -> Design:
    """What the design consists of, from the files of the agents before."""
    design, data = read(folder / DESIGN), read(folder / DATA)
    every_call = design + "\n" + read(folder / CONTRACT)
    table_part = documents.part(data, "Tables") or ""
    prds = [read(folder / name) for name in (PRD, WHOLE)]
    users = "\n".join(documents.part(prd, "Users") or "" for prd in prds)
    records = sorted(
        int(found[1])
        for path in (folder / "adr").glob("*.md")
        if (found := RECORD.fullmatch(path.name))
    )
    return Design(
        _once(one.name for prd in prds for one in documents.requirements(prd)),
        _once(name.strip(" *`") for name in USER.findall(users)),
        list(dict.fromkeys(_calls(every_call))),
        list(dict.fromkeys(TABLE.findall(table_part))),
        [str(number) for number in records],
        [
            number
            for number, level, _ in THREAT.findall(read(folder / THREATS))
            if level != "Low"
        ],
    )


def _once(names: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(names))


def files() -> tuple[str, ...]:
    """The names of the four documents."""
    return tuple(document.file for document in standard())


def problems(folder: Path) -> list[Problem]:
    """Everything that the four documents in this folder lack."""
    design = read_design(folder)
    texts = {one.file: read(folder / one.file) for one in standard()}
    found: list[Problem] = []
    for document in standard():
        if texts[document.file].strip():
            found += _of_document(document, texts[document.file], design)
        else:
            found.append(Problem(f"{document.file} is missing.", serious=True))
    found += _of_references(texts, read(folder / ADDED), design)
    return found


def _of_document(document: Document, text: str, design: Design) -> Iterator[Problem]:
    bare = _without_code(text)
    titles = re.findall(r"^## (.+?)\s*$", bare, re.MULTILINE)
    wanted = [chapter.title for chapter in document.chapters]
    there = [title for title in titles if title in wanted]
    if there != [title for title in wanted if title in there]:
        problem = "The chapters aren't in the order of the standard."
        yield Problem(f"{document.file}: {problem}", serious=False)
    for word in sorted({found[0] for found in UNFINISHED.finditer(bare)}):
        yield Problem(
            f'{document.file} still says "{word}". Decide it, with a reason, or put it '
            'under "Decisions needed" with a suggestion.',
            serious=False,
        )
    for chapter in document.chapters:
        where = f'{document.file}, "{chapter.title}"'
        body = section(text, chapter.title)
        if body is None:
            yield Problem(f"{where}: this chapter is missing.", serious=True)
        elif SKIPPED.search(body) and chapter.skip:
            continue
        else:
            for lack in _of_chapter(chapter, body, design):
                yield Problem(f"{where}: {lack.text}", lack.serious)


def _of_chapter(chapter: Chapter, body: str, design: Design) -> Iterator[Problem]:
    if SKIPPED.search(body):
        yield Problem("every product needs this chapter.", serious=True)
        return
    if len(_opening(body).split()) < OPENING:
        text = (
            "start with one to three sentences that give the answer, before any table"
        )
        yield Problem(f"{text}.", serious=False)
    parts = _parts(body)
    yield from _of_parts(chapter, parts, design)
    for wanted in chapter.tables:
        across = design.named(wanted.across) if wanted.across else []
        columns = (*wanted.columns, *across)
        if wanted.in_parts:
            without = [name for name, text in parts.items() if not _find(text, columns)]
            # A last part may put all of them in one table.
            enough = isinstance(chapter.parts, int) and (
                len(parts) - len(without) >= chapter.parts
            )
            for name in () if enough else without:
                text = f'"### {name}" needs a table with {_listed(columns)}.'
                yield Problem(text, serious=False)
            continue
        yield from _of_table(wanted, columns, _find(body, columns), design)
    if chapter.picture and not re.search(PICTURES[chapter.picture], body, re.M):
        kind = DRAWN[chapter.picture]
        text = f"it needs a drawing, a ```mermaid block with {kind}. {chapter.shows}"
        yield Problem(text.strip(), serious=False)
    yield from _of_drawings(body)


def _of_drawings(body: str) -> Iterator[Problem]:
    """What keeps the drawings of a chapter from being drawn, or from being clear.

    One that can't be drawn at all would leave the chapter without its picture.
    """
    for number, found in enumerate(DRAWINGS.finditer(body), 1):
        title = drawing.title_of(found[1])
        which = f'the drawing "{title}"' if title else f"drawing {number}"
        drawn = drawing.draw(found[1]) is not None
        for fault in drawing.faults(found[1]):
            yield Problem(f"{which}: {fault}", serious=not drawn)


def _of_parts(
    chapter: Chapter, parts: Mapping[str, str], design: Design
) -> Iterator[Problem]:
    if isinstance(chapter.parts, str):
        names = " ".join(parts)
        for item in design.named(chapter.parts):
            if not _names(chapter.parts, item, names):
                yield Problem(f'it needs "### {item}".', serious=True)
    elif len(parts) < chapter.parts:
        text = f"it needs at least {chapter.parts} parts with a ### heading"
        yield Problem(f"{text}, and has {len(parts)}.", serious=False)
    if chapter.parts:
        for name, text in parts.items():
            if len(text.split()) < PART:
                yield Problem(f'"### {name}" says too little.', serious=False)


def _of_table(
    wanted: Wanted, columns: tuple[str, ...], found: list[_Table], design: Design
) -> Iterator[Problem]:
    if not found:
        text = f"it needs a table with the columns {_listed(columns)}."
        yield Problem(text, serious=bool(wanted.each))
        return
    rows = [row for table in found for row in table.rows]
    if wanted.each:
        said = "\n".join(" | ".join(row) for row in rows)
        for item in design.named(wanted.each):
            if not _names(wanted.each, item, said):
                lacks = _word(wanted.each, item)
                text = f"the table {_listed(columns[:2])} doesn't have {lacks}."
                yield Problem(text, serious=True)
    if len(rows) < wanted.rows:
        yield Problem(
            f"the table {_listed(columns[:2])} has {len(rows)} rows. A product like "
            f"this has at least {wanted.rows} that matter.",
            serious=False,
        )
    for name in columns:
        cells = [cell for table in found for cell in table.column(name)]
        dashes = [cell for cell in cells if not cell.strip(" -\u2013\u2014.")]
        if "" in map(str.strip, cells) or len(dashes) > len(cells) * MOST_DASHES:
            text = (
                f'the column "{name}" has empty cells. Say it, or "None" with a reason.'
            )
            yield Problem(text, serious=False)
        if name in wanted.numbers and any(not FIGURE.search(cell) for cell in cells):
            text = f'every cell under "{name}" needs a figure.'
            yield Problem(text, serious=False)


def _of_references(
    texts: Mapping[str, str], added: str, design: Design
) -> Iterator[Problem]:
    """What the documents name has to exist, in the design or among the additions."""
    everything = "\n".join(texts.values())
    if not added.strip():
        text = (
            f'{ADDED} is missing. Write "None" under its heading if it holds nothing.'
        )
        yield Problem(text, serious=True)
    known = set(design.requirements)
    for name in sorted(_requirements_in(everything) - known if known else ()):
        yield Problem(f"{name} isn't in {PRD}.", serious=True)
    calls = {*design.calls, *_calls(added)}
    for file, text in texts.items():
        for call in dict.fromkeys(_calls(text)):
            if calls and call not in calls:
                lacks = (
                    f"neither the design nor {ADDED} has this call: {call}. If it "
                    "must not exist, say that in words."
                )
                yield Problem(f"{file}: {lacks}", serious=True)
    yield from _of_risks(texts)
    solution = next(iter(texts.values()))
    listed = section(solution, "Assumptions") or ""
    for name in sorted(set(ASSUMED.findall(everything))):
        if not re.search(rf"\b{name}\b", listed):
            lacks = 'isn\'t in the chapter "Assumptions" of the solution design.'
            yield Problem(f"{name} {lacks}", serious=True)
    numbers = {row[0] for row in documents.table_rows(added) if row}
    for name in sorted(numbers):
        if not re.search(rf"\b{re.escape(name)}\b", everything):
            text = f"no document names {name}. Name it where it is described."
            yield Problem(f"{ADDED}: {text}", serious=False)
    named = set(re.findall(r"\((B\d+)\b", everything))
    for name in sorted(named - numbers):
        yield Problem(f"{name} isn't in {ADDED}.", serious=True)


def _of_risks(texts: Mapping[str, str]) -> Iterator[Problem]:
    """A risk has one number and one severity, wherever it stands."""
    rated: dict[str, dict[str, str]] = {}
    for file, text in texts.items():
        for table in _tables(text):
            if table.has(("No", "Severity")):
                rows = zip(table.column("No"), table.column("Severity"), strict=True)
                for number, severity in rows:
                    if RISK.fullmatch(number):
                        rated.setdefault(number, {}).setdefault(severity, file)
    for number, found in rated.items():
        if len({one.casefold() for one in found}) > 1:
            said = ", ".join(f'"{how}" in {file}' for how, file in found.items())
            text = f"{number} has more than one severity: {said}. Decide on one."
            yield Problem(text, serious=True)


# Reading a document.


def read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def _without_code(text: str) -> str:
    return re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.MULTILINE | re.DOTALL)


def section(text: str, title: str) -> str | None:
    """The text under a chapter's heading. A `##` in a block of code isn't one."""
    return _under(text, "## ").get(title)


def chapters(text: str) -> dict[str, str]:
    """The text of each chapter of a document, by its heading."""
    return _under(text, "## ")


def _parts(body: str) -> dict[str, str]:
    return _under(body, "### ")


def _under(text: str, mark: str) -> dict[str, str]:
    found: dict[str, list[str]] = {}
    now: list[str] | None = None
    in_code = False
    for line in text.split("\n"):
        in_code ^= line.startswith("```")
        heading = re.match(r"^(#+) (.+?)\s*$", line)
        if heading and not in_code and len(heading[1]) < len(mark):
            now = found.setdefault(heading[2], []) if f"{heading[1]} " == mark else None
        elif now is not None:
            now.append(line)
    return {name: "\n".join(lines).strip() for name, lines in found.items()}


def _opening(body: str) -> str:
    """The text before the first table, list, part or drawing."""
    return re.split(r"^(?:\||#|```|[-*] |\d+[.)] )", body, maxsplit=1, flags=re.M)[0]


def rows(
    body: str, columns: tuple[str, ...], also: tuple[str, ...] = ()
) -> list[dict[str, str]]:
    """The rows of every table in this text that has these columns, cell by cell.

    A column of `also` is empty for a table that doesn't have it.
    """
    found: list[dict[str, str]] = []
    for table in _find(body, columns):
        names = (*columns, *(name for name in also if table.has((name,))))
        cells = {name: table.column(name) for name in names}
        for at in range(len(table.rows)):
            row = {name: "" for name in also}
            found.append({**row, **{name: cells[name][at] for name in names}})
    return found


def _find(body: str, columns: tuple[str, ...]) -> list[_Table]:
    return [table for table in _tables(body) if table.has(columns)]


def _tables(body: str) -> Iterator[_Table]:
    lines: list[tuple[str, ...]] = []
    for line in [*_without_code(body).split("\n"), ""]:
        if ROW.match(line):
            if not RULE.match(line):
                cells = EDGE.split(line.strip()[1:-1])
                lines.append(tuple(cell.strip() for cell in cells))
        elif lines:
            yield _Table(lines[0], tuple(lines[1:]))
            lines = []


def _calls(text: str) -> list[str]:
    """Calls without the names of their parameters, such as `GET /api/team/{}`."""
    return [
        f"{verb} {re.sub(r'{[^}]*}', '{}', path).rstrip('/.:')}"
        for verb, path in CALL.findall(text)
    ]


def _requirements_in(text: str) -> set[str]:
    found = set()
    for first, last in SPAN.findall(text):
        found |= {f"REQ-{n}" for n in range(int(first), int(last or first) + 1)}
    return found


def _names(what: str, item: str, text: str) -> bool:
    """Whether a text names this item of a list."""
    if what == "requirements":
        return item in _requirements_in(text)
    if what == "calls":
        return item in _calls(text)
    if what == "decisions":
        return bool(re.search(rf"(?:\badr[/ -]?|\brecord ){item}\b", text, re.I))
    if what == "threats":
        return bool(re.search(rf"\bthreats? (?:\d+(?:, | and ))*{item}\b", text, re.I))
    if what == "users":
        return _same(item).rstrip("s") in _same(text)
    return bool(re.search(rf"(?<![\w]){re.escape(item)}(?![\w])", text))


def _word(what: str, item: str) -> str:
    """How a missing item is called in a message."""
    before = {
        "tables": "the table ",
        "decisions": "the record adr/",
        "threats": "threat ",
        "calls": "the call ",
        "users": "the kind of user ",
    }
    return f"{before.get(what, '')}{item}"


def _same(text: str) -> str:
    return re.sub(r"[*`]", "", text).strip().casefold()


def _listed(columns: tuple[str, ...]) -> str:
    return " | ".join(columns)
