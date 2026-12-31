"""The four design documents that a client reads before building starts.

Agents write each fact once, in the files of a run. This puts them together as a
solution design, an architecture, a database design, and a data protection and security
document. It adds nothing of its own. A topic that no agent has written about says so in
its place, and every document lists all of them at the end.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from factory import documents
from factory.notes import says_nothing
from factory.routes import folder_of
from factory.state import RunState
from factory.word import Cover, word_book

PRD, PLAN = "02-prd.md", "product-plan.md"
DESIGN, DATA, THREATS = "05-architecture.md", "05-data-model.md", "06-threat-model.md"
CONTRACT = "05-contract.md"
PAGES, PICTURES = "prototype/pages.json", "prototype/pictures/"
RECORD = re.compile(r"adr/(\d+)-[\w-]+\.md")
DESIGNED = "gate-2"
CALLED = {
    PRD: "requirements",
    PLAN: "product plan",
    DESIGN: "architecture",
    DATA: "data model",
    THREATS: "threat model",
    CONTRACT: "agreement between the apps",
}
# Who looks at the work of someone else before a person does.
REVIEWERS = {"spec-critic": "requirements", "security-reviewer": "design"}
# A subject that has no chapter of its own shows the sentences that name it, at most
# this many. More would repeat most of the design.
MOST_SAID = 12

SECTION = re.compile(r"^## (.+?)\s*$", re.MULTILINE)
THREAT = re.compile(r"^### \d+\. (\w+): (.+?)\s*$", re.MULTILINE)
FIELD = re.compile(r"^- (\w+): (.+)$", re.MULTILINE)
FLOW = re.compile(r"^(.+?)\s*(<{0,2}[-=]{1,2}[>x)]{1,2})\s*[+-]?(.+?)\s*:\s*(.+)$")
BRANCH = re.compile(r"^(alt|else|opt|loop|par|and|critical|break)\b\s*(.*)$")
NOTE = re.compile(r"^note (?:over|left of|right of) .+?:\s*(.+)$", re.IGNORECASE)
NAMED = re.compile(r"^(?:participant|actor)\s+(\S+)(?:\s+as\s+(.+))?$")
IDENTIFIES = re.compile(r"(?:^|[.;,] )(?:primary )?key\b|unique|only once", re.I)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


@dataclass(frozen=True)
class Paper:
    """One finished document, and which of its topics are still open."""

    title: str
    file: str
    data: bytes
    text: str
    open: tuple[str, ...]


@dataclass
class Material:
    """What the agents of one run have written, and what was read of it so far."""

    state: RunState
    files: Mapping[str, bytes]
    # The title of each agent, such as "Architect".
    titles: Mapping[str, str]
    app: str = ""
    _used: set[tuple[str, str]] = field(default_factory=set)

    def at(self, name: str) -> str:
        """Where a file is: in the folder of this app, or in that of the whole run."""
        own = f"{folder_of(self.app)}/{name}" if self.app else name
        return own if own in self.files else name

    def text(self, name: str) -> str:
        """One file, or nothing when the run has no such file."""
        data = self.files.get(self.at(name), b"")
        return data.decode("utf-8", "replace").replace("\r\n", "\n")

    def part(self, name: str, heading: str) -> str:
        """The text under one heading. It counts as used from now on."""
        self._used.add((name, heading))
        return documents.part(self.text(name), heading) or ""

    def opening(self, name: str) -> str:
        """What stands between the title of a file and its first heading."""
        found = re.search(
            r"\A\s*# [^\n]*\n(.*?)(?=^## |\Z)", self.text(name), re.M | re.S
        )
        return found[1].strip() if found else ""

    def rest(self, name: str) -> Iterator[tuple[str, str]]:
        """The headings that no chapter has used, so that nothing gets lost."""
        for heading in SECTION.findall(_without_code(self.text(name))):
            if (name, heading) not in self._used:
                text = self.part(name, heading)
                if text and not says_nothing(text):
                    yield heading, text

    def records(self) -> list[tuple[int, str]]:
        """The records of decisions, by number, each with its text."""
        start = f"{folder_of(self.app)}/" if self.app else ""
        found = []
        for name in self.files:
            match = RECORD.fullmatch(name.removeprefix(start))
            if match:
                found.append((int(match[1]), self.files[name].decode("utf-8")))
        return sorted(found)

    @property
    def title(self) -> str:
        """What this run is about, in the words of its requirements."""
        found = re.search(r"^# (.+)$", self.text(PRD) or self.text(DESIGN), re.M)
        return found[1].strip() if found else self.state.run_id

    @property
    def product(self) -> str:
        return self.app or self.state.app or self.title


@dataclass
class _Text:
    """One document while it is being written."""

    lines: list[str] = field(default_factory=list)
    open: list[tuple[str, str, str]] = field(default_factory=list)
    chapter_now: str = ""

    def chapter(self, title: str) -> None:
        self.chapter_now = title
        self.lines += ["", f"# {title}", ""]

    def part(self, title: str) -> None:
        self.lines += ["", f"## {title}", ""]

    def write(self, text: str) -> None:
        self.lines += [_below(text), ""]

    def topic(self, title: str, text: str, needed: str, none: str = "") -> None:
        """One topic. Without a text it says that it is open, and what is needed."""
        self.part(title)
        if not text.strip():
            self.missing(title, needed)
        elif says_nothing(text):
            self.write(none or "None.")
        else:
            self.write(text)

    def missing(self, title: str, needed: str) -> None:
        self.write(f"> **Still open.** Nobody has written about this yet. {needed}")
        self.open.append((self._where(title), "Not written yet", needed))

    def said(self, title: str, lines: Sequence[str], needed: str) -> None:
        """A topic without a chapter of its own: only what other places say about it."""
        self.part(title)
        if not lines:
            self.missing(title, needed)
            return
        self.write("Other chapters say this about it:")
        self.write("\n".join(f"- {line}" for line in lines))
        self.write(
            f"> **Partly covered.** This has no chapter of its own yet. {needed}"
        )
        self.open.append((self._where(title), "Partly covered", needed))

    def _where(self, title: str) -> str:
        return f"{self.chapter_now}: {title}"

    def close(self) -> None:
        """The last chapter: everything that is still open."""
        self.chapter("What is still open")
        if not self.open:
            self.write("Nothing. Every topic of this document has been written about.")
            return
        rows = [("Topic", "State", "What it needs")]
        rows += [(a, b, _upper(c.removeprefix("Needed: "))) for a, b, c in self.open]
        self.write(_table(rows))


def of_run(folder: Path, state: RunState, titles: Mapping[str, str]) -> list[Material]:
    """The material of every app of a run that has a design."""
    files = {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }
    found = [Material(state, files, titles, app) for app in state.apps or [""]]
    return [one for one in found if one.text(DESIGN)]


def design_set(material: Material) -> list[Paper]:
    """All four documents of one app, from what the agents have written so far."""
    return [
        _paper(material, "Solution design", _solution, (PRD, PLAN, DESIGN, THREATS)),
        _paper(material, "Architecture", _architecture, (DESIGN, DATA, CONTRACT)),
        _paper(material, "Database design", _database, (DATA, DESIGN)),
        _paper(
            material,
            "Data protection and security",
            _security,
            (THREATS, DATA, DESIGN, PRD),
        ),
    ]


def _paper(
    material: Material,
    title: str,
    write: Callable[[Material, _Text], None],
    made_from: Sequence[str],
) -> Paper:
    text = _Text()
    # Each document says for itself what it has used.
    own = Material(material.state, material.files, material.titles, material.app)
    write(own, text)
    text.close()
    sources = [own.at(name) for name in made_from if own.text(name)]
    if DESIGN in made_from:
        start = f"{folder_of(own.app)}/" if own.app else ""
        sources += [
            name for name in own.files if RECORD.fullmatch(name.removeprefix(start))
        ]
    cover = _cover(own, title, sources, len(text.open))
    markdown = "\n".join(text.lines)
    pictures = {n: data for n, data in own.files.items() if n.endswith(".png")}
    file = re.sub(r"[^\w .-]+", "-", f"{own.product} - {title}").strip("- ")
    return Paper(
        title,
        f"{file}.docx",
        word_book(cover, markdown, pictures),
        markdown,
        tuple(topic for topic, _, _ in text.open),
    )


# What stands before the text: versions, people and dates.


def _cover(
    material: Material, title: str, sources: Sequence[str], open_topics: int
) -> Cover:
    state = material.state
    history = _history(material, sources)
    approved = _approved(state, sources)
    if approved:
        status = "Approved"
    elif any(row[3].startswith("Approved") for row in history):
        status = "Draft, changed since it was approved"
    else:
        status = "Draft, not approved yet"
    writers = dict.fromkeys(
        material.titles.get(attempt.agent, attempt.agent)
        for attempt in state.attempts
        if any(name in attempt.files for name in sources)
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
    rows = [
        ("Document", f"{title}: {material.product}"),
        ("Covers", material.title),
        ("Version", history[-1][0] if history else "0.1"),
        ("Status", status),
        ("Requested by", state.started_by),
        ("Prepared by", ", ".join(writers) or "Not recorded"),
        ("Reviewed by", reviewed or "Nobody yet"),
        ("Approved by", approved or "Nobody yet"),
        ("Still open", f"{open_topics} topics, listed in the last chapter"),
        ("Request", state.run_id),
    ]
    return Cover(material.product, title, material.title, rows, history, status)


def _history(
    material: Material, sources: Sequence[str]
) -> list[tuple[str, str, str, str]]:
    """Every version: 0.1, 0.2 and so on until a person approves, and then 1.0."""
    state = material.state
    known: dict[str, str] = {}
    events: list[tuple[str, str, str, bool]] = []
    for attempt in state.attempts:
        names = [
            n for n in sources if attempt.files.get(n, known.get(n)) != known.get(n)
        ]
        if not names:
            continue
        new = list(dict.fromkeys(_called(material, n) for n in names if n not in known))
        old = list(dict.fromkeys(_called(material, n) for n in names if n in known))
        known.update({name: attempt.files[name] for name in names})
        said = [f"Wrote the {_listed(new)}"] if new else []
        said += [f"Changed the {_listed(old)}"] if old else []
        who = material.titles.get(attempt.agent, attempt.agent)
        at = attempt.ended_at or attempt.started_at
        events.append((at, who, ". ".join(said) + ".", False))
    for approval in state.approvals:
        if approval.gate == DESIGNED:
            text = "Approved at Gate 2, before building."
            events.append((approval.at, approval.by, text, True))
    rows, whole, small = [], 0, 0
    for at, who, what, approves in sorted(events, key=lambda event: event[0]):
        whole, small = (whole + 1, 0) if approves else (whole, small + 1)
        rows.append((f"{whole}.{small}", at[:10], who, what))
    return rows


def _approved(state: RunState, sources: Sequence[str]) -> str:
    """Who approved these files as they are now, and when."""
    now = state.versions
    for approval in reversed(state.approvals):
        if approval.gate == DESIGNED and all(
            approval.files.get(name) == now[name] for name in sources if name in now
        ):
            return f"{approval.by} on {approval.at[:10]}"
    return ""


def _called(material: Material, name: str) -> str:
    start = f"{folder_of(material.app)}/" if material.app else ""
    return CALLED.get(name.removeprefix(start), "decisions")


# The documents.


def _solution(m: Material, t: _Text) -> None:
    t.chapter("About this document")
    t.write(
        f"This is what {m.product} will do, for whom, what is left out, and how each "
        "part is accepted. It is for the client and for management. The other three "
        "documents hold the technical details."
    )
    t.write(f"It covers this request: **{m.title}**.")
    t.topic(
        "In short",
        m.part(DESIGN, "In short"),
        "Needed: what is built, where it runs and what could go wrong most easily.",
    )

    t.chapter("Purpose and people")
    t.topic(
        "Goal", m.part(PRD, "Goal"), "Needed: who gets what from this product, and why."
    )
    whole = m.part(PLAN, "Goal")
    if whole:
        t.topic("Goal of the whole product", whole, "")
    t.topic(
        "Who uses it",
        m.part(PRD, "Users") or m.part(PLAN, "Who uses it"),
        "Needed: each kind of user, and what they do.",
    )
    rights = m.part(PLAN, "Roles and rights")
    t.topic(
        "Who may do what",
        rights,
        "Needed: for each role, what they can see and change.",
    )
    if m.part(PLAN, "Terms"):
        t.topic("Terms", m.part(PLAN, "Terms"), "")

    t.chapter("Scope")
    wanted = documents.requirements(m.text(PRD))
    m.part(PRD, "Requirements")
    rows = [("Number", "What it does", "In detail")]
    rows += [(r.name, r.title, _first_line(r.body)) for r in wanted]
    t.topic(
        "What is included",
        _table(rows) if wanted else "",
        "Needed: every ability of the product, with its number.",
    )
    for title, heading, needed in (
        (
            "What is left out",
            "Out of scope",
            "Needed: what a reader could expect, but won't get.",
        ),
        ("Ideas for later", "Later", "Needed: useful ideas that nobody asked for yet."),
    ):
        t.topic(title, m.part(PRD, heading), needed)
    for title, name, heading in (
        ("Left out of the whole product", PLAN, "Left out"),
        ("What must stay the same", PRD, "Must stay the same"),
    ):
        text = m.part(name, heading)
        if text and not says_nothing(text):
            t.topic(title, text, "")

    t.chapter("Milestones and acceptance")
    t.topic(
        "Milestones",
        m.part(PLAN, "Releases"),
        "Needed: what is delivered in which order. For one small app, say that it is "
        "delivered in one go.",
    )
    if m.part(PLAN, "Scope"):
        t.topic("What each milestone holds", m.part(PLAN, "Scope"), "")
    t.topic(
        "When it is accepted",
        m.part(PRD, "Done when") or _accepted(wanted),
        "Needed: what a person can try, to see that it is done.",
    )

    t.chapter("How it looks")
    _screens(m, t)

    t.chapter("Size, speed and other systems")
    _targets(m, t)
    t.said(
        "Connections to other systems",
        _said(
            m,
            r"integrat|other systems?|third part|outside service|webhook"
            r"|\bimport(?:s|ed)? from|single sign-on|company login|email service"
            r"|\bemail (?:is sent|sending)",
            (DESIGN, PRD, PLAN),
        ),
        "Needed: each system it talks to, what goes over, and what happens when that "
        "system is down.",
    )

    t.chapter("Risks, decisions and assumptions")
    threats = _threats(m)
    m.part(THREATS, "Threats")
    rows = [("Risk", "How serious", "What is done about it")]
    rows += [(title, level, fields.get("Fix", "")) for level, title, fields in threats]
    t.topic(
        "Risks for security",
        _table(rows) if threats else _none_if(m.text(THREATS)),
        "Needed: what could go wrong, how serious it is, and what is done about it.",
        "The Security Reviewer found none.",
    )
    t.topic(
        "Decisions",
        "\n".join(f"- {_title_of(text)}" for _, text in m.records())
        or m.part(PLAN, "Decisions"),
        "Needed: the choices that shape the product, and why they were made.",
    )
    if m.records() and m.part(PLAN, "Decisions"):
        t.topic("Decisions about the whole product", m.part(PLAN, "Decisions"), "")
    t.topic(
        "Assumptions",
        "\n\n".join(
            text
            for text in (
                m.part(PRD, "Assumptions"),
                m.part(DESIGN, "What I assumed"),
            )
            if text and not says_nothing(text)
        ),
        "Needed: what nobody said, and what was assumed instead.",
    )
    if m.part(PLAN, "Open questions"):
        t.topic("Open questions", m.part(PLAN, "Open questions"), "")
    _rest(m, t, "More from the requirements", PRD, leave=("Changes",))

    if wanted:
        t.chapter("How each requirement is checked")
        t.write("The product passes when every one of these is true.")
        for one in wanted:
            t.write(f"### {one.name}: {one.title}")
            t.write(_first_line(one.body))
            t.write("\n".join(f"- **{n}.{x}:** {text}" for n, x, text in one.checks))


def _architecture(m: Material, t: _Text) -> None:
    t.chapter("About this document")
    t.write(
        f"This is how {m.product} is built: its parts, how they work together, where "
        "it runs, and what happens when something fails. It is for engineers."
    )
    t.topic(
        "In short",
        m.part(DESIGN, "In short"),
        "Needed: what is built, where it runs and what could go wrong most easily.",
    )

    t.chapter("What it has to reach")
    _targets(m, t)

    t.chapter("Parts and flows")
    if m.opening(DESIGN):
        t.write(m.opening(DESIGN))
    t.topic(
        "Parts",
        m.part(DESIGN, "Parts"),
        "Needed: each part, what it owns, and what changes.",
    )
    t.topic(
        "Main flows",
        _flows(m.part(DESIGN, "Main flow")),
        "Needed: the steps between the parts for the most important actions.",
    )
    t.topic(
        "Calls between the screens and the server",
        m.part(DESIGN, "API"),
        "Needed: each call, who may use it, and when it refuses.",
        "There are none.",
    )
    if m.text(CONTRACT):
        t.part("Agreement between the apps")
        t.write(re.sub(r"\A\s*# .*\n", "", m.text(CONTRACT)))
    if m.part(DESIGN, "Pages and situations"):
        t.topic("Pages and situations", m.part(DESIGN, "Pages and situations"), "")
    t.topic(
        "Tools",
        m.part(DESIGN, "Tools"),
        "Needed: each tool, and why it was chosen.",
    )
    t.topic(
        "New tools",
        m.part(DESIGN, "New in the stack"),
        "Needed: each tool that is not used today, and why it is worth it.",
        "None. Everything it uses is used today or is in our standards.",
    )

    t.chapter("Identity and rights")
    t.said(
        "How people sign in",
        _requirement_lines(m, SIGN_IN),
        "Needed: how people sign in, how long that lasts, and how it ends.",
    )

    t.chapter("Running it")
    t.said(
        "Where it runs and how a new version gets there",
        _said(
            m,
            r"runs on\b|terraform|environments?\b(?! variable)|deploy|go-live"
            r"|\bnew version\b|hosted",
            (DESIGN,),
        ),
        "Needed: every environment, how a new version goes live, and who approves it.",
    )
    t.said(
        "When something fails",
        _said(
            m,
            r"\bfail(?:s|ure)\b|may be down|may be lost|is down\b|\boffline\b"
            r"|no internet|connection is lost|lost connection|unreachable",
            (DESIGN,),
        ),
        "Needed: for each part, what happens when it is down, and how it recovers.",
    )
    t.topic(
        "Going back to the version before",
        m.part(DATA, "Going back"),
        "Needed: how the version before is put back, and what is lost then.",
        "Nothing has to be undone.",
    )
    t.said(
        "Watching it",
        _said(m, r"\balarm|monitor|outside check|program log|alert", (DESIGN,)),
        "Needed: what is watched, when an alarm goes off, and who gets it.",
    )

    t.chapter("Points that need care")
    t.topic(
        "Easy to get wrong",
        m.part(DESIGN, "Easy to get wrong"),
        "Needed: the points where a mistake is most likely.",
    )
    t.topic(
        "Assumptions",
        m.part(DESIGN, "What I assumed"),
        "Needed: what nobody said, and what was assumed instead.",
    )
    t.topic(
        "Left out on purpose",
        m.part(DESIGN, "Not needed now"),
        "Needed: what was considered and isn't built, with the reason.",
    )
    _rest(m, t, "More from the Architect", DESIGN, leave=("Requirements",))

    t.chapter("Decisions")
    records = m.records()
    if not records:
        t.missing(
            "Records of decisions",
            "Needed: each choice that is hard to change later, with what else was "
            "considered.",
        )
    for _, text in records:
        t.part(_title_of(text))
        text = re.sub(r"\A\s*# .*\n", "", text)
        if _approved(m.state, [m.at(DESIGN)]):
            # The Architect proposes. The approval at Gate 2 is what decides.
            text = re.sub(r"^Status: proposed", "Status: approved", text, flags=re.M)
        t.write(text)

    t.chapter("How each requirement is met")
    met = m.part(DESIGN, "Requirements")
    if met:
        t.write(met)
    else:
        t.missing("Requirements", "Needed: for each requirement, which part meets it.")


def _database(m: Material, t: _Text) -> None:
    t.chapter("About this document")
    t.write(
        f"This is what {m.product} keeps: every table and column, what identifies a "
        "row, what is personal, and how data is moved and kept. It is for engineers."
    )
    if m.opening(DATA):
        t.write(m.opening(DATA))

    tables = m.part(DATA, "Tables")
    pieces = re.split(r"^### (.+)$", tables, flags=re.MULTILINE)
    named = list(zip(pieces[1::2], pieces[2::2], strict=True))
    t.chapter("Tables")
    rows = [("Table", "Columns described", "Key or unique")]
    rows += [
        (name, str(len(list(documents.table_rows(text)))), _keys_of(text) or "–")
        for name, text in named
    ]
    t.topic(
        "All tables",
        _table(rows) if named else tables,
        "Needed: every table, and what it holds.",
        "None. This product keeps nothing in a database.",
    )
    if pieces[0].strip() and named:
        t.write(pieces[0].strip())
    for name, text in named:
        t.part(f"Table {name}")
        t.write(text.strip())
    if m.part(PLAN, "Data"):
        t.topic("Data of the whole product", m.part(PLAN, "Data"), "")

    if says_nothing(tables) and tables:
        t.chapter("What doesn't apply")
        t.write(
            "Keys, indexes, rights, size, growth, backup and changes of the database: "
            "there is no database."
        )
        t.topic(
            "Personal data",
            m.part(DATA, "Personal data"),
            "Needed: what is kept about people, and where.",
            "None. Nothing about people is kept.",
        )
        for heading in ("Migration", "Going back"):
            m.part(DATA, heading)
        _rest(m, t, "More from the Architect", DATA)
        return

    t.chapter("How data is found and guarded")
    t.said(
        "How tables belong together",
        [*_pointers(named), *_said(m, r"foreign key", (DATA,))],
        "Needed: which column points to which table, and what happens on deletion.",
    )
    t.said(
        "Indexes",
        [
            *_said(m, r"\bindex(?:es)?\b|only once", (DATA,)),
            *_said(m, r"\bindex(?:es)?\b", (DESIGN,), ("Not needed now",)),
        ],
        "Needed: each index, and the question that it makes fast.",
    )
    t.said(
        "Rights of the app's own login",
        _said(m, r"database login|app login|row[- ]level|\bpolic(?:y|ies)\b", (DATA,)),
        "Needed: which login may read, add, change and delete in which table.",
    )

    t.chapter("Personal data and how long data is kept")
    t.topic(
        "Personal data",
        m.part(DATA, "Personal data"),
        "Needed: which columns are about people.",
        "None. Nothing about people is kept.",
    )
    t.said(
        "How long data is kept",
        [*_target_lines(m, r"kept for"), *_said(m, KEPT, (DATA, DESIGN, PRD))],
        "Needed: for each table, how long a row is kept and what removes it.",
    )

    t.chapter("Size, growth and backup")
    t.said(
        "Size and growth",
        [
            *_target_lines(m, r"growth|users"),
            *_said(
                m,
                r"\d[\d,]* (?:\w+ ){0,2}(?:rows|entries|users|people|staff|members)",
                (DESIGN,),
                ("What I assumed", "Not needed now"),
            ),
        ],
        "Needed: how many rows each table has at the start and in two years.",
    )
    t.said(
        "Backup",
        _said(m, r"back(?:ed )?[- ]?ups?\b|restore|may be lost", (DATA, DESIGN)),
        "Needed: how often a backup is made, how long it is kept, and when putting one "
        "back was last tried.",
    )

    t.chapter("Changing the database")
    t.topic(
        "Steps",
        m.part(DATA, "Migration"),
        "Needed: each step, and why the version before keeps working meanwhile.",
        "None. Nothing in the database changes.",
    )
    t.topic(
        "Going back",
        m.part(DATA, "Going back"),
        "Needed: how the version before is put back, and what is lost then.",
        "Nothing has to be undone.",
    )
    _rest(m, t, "More from the Architect", DATA)


def _security(m: Material, t: _Text) -> None:
    t.chapter("About this document")
    t.write(
        f"This is what {m.product} keeps about people, who could misuse it, how "
        "that is prevented, and what risk remains. It is for the client's "
        "security team."
    )
    t.topic(
        "In short",
        m.part(THREATS, "In short"),
        "Needed: whether the design is safe enough to build, and what worries most.",
    )

    if m.opening(THREATS):
        t.write(m.opening(THREATS))

    t.chapter("What is at stake")
    t.topic(
        "Data about people",
        m.part(DATA, "Personal data"),
        "Needed: what is kept about people, and how sensitive it is.",
        "None. Nothing about people is kept.",
    )
    ways = [
        row for row in documents.table_rows(m.part(THREATS, "Ways in")) if len(row) >= 3
    ]
    reach: dict[str, str] = {}
    for row in ways:
        for one in row[2].split(", "):
            reach.setdefault(one.casefold(), one[:1].upper() + one[1:])
    t.topic(
        "What someone could reach",
        f"{', '.join(reach.values())}." if reach else "",
        "Needed: what is worth attacking, such as accounts and records.",
    )

    t.chapter("Who could attack")
    people: dict[str, list[str]] = {}
    for row in ways:
        people.setdefault(row[1], []).append(row[0])
    rows = [("Who", "What is open to them")]
    rows += [(who, "; ".join(what)) for who, what in people.items()]
    t.topic(
        "Who can reach what",
        _table(rows) if people else "",
        "Needed: each kind of person, from a stranger to our own team.",
    )
    t.topic(
        "What attackers want",
        "",
        "Needed: who would attack this product, why, and how much effort they would "
        "make.",
    )

    t.chapter("How it is guarded")
    t.said(
        "How customer companies are kept apart",
        _said(
            m,
            r"own_company|company_id|company separation|tenant|belongs to a company"
            r"|(?:an)?other compan|each company|customer compan|more than one company"
            r"|single company",
            (DESIGN, DATA, PRD, PLAN),
        ),
        "Needed: how the data of one company is kept from another, at every layer.",
    )
    t.said(
        "Signing in",
        _requirement_lines(m, SIGN_IN),
        "Needed: the rules for passwords and second steps, and how sign-ins end.",
    )
    t.said(
        "Keys and secrets",
        _said(
            m,
            r"secrets?\b|encrypt|\bhashe[sd]\b|only the hash|authenticator keys?"
            r"|api keys?",
            (DESIGN, DATA, PLAN),
        ),
        "Needed: every secret, where it is kept, who can read it, and when it changes.",
    )
    t.topic(
        "Rights",
        m.part(PLAN, "Roles and rights") or _rights(m),
        "Needed: for each role, what they can see and change.",
    )
    t.topic(
        "What is handled well",
        m.part(THREATS, "Handled well"),
        "Needed: which protections were looked at and found good.",
    )

    t.chapter("Ways in and threats")
    t.topic(
        "Every way in",
        m.part(THREATS, "Ways in"),
        "Needed: each call, page and file, who can use it, and what it reaches.",
    )
    t.topic(
        "Threats",
        m.part(THREATS, "Threats"),
        "Needed: what an attacker could do, how serious it is, and the fix.",
        "The Security Reviewer found none.",
    )
    _rest(m, t, "More from the Security Reviewer", THREATS)

    t.chapter("Laws and the rights of people")
    t.said(
        "Which laws apply",
        [
            *_target_lines(m, r"laws"),
            *_said(m, r"\blaws?\b|GDPR|DPDP|regulat|HIPAA|PCI", (PRD, DATA, PLAN)),
        ],
        "Needed: the countries of its users, the laws there, and what they ask for.",
    )
    t.said(
        "Seeing, correcting and deleting one's own data",
        _said(
            m,
            r"\b(?:delet|eras)\w* .*(?:person|people|user|account|old data)"
            r"|(?:person|people|user|account)\b.* (?:delet|eras)\w*",
            (DATA, DESIGN, PLAN, PRD),
        ),
        "Needed: how a person gets, corrects and deletes what is kept about them.",
    )
    t.said(
        "How long data is kept",
        [*_target_lines(m, r"kept for"), *_said(m, KEPT, (DATA, DESIGN, PRD))],
        "Needed: for each kind of data, how long it is kept and what removes it.",
    )

    t.chapter("When something goes wrong")
    t.said(
        "After a leak",
        _said(m, r"\bleak(?:s|ed)?\b.*(?:tell|inform|report)|breach|incident", DESIGNS),
        "Needed: how a leak is noticed, who is told within how many hours, and what is "
        "done first.",
    )
    t.said(
        "What is recorded",
        [
            *_requirement_lines(m, r"\brecord every|change log|audit|history"),
            *_said(m, r"program log|\baudit|\b(?:is|are|not) logged\b", (DESIGN, DATA)),
        ],
        "Needed: which actions are recorded, who can read that, and for how long.",
    )

    t.chapter("What risk remains")
    left = [
        (title, level, fields.get("How", ""))
        for level, title, fields in _threats(m)
        if re.match(r"(?:none|nothing)\b", fields.get("Fix", ""), re.IGNORECASE)
    ]
    t.part("Risks that are accepted for now")
    if left:
        t.write(
            "Nothing is done about these now. The person who approves decides that."
        )
        t.write(_table([("Risk", "How serious", "What could happen"), *left]))
    elif m.text(THREATS):
        t.write("None. Every threat above has a fix that will be built.")
    else:
        t.missing(
            "Risks that are accepted for now",
            "Needed: what isn't prevented, and who accepts that.",
        )


LEFT_OUT = ("Out of scope", "Left out", "Not needed now", "Later")
SIGN_IN = r"sign[- ]?(?:in|out)|log[- ]?(?:in|out)\b|password|authenticator|recovery"
IN_FULL = ("API", "Requirements", "In short", "Goal", "Goal of the whole product")
KEPT = (
    r"^(?!.*backup).*(?:\bkept\b.*(?:\d|as long|forever)|stays? .*as long"
    r"|delet(?:ed|ion) .*after)"
)
DESIGNS = (DESIGN, DATA, THREATS)


# Chapters that more than one document has.


def _targets(m: Material, t: _Text) -> None:
    rows = [("Topic", "Target", "How it is measured", "From")]
    for one in documents.targets(m.text(PRD)):
        source = "Assumed" if one.assumed else "The client"
        rows.append((one.topic, one.target, one.measured, source))
    m.part(PRD, "Targets")
    designed = m.part(DESIGN, "Targets")
    t.topic(
        "Agreed targets",
        _table(rows) if len(rows) > 1 else "",
        "Needed: how many people use it, how fast it must be, how long it may be down, "
        "and which devices must work.",
    )
    t.topic(
        "Targets of the design",
        designed,
        "Needed: a number for speed, for time down and for data lost, and how each is "
        "measured.",
    )


def _screens(m: Material, t: _Text) -> None:
    """A picture of every screen of the prototype, with who sees it."""
    try:
        listed = json.loads(m.text(PAGES) or "{}").get("screens") or []
    except (json.JSONDecodeError, AttributeError):
        listed = []
    folder = m.at(PAGES).removesuffix("pages.json") + "pictures/"
    shown = [s for s in listed if f"{folder}laptop-{s.get('name')}.png" in m.files]
    if not shown:
        t.missing("Screens", "Needed: a picture of every screen.")
        return
    t.write(
        "These are pictures of the prototype. All names and data in them are made up."
    )
    for screen in shown:
        title = str(screen.get("title") or screen["name"])
        role = f", as seen by: {screen['role']}" if screen.get("role") else ""
        t.write(f"![{title}{role}]({folder}laptop-{screen['name']}.png)")
    phones = sorted(
        (n for n in m.files if re.fullmatch(rf"{re.escape(folder)}phone-\d+\.png", n)),
        key=lambda name: (len(name), name),
    )
    if phones:
        t.part("On a phone")
        for number, name in enumerate(phones, 1):
            t.write(f"![On a phone, {number} of {len(phones)}]({name})")


def _rest(
    m: Material, t: _Text, title: str, name: str, leave: Iterable[str] = ()
) -> None:
    """What no chapter has used. Nothing that an agent wrote is dropped unseen."""
    for heading in leave:
        m._used.add((name, heading))
    left = list(m.rest(name))
    if left:
        t.chapter(title)
    for heading, text in left:
        t.topic(heading, text, "")


# Finding things in what the agents wrote.


def _said(
    m: Material, pattern: str, names: Sequence[str], only: Sequence[str] = ()
) -> list[str]:
    """The lines about one subject, those that name it most often first.

    `only` keeps to these headings. Without it all count, except the long tables that
    each document already has in full.
    """
    found: dict[str, int] = {}
    for name in names:
        for heading in SECTION.findall(_without_code(m.text(name))):
            if heading not in only if only else heading in IN_FULL:
                continue
            for line in _statements(documents.part(m.text(name), heading) or ""):
                hits = len(re.findall(pattern, line, re.IGNORECASE))
                if hits:
                    # Without this, "more than one company" would read like a promise.
                    left = "Left out: " if heading in LEFT_OUT else ""
                    found.setdefault(
                        f"{left}{line} *({CALLED[name]}, {heading})*", hits
                    )
    best = sorted(found, key=lambda line: -found[line])[:MOST_SAID]
    # They stay in the order in which they were written.
    return [line for line in found if line in best]


def _statements(text: str) -> Iterator[str]:
    """Each line, row and sentence of a document, without headings and drawings."""
    header: list[str] = []
    for raw in _without_code(text).splitlines():
        line = raw.strip()
        if line.startswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
            if not header:
                header = cells
            elif not re.fullmatch(r"[\s|:-]+", line):
                rest = "; ".join(cell for cell in cells[1:] if cell.strip("-–— "))
                yield f"{cells[0]}: {rest}" if rest else cells[0]
            continue
        header = []
        if not line or line.startswith("#"):
            continue
        item = re.match(r"(?:[-*]|\d+\.)\s+(.*)", line)
        if item:
            yield item[1]
        else:
            yield from SENTENCE.split(line)


def _target_lines(m: Material, pattern: str) -> list[str]:
    return [
        f"**{one.topic}:** {one.target} *(agreed target)*"
        for one in documents.targets(m.text(PRD))
        if re.search(pattern, one.topic, re.IGNORECASE)
    ]


def _requirement_lines(m: Material, pattern: str) -> list[str]:
    return [
        f"**{one.name}, {one.title}.** {_first_line(one.body)}"
        for one in documents.requirements(m.text(PRD))
        if re.search(pattern, one.title, re.IGNORECASE)
    ]


def _threats(m: Material) -> list[tuple[str, str, dict[str, str]]]:
    """Each threat, as (how serious, title, its lines such as "Fix")."""
    text = documents.part(m.text(THREATS), "Threats") or ""
    pieces = THREAT.split(text)
    parts = zip(pieces[1::3], pieces[2::3], pieces[3::3], strict=True)
    return [(level, title, dict(FIELD.findall(body))) for level, title, body in parts]


def _rights(m: Material) -> str:
    """Who may use which call, for a product without a table of roles."""
    calls = [
        row for row in documents.table_rows(m.part(DESIGN, "API")) if len(row) >= 3
    ]
    if not calls:
        return ""
    return _table([("Call", "Who may use it"), *((r[0], r[1]) for r in calls)])


def _keys_of(table: str) -> str:
    """The columns that identify a row, by what their rules say."""
    rows = documents.table_rows(table)
    named = [row[0] for row in rows if len(row) >= 3 and IDENTIFIES.search(row[2])]
    return ", ".join(named)


def _pointers(tables: Iterable[tuple[str, str]]) -> list[str]:
    """The columns that hold the id of a row in another table."""
    return [
        f"`{name.split()[0]}.{row[0].strip('`')}`: {row[2]}"
        for name, text in tables
        for row in documents.table_rows(text)
        if len(row) >= 3 and row[0].strip("`").endswith("_id")
    ]


def _accepted(wanted: Sequence[documents.Requirement]) -> str:
    if not wanted:
        return ""
    checks = sum(len(one.checks) for one in wanted)
    return (
        f"It is accepted when all {len(wanted)} requirements pass their {checks} "
        'checks. They stand in the chapter "How each requirement is checked".'
    )


def _flows(text: str) -> str:
    """The main flow, with each drawing as a table of steps that anyone can read."""

    def steps(match: re.Match[str]) -> str:
        names: dict[str, str] = {}
        rows, number = [("Step", "From", "To", "What happens")], 0
        for raw in match[1].splitlines():
            line = raw.strip()
            if not line or line in {"sequenceDiagram", "end", "autonumber"}:
                continue
            if named := NAMED.match(line):
                names[named[1]] = (named[2] or named[1]).strip()
            elif branch := BRANCH.match(line):
                word = WORDS[branch[1]]
                rows.append(("", "", "", f"**{word}** {branch[2]}".strip()))
            elif note := NOTE.match(line):
                rows.append(("", "", "", note[1]))
            elif flow := FLOW.match(line):
                number += 1
                start, end = (
                    names.get(x.strip(), x.strip()) for x in (flow[1], flow[3])
                )
                rows.append((str(number), start, end, flow[4]))
            else:
                # A kind of drawing that this doesn't know stays as it was written.
                return match[0]
        return _table(rows)

    return re.sub(r"```mermaid\n(.*?)\n```", steps, text, flags=re.DOTALL)


WORDS = {
    "alt": "If:",
    "else": "Otherwise:",
    "opt": "Only if:",
    "loop": "Again and again:",
    "par": "At the same time:",
    "and": "And:",
    "critical": "Must not be interrupted:",
    "break": "Stops here if:",
}


# Small helpers for text.


def _table(rows: Sequence[Sequence[str]]) -> str:
    def line(cells: Iterable[str]) -> str:
        safe = (re.sub(r"(?<!\\)\|", r"\\|", " ".join(c.split())) for c in cells)
        return f"| {' | '.join(safe)} |"

    rule = f"|{' --- |' * len(rows[0])}"
    return "\n".join([line(rows[0]), rule, *(line(row) for row in rows[1:])])


def _below(text: str) -> str:
    """The text with its headings moved under the chapter that it stands in."""
    marks = re.findall(r"^(#+) ", _without_code(text), re.MULTILINE)
    if not marks:
        return text.strip()
    down = max(3 - min(len(mark) for mark in marks), 0)
    return re.sub(r"^(#+) ", rf"{'#' * down}\1 ", text.strip(), flags=re.MULTILINE)


def _without_code(text: str) -> str:
    return re.sub(r"^```.*?^```\s*$", "", text, flags=re.MULTILINE | re.DOTALL)


def _first_line(body: str) -> str:
    """What a requirement says before its sources and checks."""
    return " ".join(re.split(r"^- ", body, maxsplit=1, flags=re.M)[0].split())


def _title_of(record: str) -> str:
    found = re.search(r"^# (?:\d+\. )?(.+)$", record, re.MULTILINE)
    return found[1].strip() if found else "Decision"


def _upper(text: str) -> str:
    return text[:1].upper() + text[1:]


def _none_if(text: str) -> str:
    return "None" if text else ""


def _listed(names: Sequence[str]) -> str:
    return " and ".join([", ".join(names[:-1]), names[-1]]) if names[1:] else names[0]
