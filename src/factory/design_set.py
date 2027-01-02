"""The four design documents that a client reads before building starts, as Word files.

The Design Writer writes them. This gives each one what a formal document needs around
its text: a cover, versions, who prepared, reviewed and approved it, contents, drawings,
pictures of the screens, and a place to sign.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import re
import zipfile
from collections.abc import Callable, Container, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

import yaml

from factory import decisions, drawing, milestones, papers
from factory.documents import table_rows
from factory.routes import folder_of
from factory.state import RunState
from factory.word import DRAWING, Cover, word_book

PRD, PAGES = "02-prd.md", "prototype/pages.json"
WRITER = decisions.WRITER
DESIGNED, RELEASED = "gate-2", "gate-4"
# The gates at which a person approves the documents as they are then. At the last one
# they see which chapters changed while the product was built.
APPROVES = {
    DESIGNED: "Approved at Gate 2, before building.",
    RELEASED: "Approved at Gate 4, with the release.",
}
DECISIONS = decisions.CHAPTER
# Who looks at the work of someone else before a person does.
REVIEWERS = {"spec-critic": "requirements", "security-reviewer": "design"}
MERMAID = papers.DRAWINGS
HEADING = re.compile(r"^#{1,4} (.+?)\s*$", re.MULTILINE)
# A product that is built in milestones has one set of documents. What its finished runs
# did to each of them, so that the versions go on. The program writes it, no agent does.
VERSIONS = "documents/versions.yaml"
ABOUT_MILESTONE = "product/milestone.md"
# What these documents are made from, in words that a client knows.
MADE_FROM = {
    "00-request.md": "The request",
    "00-answers.md": "The answers to our questions",
    PRD: "The requirements (REQ-1 and so on)",
    papers.WHOLE: "The requirements of the whole product",
    "product-plan.md": "The plan of the whole product",
    papers.DESIGN: "The design for the people who build it",
    papers.DATA: "The design of the data",
    papers.CONTRACT: "The agreement between the apps",
    papers.THREATS: "The security review of the design (threat 1 and so on)",
    PAGES: "The prototype that people clicked through",
}
# The pictures of the drawings, made once by a browser when the documents were written.
PICTURES = "documents/pictures"
# The picture that says what the colours of the boxes mean, and where it goes.
LOOK = drawing.LOOK
KEY = f"{PICTURES}/colours-{LOOK}.png"
KEY_HERE = "<!-- what the colours mean -->"
COLOURS = (
    "**Colours in the drawings.** A box has the colour of what it is. The same colour "
    "means the same kind of thing in all four documents."
)
SHOWN = re.compile(r'^!\[[^\]]*\]\(([^)\s]+)(?: "[^"]*")?\)[ \t]*$', re.MULTILINE)
SIGNS = ("Client", "Architecture", "Security and data protection", "Operation")
# A document has about ten drawings. A screen draws no more than this many of them.
MOST_ON_A_SCREEN = 40
# Makes a picture of each drawing. Without a browser there is none.
Photograph = Callable[[Mapping[str, str]], Mapping[str, bytes]]


@dataclass(frozen=True)
class Paper:
    """One finished document, and how many decisions it still needs from a person."""

    title: str
    file: str
    data: bytes
    text: str
    to_decide: int


@dataclass(frozen=True)
class Material:
    """What the agents of one run have written for one app."""

    state: RunState
    files: Mapping[str, bytes]
    # The title of each agent, such as "Architect".
    titles: Mapping[str, str]
    app: str = ""

    def at(self, name: str) -> str:
        """Where a file is: in the folder of this app, or in that of the whole run."""
        own = f"{folder_of(self.app)}/{name}" if self.app else name
        return own if own in self.files else name

    def text(self, name: str) -> str:
        """One file, or nothing when the run has no such file."""
        data = self.files.get(self.at(name), b"")
        return data.decode("utf-8", "replace").replace("\r\n", "\n")

    @property
    def title(self) -> str:
        """What this run is about, in the words of its requirements."""
        text = self.text(papers.WHOLE) or self.text(PRD)
        found = re.search(r"^# (.+)$", text, re.M)
        return found[1].strip() if found else self.state.run_id

    @property
    def milestone(self) -> str:
        """The milestone that this run builds, such as M2. Empty if it isn't one."""
        return milestones.number_in(self.text(ABOUT_MILESTONE))

    @property
    def product(self) -> str:
        return self.app or self.state.app or self.title


def of_run(folder: Path, state: RunState, titles: Mapping[str, str]) -> Material | None:
    """The material of a run, once its documents are written.

    A run for several apps has one design for all of them, and so one set of documents.
    """
    files = {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }
    found = Material(state, files, titles)
    first = papers.standard()[0].file
    return found if found.text(first) else None


def not_now(state: RunState, files: Container[str]) -> str:
    """Why this run can't get its documents written now. Empty when it can.

    `files` are the names of all that the run has.
    """
    if any(name in files for name in papers.files()):
        return "This run has its design documents already."
    if not all(name in files for name in papers.MADE_FROM_A_DESIGN):
        return "This run has no design, so there is nothing to describe."
    if any(step.name == WRITER for step in state.route[state.position :]):
        return "The Design Writer's turn comes by itself, before Gate 2."
    at_a_gate = state.waiting is not None and state.waiting.kind == "gate"
    if state.status != "done" and not at_a_gate:
        return "That works when the run waits at a gate, or when it is finished."
    return ""


def picture_of(source: str, look: str = LOOK) -> str:
    """The file with the picture of a drawing.

    A changed drawing has another name, and so has one that is drawn in a new way.
    The first way of drawing had no number.
    """
    text = source.strip() if look == "1" else f"{look}\n{source.strip()}"
    return f"{PICTURES}/{hashlib.sha256(text.encode()).hexdigest()[:16]}.png"


def drawings(texts: Iterable[str]) -> dict[str, str]:
    """Each drawing in these documents, by the name of its picture."""
    found = {}
    for text in texts:
        for one in MERMAID.finditer(text.replace("\r\n", "\n")):
            if svg := drawing.draw(one[1]):
                found[picture_of(one[1])] = svg
            if svg and drawing.has_kinds(one[1]):
                found[KEY] = drawing.key()
    return found


def as_package(papers_of_a_run: Sequence[Paper]) -> bytes:
    """All documents in one file, to send them together."""
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_STORED) as file:
        for paper in papers_of_a_run:
            file.writestr(paper.file, paper.data)
    return packed.getvalue()


def design_set(material: Material, photograph: Photograph | None = None) -> list[Paper]:
    """All four documents, as Word files."""
    return [design_paper(material, one, photograph) for one in papers.standard()]


def design_paper(
    material: Material,
    document: papers.Document,
    photograph: Photograph | None = None,
) -> Paper:
    """One of the four documents, as a Word file."""
    written = material.text(document.file)
    parts = [_about(material, document), _chapters(written)]
    if document is papers.standard()[0]:
        parts.append(_screens(material))
    if document is papers.standard()[1]:
        parts.append(_additions(material))
    parts.append(_signatures())
    markdown = "\n\n".join(part for part in parts if part)
    markdown, drawn = _with_drawings(markdown, material, photograph)
    # Only what it shows is read. In the app, each file comes over the internet.
    pictures = {n: material.files[n] for n in SHOWN.findall(markdown) if n not in drawn}
    to_decide = sum(not one.is_decided for one in decisions.listed(written))
    cover = _cover(material, document, to_decide)
    file = re.sub(r"[^\w .-]+", "-", f"{material.product} - {document.title}")
    return Paper(
        document.title,
        f"{file.strip('- ')}.docx",
        word_book(cover, markdown, {**pictures, **drawn}),
        markdown,
        to_decide,
    )


def _chapters(written: str) -> str:
    """The agent's text without its title. Each chapter goes up one level."""
    lines, in_code = [], False
    for line in written.split("\n"):
        in_code ^= line.startswith("```")
        if in_code or not line.startswith("#"):
            lines.append(line)
        elif line.startswith("##"):
            lines.append(line[1:])
    return "\n".join(lines).strip()


def _with_drawings(
    markdown: str, material: Material, photograph: Photograph | None
) -> tuple[str, Mapping[str, bytes]]:
    """Put a picture in the place of each drawing, or a table that says the same.

    With them comes the picture that says what the colours mean.
    """
    blocks = list(MERMAID.finditer(markdown))
    sources = {f"{DRAWING}{n}": found[1] for n, found in enumerate(blocks, 1)}
    key = f"{DRAWING}colours"
    pictures: dict[str, bytes] = {}
    missing: dict[str, str] = {}
    as_before = set()
    for name, source in sources.items():
        kept, old = (material.at(picture_of(source, look)) for look in (LOOK, "1"))
        if kept in material.files:
            pictures[name] = material.files[kept]
        elif old in material.files:
            # A set from before the drawings had colours keeps the pictures it has.
            pictures[name] = material.files[old]
            as_before.add(name)
        elif photograph and (svg := drawing.draw(source)):
            missing[name] = svg
    coloured = {
        name
        for name, source in sources.items()
        if name in {*pictures, *missing} - as_before and drawing.has_kinds(source)
    }
    if coloured and material.at(KEY) in material.files:
        pictures[key] = material.files[material.at(KEY)]
    elif coloured and photograph:
        missing[key] = drawing.key()
    if photograph and missing:
        pictures |= photograph(missing)
    if not coloured & set(pictures):
        pictures.pop(key, None)
    pieces, at = [], 0
    for number, found in enumerate(blocks, 1):
        pieces.append(markdown[at : found.start()])
        at, name = found.end(), f"{DRAWING}{number}"
        title, more = (_in_a_line(one) for one in drawing.said_of(found[1]))
        if name in pictures:
            said = title or _in_a_line(_place(markdown[: found.start()]))
            pieces.append(
                f'![{said}]({name} "{more}")' if more else f"![{said}]({name})"
            )
        elif rows := drawing.in_words(found[1]):
            pieces.append(f"**{title}**\n\n{_table(rows)}" if title else _table(rows))
        else:
            pieces.append(found[0])
    # The key is no figure, so it has no words below it.
    colours = f"{COLOURS}\n\n![]({key})" if key in pictures else ""
    text = "".join([*pieces, markdown[at:]]).replace(KEY_HERE, colours)
    return text, pictures


def on_a_screen(markdown: str) -> tuple[str, dict[str, str]]:
    """A document as a screen shows it: a picture in the place of each drawing.

    The pictures are drawn here, without a browser, so every run has them. A drawing
    that can't be read stays as the text that it is. Before the first chapter, one
    more picture says what the colours mean.
    """
    pieces, at, coloured = [], 0, False
    pictures: dict[str, str] = {}
    for number, found in enumerate(MERMAID.finditer(markdown), 1):
        svg = drawing.draw(found[1]) if number <= MOST_ON_A_SCREEN else None
        if svg is None:
            continue
        name = f"{DRAWING}{number}"
        pictures[name] = _as_address(svg)
        coloured = coloured or drawing.has_kinds(found[1])
        title, more = (_in_a_line(one) for one in drawing.said_of(found[1]))
        said = title or _in_a_line(_place(markdown[: found.start()]))
        pieces.append(markdown[at : found.start()])
        pieces.append(f'![{said}]({name} "{more}")' if more else f"![{said}]({name})")
        at = found.end()
    text = "".join([*pieces, markdown[at:]])
    if not coloured:
        return text, pictures
    key = f"{DRAWING}colours"
    pictures[key] = _as_address(drawing.key())
    first = HEADING.search(text)
    # Below the document's title, where "About this document" has it in the Word file.
    start = first.end() if first and first[0].startswith("# ") else 0
    colours = f"{COLOURS}\n\n![]({key})"
    return f"{text[:start]}\n\n{colours}\n\n{text[start:].lstrip()}", pictures


def _as_address(svg: str) -> str:
    """A picture as an address that holds it, so that a page has to fetch nothing."""
    return f"data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"


def _in_a_line(words: str) -> str:
    """Words that can stand where a picture is named, without ending that place."""
    return " ".join(words.translate(str.maketrans('[]"', "()'")).split())


def _place(before: str) -> str:
    """The heading under which something stands."""
    headings = HEADING.findall(before)
    return headings[-1].replace("`", "") if headings else "Drawing"


# What the program adds around the agent's text.


def _about(material: Material, document: papers.Document) -> str:
    """How to read this document, and how the four belong together."""
    rows = [("Document", "Who it is for")]
    rows += [(one.title, one.readers) for one in papers.standard()]
    sources = [(MADE_FROM[n], n) for n in MADE_FROM if material.at(n) in material.files]
    if any(re.search(r"(?:^|/)adr/\d+-", name) for name in material.files):
        sources.append(("Records of decisions (adr/1 and so on)", "adr/"))
    return "\n".join(
        [
            "# About this document",
            "",
            f"**{document.title}.** {document.readers}",
            "",
            "Four documents describe the product before it is built. Each stands for "
            "itself and names the others where they say more.",
            "",
            _table(rows),
            "",
            "They are made from this work, which stays with the request:",
            "",
            _table([("What", "File"), *sources]),
            "",
            "**Numbers in the text.** REQ-1 is a requirement, A1 an assumption, D1 a "
            "decision that a person still has to make, R1 a risk, and B1 something "
            "that this set adds to the design. The assumptions are listed in the "
            "solution design, and the additions at the end of the architecture.",
            "",
            KEY_HERE,
        ]
    )


def _additions(material: Material) -> str:
    """What has to be built on top of the design because these documents promise it."""
    rows = [row for row in table_rows(material.text(papers.ADDED)) if len(row) >= 5]
    if not rows:
        return ""
    head = ["No", "What has to be built", "Why", "Where", "Described in"]
    if any(len(row) > len(head) for row in rows):
        head.append("Milestone")
    return "\n".join(
        [
            "# What this set adds to the design",
            "",
            "The design didn't have these yet. Everybody who builds the product gets "
            "this list, so that the documents stay true.",
            "",
            _table([head, *([*row, ""][: len(head)] for row in rows)]),
        ]
    )


def _signatures() -> str:
    rows = [("For", "Name", "Date", "Signature"), *((one, "", "", "") for one in SIGNS)]
    said = "Whoever signs has read this version and agrees that it is built this way."
    return f"# Approval\n\n{said}\n\n{_table(rows)}"


def _screens(material: Material) -> str:
    """A picture of every screen of the prototype, with who sees it."""
    try:
        listed = json.loads(material.text(PAGES) or "{}").get("screens") or []
    except (json.JSONDecodeError, AttributeError):
        listed = []
    folder = material.at(PAGES).removesuffix("pages.json") + "pictures/"
    shown = [
        one
        for one in listed
        if f"{folder}laptop-{one.get('name')}.png" in material.files
    ]
    if not shown:
        return ""
    lines = [
        "# The screens",
        "",
        "These are pictures of the prototype. All names and data in them are made up.",
        "",
    ]
    for screen in shown:
        title = str(screen.get("title") or screen["name"])
        role = f", as seen by: {screen['role']}" if screen.get("role") else ""
        lines += [f"![{title}{role}]({folder}laptop-{screen['name']}.png)", ""]
    phones = sorted(
        (
            name
            for name in material.files
            if re.fullmatch(rf"{re.escape(folder)}phone-\d+\.png", name)
        ),
        key=lambda name: (len(name), name),
    )
    if phones:
        lines += ["## On a phone", ""]
    for number, name in enumerate(phones, 1):
        lines += [f"![On a phone, {number} of {len(phones)}]({name})", ""]
    return "\n".join(lines)


def _cover(material: Material, document: papers.Document, to_decide: int) -> Cover:
    state, sources = material.state, [material.at(document.file)]
    product, covers = material.product, material.title
    if material.milestone:
        covers += f", with milestone {material.milestone}"
    history = _history(material, document, sources)
    approved = _approved(state, sources)
    if not approved and history and history[-1][3].startswith("Approved"):
        # Nobody changed it since a run before this one had it approved.
        approved = f"{history[-1][2]} on {history[-1][1]}"
    if approved:
        status = "Approved"
    elif any(row[3].startswith("Approved") for row in history):
        status = "Draft, changed since it was approved"
    else:
        status = "Draft, not approved yet"
    writers = dict.fromkeys(
        who for _, _, who, what in history if not what.startswith("Approved")
    )
    reviews = {
        agent: (attempt.ended_at or attempt.started_at)[:10]
        for attempt in state.attempts
        for agent in REVIEWERS
        if attempt.agent == agent and attempt.outcome == "passed"
    }
    reviewed = "; ".join(
        f"{material.titles.get(agent, agent)}: the {REVIEWERS[agent]}, {day}"
        for agent, day in reviews.items()
    )
    decide = f'{to_decide}, in the chapter "{DECISIONS}"' if to_decide else "None"
    rows = [
        ("Document", f"{document.title}: {material.product}"),
        ("Covers", covers),
        ("Version", history[-1][0] if history else "0.1"),
        ("Status", status),
        ("Requested by", state.started_by),
        ("Prepared by", ", ".join(writers) or "Not recorded"),
        ("Reviewed by", reviewed or "Nobody yet"),
        ("Approved by", approved or "Nobody yet"),
        ("Decisions needed", decide),
        ("Request", state.run_id),
    ]
    return Cover(product, document.title, covers, rows, history, status)


def _history(
    material: Material, document: papers.Document, sources: Sequence[str]
) -> list[tuple[str, str, str, str]]:
    """Every version: 0.1, 0.2 and so on until a person approves, and then 1.0."""
    before = _versions(material.text(VERSIONS)).get(document.file, [])
    events = [*before, *_changes(material.state, sources, before, material.milestone)]
    rows, whole, small = [], 0, 0
    for one in _in_order(events):
        if one.what == APPROVES[RELEASED] and not small:
            # Nothing changed since the design was approved, so that approval stands.
            continue
        whole, small = (whole + 1, 0) if one.approves else (whole, small + 1)
        who = one.by if one.approves else material.titles.get(one.by, one.by)
        rows.append((f"{whole}.{small}", one.at[:10], who, one.what))
    return rows


class _Event(NamedTuple):
    """One thing that happened to a document: somebody wrote it or approved it."""

    at: str
    by: str
    what: str
    approves: bool
    run: str


def _changes(
    state: RunState, sources: Sequence[str], before: Sequence[_Event], milestone: str
) -> Iterator[_Event]:
    """What one run did to a document, which may have been there before."""
    known: dict[str, str] = {}
    there = bool(before)
    for attempt in state.attempts:
        changed = {
            name: attempt.files[name]
            for name in sources
            if attempt.files.get(name, known.get(name)) != known.get(name)
        }
        if not changed:
            continue
        what = "Changed the document." if there else "Wrote the document."
        if milestone:
            what = f"{what[:-1]} for milestone {milestone}."
        known.update(changed)
        there = True
        at = attempt.ended_at or attempt.started_at
        yield _Event(at, attempt.agent, what, False, state.run_id)
    for approval in state.approvals:
        # Only what this run had written by then. A milestone may leave the document
        # alone, and a run that is over may get its documents later.
        had_it = any(name in approval.files for name in sources)
        if approval.gate in APPROVES and had_it:
            text = APPROVES[approval.gate]
            yield _Event(approval.at, approval.by, text, True, state.run_id)


def versions_after(state: RunState, milestone: str, kept: str) -> str:
    """The list of versions once a run has ended. `kept` is the product's list so far.

    Two milestones may have ended since either of them started, so nothing that the
    product has is left out.
    """
    so_far = _versions(kept)
    found = {}
    for name in papers.files():
        # A run that went on after its end is written down once, as it is now.
        others = [one for one in so_far.get(name, []) if one.run != state.run_id]
        found[name] = _in_order([*others, *_changes(state, [name], others, milestone)])
    rows = {name: [one._asdict() for one in events] for name, events in found.items()}
    return yaml.safe_dump(rows, sort_keys=False, allow_unicode=True)


def _versions(text: str) -> dict[str, list[_Event]]:
    listed = yaml.safe_load(text) if text.strip() else {}
    return {name: [_Event(**one) for one in rows] for name, rows in listed.items()}


def _in_order(events: Iterable[_Event]) -> list[_Event]:
    return sorted(dict.fromkeys(events), key=lambda one: one.at)


def _approved(state: RunState, sources: Sequence[str]) -> str:
    """Who approved these files as they are now, and when."""
    now = state.versions
    for gate in APPROVES:
        for approval in reversed(state.approvals):
            if approval.gate == gate and all(
                approval.files.get(name) == now[name] for name in sources if name in now
            ):
                return f"{approval.by} on {approval.at[:10]}"
    return ""


def _table(rows: Sequence[Sequence[str]]) -> str:
    def line(cells: Iterable[str]) -> str:
        safe = (re.sub(r"(?<!\\)\|", r"\\|", " ".join(c.split())) for c in cells)
        return f"| {' | '.join(safe)} |"

    rule = f"|{' --- |' * len(rows[0])}"
    return "\n".join([line(rows[0]), rule, *(line(row) for row in rows[1:])])
