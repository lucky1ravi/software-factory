"""Draws the pictures of a design from the text that an agent wrote.

Agents write a drawing as text, in the language of Mermaid. This reads the three kinds
that the design documents use: boxes with arrows, the steps between people and parts,
and tables with the lines between them. It makes an SVG of each. No library is needed,
and nothing is sent anywhere.

A drawing names its point in a title, which whoever shows the picture puts above it.
A box has the colour of what it is, and `key` draws what each colour means. Lines run
straight, turn in right angles and go around every box.
"""

from __future__ import annotations

import heapq
import re
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from html import escape

# A new number here gives every drawing a new picture.
LOOK = "2"
# The size of a name and of what stands below it. Then the step from line to line.
SIZE, SMALL, LINE = 13.0, 11.5, 17.0
# A drawing is at most this wide. Boxes should need no more than this height, which
# is half a page. Higher than a page it can't be: then its letters get smaller.
WIDEST, HIGHEST, PAGE = 800.0, 520.0, 880.0
# Letters that keep less than this share of their size can't be read on paper.
SMALLEST = 0.85
# The narrowest and the widest box: below each other, and in a row.
WIDTHS, WIDTHS_IN_A_ROW = (118.0, 176.0), (100.0, 152.0)
# Between the boxes of a row, between two rows, and around what a group holds.
GAP, DOWN, EDGE = 34.0, 46.0, 18.0
# In a drawing from left to right: between two columns, between the boxes of a column,
# and between two rows of columns.
ALONG, BELOW, BAND = 30.0, 18.0, 42.0
# How far a line stays away from a box, and where on a side it may start.
AWAY = 12.0
SHARES = (0.5, 0.25, 0.75)
# What a line pays for a turn, for lying on another line, and for crossing one.
BEND, OVER, CROSS = 16.0, 400.0, 10.0
# More boxes, people or tables than this can't be read in one drawing.
MOST = {"flowchart": 12, "sequenceDiagram": 7, "erDiagram": 12}
# What it costs to put the words of a line on other words or on a box, and on a line
# that isn't theirs. Anything cheaper than the second is a free place.
ON_WORDS, ON_A_LINE = 1000.0, 300.0
# Which way a line runs: to the right, to the left, down and up.
ARROWS = {(1, 0): "\u2192", (-1, 0): "\u2190", (0, 1): "\u2193", (0, -1): "\u2191"}
# Where the words of lines would lie on each other, the rows are tried this much
# further apart: a line of words more, then two.
MORE_ROOM = (22.0, 44.0)
# So many times more, or so many lines for each box that is allowed, and laying the
# drawing out would take minutes. Nobody could read the result, so it isn't drawn.
FAR_TOO_MANY, LINES_EACH = 3, 6
# More letters than this don't fit a box: in its name, and in a line below it.
LETTERS = (28, 34)
INK, GREY, PALE, SOFT = "#1f2a3c", "#5b6475", "#c3cad6", "#8a94a6"
FACE = "Arial, Helvetica, 'DejaVu Sans', sans-serif"
# What a box is: its ground, its edge, and what the key says about it.
KINDS = {
    "people": ("#eaf2fd", "#3b7dd8", "People and what they use"),
    "entry": ("#efeafb", "#7256c9", "The way in and its checks"),
    "service": ("#e3f5ee", "#2f9e77", "Our own programs and jobs"),
    "data": ("#e8ecf2", "#44546f", "Where data is kept"),
    "message": ("#fdeaf1", "#d6487e", "Messages and events"),
    "outside": ("#fdeee2", "#dd7a3c", "Other companies' systems"),
    "good": ("#e5f6e5", "#3aa543", "Allowed or done"),
    "waiting": ("#fef5d7", "#d9a521", "Waiting or held"),
    "bad": ("#fde9e9", "#d64545", "Refused, failed or an attack"),
}
PLAIN = ("#ffffff", SOFT)
# East, south, west and north: the ways a line can go, and the sides of a box.
WAYS = ((1, 0), (0, 1), (-1, 0), (0, -1))

FLOW = re.compile(r"(?:flowchart|graph)\b\s*(\w+)?")
NODE = re.compile(
    r"([A-Za-z_]\w*(?:-\w+)*)\s*"
    r"(\[\(.*?\)\]|\(\[.*?\]\)|\[\[.*?\]\]|\(\(.*?\)\)|\{\{.*?\}\}"
    r"|\[.*?\]|\(.*?\)|\{.*?\})?(?::::([\w-]+))?\s*"
)
AND = re.compile(r"&\s*")
ARROW = re.compile(
    r"\s*(<)?(--|==|-\.)(?:\s*\"?([^->|=.\"][^|]*?)\"?\s*(?:--|==|\.-))?"
    r"[-=.]*([>ox])?\s*(?:\|\s*\"?(.*?)\"?\s*\|)?\s*"
)
SUBGRAPH = re.compile(
    r"^subgraph\s+([\w-]+)?\s*(?:\[\s*\"?(.*?)\"?\s*\]|\"(.*?)\")?\s*$"
)
TITLE = re.compile(r"^acc(Title|Descr)\s*:\s*(.+)$")
KIND = re.compile(r"^class\s+([\w,\s-]+?)\s+([\w-]+)$")
TURNED = re.compile(r"^direction\s+(\w+)$")
LOOKS = re.compile(r"(?:classDef|style|linkStyle|click)\b")
BROKEN = re.compile(r"\s*<br\s*/?>\s*")
MESSAGE = re.compile(r"^(.+?)\s*(<?<?--?>?>|--?[x)])\s*[+-]?(.+?)\s*:\s*(.*)$")
WHO = re.compile(r"^(?:create\s+)?(participant|actor)\s+(\S+)(?:\s+as\s+(.+))?$")
NOTE = re.compile(r"^note\s+(over|left of|right of)\s+(.+?)\s*:\s*(.+)$", re.IGNORECASE)
FRAME = re.compile(r"^(alt|opt|loop|par|critical|break|rect)\b\s*(.*)$")
OTHERWISE = re.compile(r"^(else|and|option)\b\s*(.*)$")
TOGETHER = re.compile(r"^box\b\s*(\S*)")
ASIDE = re.compile(r"(?:autonumber|activate|deactivate|destroy|links?|properties)\b")
ENTITY = re.compile(r"^\"?([\w.-]+)\"?\s*(?:\[\s*\"?.*?\"?\s*\])?\s*\{$")
RELATION = re.compile(
    r"^\"?([\w.-]+)\"?\s+([|}o]{1,2}(?:--|\.\.)[|{o]{1,2})\s+\"?([\w.-]+)\"?"
    r"(?:\s*:\s*\"?(.*?)\"?)?$"
)
FRAMES = {"alt": "if", "opt": "only if", "loop": "again", "par": "together"}
ENDS = {"|": "one", "o": "one", "{": "many", "}": "many"}

Point = tuple[float, float]
Area = tuple[float, float, float, float]
Node = tuple[int, int]
Door = tuple[Point, Point, int, float]


@dataclass
class _Box:
    """Something that has a place: a box, a table, or a group of boxes."""

    name: str
    wide: float = 0
    high: float = 0
    # The name, and what stands below it.
    lines: list[str] = field(default_factory=list)
    shape: str = "box"
    kind: str = ""
    x: float = 0
    y: float = 0
    # For a group, what is in it. For a table, its columns.
    inside: list[_Box] = field(default_factory=list)
    columns: list[tuple[str, str]] = field(default_factory=list)
    # What a group holds stands side by side. Unknown until somebody says so.
    across: bool | None = None
    # The words as they are drawn, each line as wide as the box allows.
    head: list[str] = field(default_factory=list)
    more: list[str] = field(default_factory=list)

    @property
    def middle(self) -> Point:
        return self.x + self.wide / 2, self.y + self.high / 2

    @property
    def area(self) -> Area:
        return self.x, self.y, self.x + self.wide, self.y + self.high

    @property
    def solid(self) -> bool:
        """Whether a line has to go around it."""
        return self.shape not in ("group", "page")

    @property
    def plain(self) -> bool:
        """Whether it is a box with words, as wide and as high as its neighbours."""
        return self.shape not in ("group", "page", "table")

    def move(self, x: float, y: float) -> None:
        self.x, self.y = self.x + x, self.y + y
        for one in self.inside:
            one.move(x, y)

    def everything(self) -> Iterator[_Box]:
        yield self
        for one in self.inside:
            yield from one.everything()


@dataclass(frozen=True)
class _Line:
    start: str
    end: str
    label: str = ""
    dashed: bool = False
    head: bool = True
    tail: bool = False
    thick: bool = False
    # Between tables: how many rows can stand at each end, "one" or "many".
    ends: tuple[str, str] = ("", "")
    # What a second line between the same two boxes says on its way back. Both are
    # drawn as one line then, and None means that there is no such line.
    back: str | None = None


def draw(text: str) -> str | None:
    """The drawing as an SVG, or None for a kind that this can't read."""
    lines = _lines(text)
    if not lines:
        return None
    try:
        rest = _titled(lines[1:])[2]
        if found := FLOW.match(lines[0]):
            page, arrows = _read_boxes(rest)
            page.across = (found[1] or "").upper() in ("LR", "RL")
            if _beyond("flowchart", page, arrows):
                return None
            return _sheet(*_boxes(page, arrows))
        if lines[0] == "sequenceDiagram":
            return _sheet(*_steps(rest))
        if lines[0] == "erDiagram":
            page, arrows = _read_tables(rest)
            if _beyond("erDiagram", page, arrows):
                return None
            return _sheet(*_with_ends(*_boxes(page, arrows)))
    except _UnreadableError:
        return None
    return None


def _share(area: Area) -> float:
    """How much of their size the letters of a drawing keep when it fills a page."""
    return min(WIDEST / (area[2] - area[0]), PAGE / (area[3] - area[1]))


def _beyond(kind: str, page: _Box, arrows: Sequence[_Line]) -> bool:
    """Whether a drawing has far more in it than anybody could read."""
    boxes = len([box for box in page.everything() if box.solid])
    return boxes > FAR_TOO_MANY * MOST[kind] or len(arrows) > LINES_EACH * MOST[kind]


def title_of(text: str) -> str:
    """What a drawing says about itself in its title. Empty when it has none."""
    return said_of(text)[0]


def said_of(text: str) -> tuple[str, str]:
    """The title of a drawing, and the sentence that it adds to it.

    They aren't in the picture. They stand above it, as text that can be found.
    """
    lines = _lines(text)
    return _titled(lines[1:])[:2] if lines else ("", "")


def has_kinds(text: str) -> bool:
    """Whether a drawing gives one of its boxes the colour of what it is."""
    lines = _lines(text)
    if not lines:
        return False
    rest = _titled(lines[1:])[2]
    try:
        if FLOW.match(lines[0]):
            boxes = list(_read_boxes(rest)[0].everything())
        elif lines[0] == "sequenceDiagram":
            boxes = list(_cast(rest).values())
        else:
            return False
    except _UnreadableError:
        return False
    return any(box.kind in KINDS or box.shape == "store" for box in boxes)


def faults(text: str) -> list[str]:
    """What keeps a drawing from being drawn well, in words for whoever wrote it."""
    lines = _lines(text)
    if not lines:
        return ["it is empty."]
    flow = FLOW.match(lines[0])
    kind = "flowchart" if flow else lines[0]
    if kind not in MOST:
        return ["only a `flowchart`, a `sequenceDiagram` or an `erDiagram` is drawn."]
    title, _, rest = _titled(lines[1:])
    found: list[str] = []
    area: Area | None = None
    joined = 0
    lost: list[str] = []
    try:
        if kind == "sequenceDiagram":
            count, what = len(_cast(rest)), "people and parts"
            area = _steps(rest)[1] if count else None
        else:
            page, arrows = _read_boxes(rest) if flow else _read_tables(rest)
            if flow:
                page.across = (flow[1] or "").upper() in ("LR", "RL")
                found += [*_of_kinds(page), *_of_words(page)]
            count, joined = len([b for b in page.everything() if b.solid]), len(arrows)
            what = "boxes" if flow else "tables"
            # One that is too full gets no place on a page, so it has no size.
            if count and not _beyond(kind, page, arrows) and count <= MOST[kind]:
                _, area, lost = _placed(page, arrows)
    except _UnreadableError as error:
        return [f"this line of it can't be read: `{error}`."]
    if not count:
        return ["nothing is in it."]
    if not title:
        found.append(
            "it needs a title that says what to see in it, in a line such as "
            "`accTitle: Every way to the data leads through the application`."
        )
    if count > MOST[kind]:
        found.append(
            f"it has {count} {what}, and nobody reads more than {MOST[kind]} in one "
            "drawing. Make two drawings of it."
        )
    elif joined > LINES_EACH * MOST[kind]:
        found.append(
            f"it has {joined} lines between its {what}, and nobody follows more than "
            f"{LINES_EACH * MOST[kind]} in one drawing. Make two drawings of it."
        )
    elif area and _share(area) < SMALLEST:
        found.append(
            "it is too large for a page, so its letters would be too small to read. "
            "Say less in it, or make two drawings of it."
        )
    elif lost:
        words = ", ".join(f'"{one}"' for one in lost[:4])
        found.append(
            f"the words on {len(lost)} of its lines find no room of their own and "
            f"lie on other words, on a box or on another line: {words}. Say less on "
            "the lines that run close together, say once in the text what every "
            "line would say, or make two drawings of it."
        )
    return found


def _of_kinds(page: _Box) -> Iterator[str]:
    kinds = ", ".join(f"`{kind}`" for kind in KINDS)
    boxes = [box for box in page.everything() if box is not page]
    for kind in sorted({box.kind for box in boxes if box.kind} - set(KINDS)):
        yield f"`{kind}` is no kind of box. The kinds are: {kinds}."
    bare = [b.lines[0] for b in boxes if b.shape in ("box", "round") and not b.kind]
    if bare:
        names = ", ".join(f'"{name}"' for name in bare[:4])
        more = f" and {len(bare) - 4} more" if len(bare) > 4 else ""
        yield (
            "these boxes need to say what they are, as in `A[Name]:::service`: "
            f"{names}{more}. The kinds are: {kinds}."
        )


def _of_words(page: _Box) -> Iterator[str]:
    name, below = LETTERS
    wordy = [
        box.lines[0]
        for box in page.everything()
        if (box.plain or box.shape == "group")
        and (
            len(box.lines[0]) > name
            or len(box.lines) > 3
            or any(len(line) > below for line in box.lines[1:])
        )
    ]
    if wordy:
        names = ", ".join(f'"{one}"' for one in wordy[:4])
        more = f" and {len(wordy) - 4} more" if len(wordy) > 4 else ""
        yield (
            f"these boxes say too much: {names}{more}. A box has a name of at most "
            f"{name} letters and, after `<br/>`, one or two lines of at most {below} "
            "letters each. The rest belongs in the text or in a table."
        )


def in_words(text: str) -> list[tuple[str, ...]]:
    """The same drawing as rows of a table, for a place that can't show pictures."""
    lines = _lines(text)
    if not lines:
        return []
    rest = _titled(lines[1:])[2]
    try:
        if lines[0] == "sequenceDiagram":
            return [("Step", "From", "To", "What happens"), *_told(rest)]
        if FLOW.match(lines[0]):
            page, arrows = _read_boxes(rest)
        elif lines[0] == "erDiagram":
            page, arrows = _read_tables(rest)
        else:
            return []
    except _UnreadableError:
        return []
    names = {box.name: " ".join(box.lines[:1]) for box in page.everything()}
    rows = [
        (names[one.start], names[one.end], _in_full(one))
        for one in arrows
        # A line to a group that was left empty leads nowhere.
        if one.start in names and one.end in names
    ]
    return [("From", "To", "What"), *rows]


def _in_full(line: _Line) -> str:
    """The words on a line, and between tables how many rows stand at its ends."""
    if not line.ends[0]:
        return line.label
    ends = f"{line.ends[0]} to {line.ends[1]}"
    return f"{line.label} ({ends})" if line.label else ends


def _told(lines: Sequence[str]) -> Iterator[tuple[str, ...]]:
    names, count = {key: box.lines[0] for key, box in _cast(lines).items()}, 0
    for line in lines:
        if found := FRAME.match(line):
            word = FRAMES.get(found[1], found[1])
            yield "", "", "", f"**{word.capitalize()}:** {_said(found[2])}"
        elif found := OTHERWISE.match(line):
            word = "Otherwise" if found[1] != "and" else "And"
            yield "", "", "", f"**{word}:** {_said(found[2])}"
        elif found := NOTE.match(line):
            yield "", "", "", _said(found[3])
        elif found := MESSAGE.match(line):
            count += 1
            start, end = names[found[1].strip()], names[found[3].strip()]
            yield str(count), start, end, _said(found[4])


class _UnreadableError(ValueError):
    """A line that this doesn't understand. The words are shown instead."""


def _lines(text: str) -> list[str]:
    """The lines of a drawing that say something. A title above it moves into it."""
    found = [line.strip() for line in text.strip().splitlines()]
    found = [line for line in found if line and not line.startswith("%%")]
    if found and found[0] == "---" and "---" in found[1:]:
        end = found.index("---", 1)
        named = [line[6:].strip() for line in found[1:end] if line.startswith("title:")]
        found = found[end + 1 :]
        if named and found:
            found.insert(1, f"accTitle: {named[0]}")
    return found


def _titled(lines: Sequence[str]) -> tuple[str, str, list[str]]:
    """The title of a drawing, the sentence below it, and the lines of the drawing."""
    title, told, rest, open_ = "", "", [], False
    for line in lines:
        if open_:
            open_ = line != "}"
            told = told if line == "}" else f"{told} {_said(line)}".strip()
        elif found := TITLE.match(line):
            if found[1] == "Title":
                title = _said(found[2])
            else:
                told = _said(found[2])
        elif re.match(r"accDescr\s*\{", line):
            open_ = True
        else:
            rest.append(line)
    return title, told, rest


# Boxes with arrows.


def _read_boxes(lines: Sequence[str]) -> tuple[_Box, list[_Line]]:
    page = _Box("", shape="page")
    groups = [page]
    known: dict[str, _Box] = {}
    arrows: list[_Line] = []
    kinds: list[tuple[str, str]] = []
    for raw in lines:
        for line in filter(None, (part.strip() for part in raw.split(";"))):
            if line == "end":
                if len(groups) == 1:
                    raise _UnreadableError(line)
                groups.pop()
            elif found := SUBGRAPH.match(line):
                title = _said(found[2] or found[3] or found[1] or line[9:])
                group = _Box(found[1] or title, lines=[title], shape="group")
                groups[-1].inside.append(group)
                known[group.name] = group
                groups.append(group)
            elif found := TURNED.match(line):
                groups[-1].across = found[1].upper() in ("LR", "RL")
            elif found := KIND.match(line):
                kinds += [(name.strip(), found[2]) for name in found[1].split(",")]
            elif not LOOKS.match(line):
                arrows += _read_line(line, groups[-1], page, known)
    for name, kind in kinds:
        if name in known:
            known[name].kind = kind
    _without_empty_groups(page)
    return page, arrows


def _without_empty_groups(group: _Box) -> None:
    """Take out the groups that somebody left empty: there is nothing to frame."""
    for one in list(group.inside):
        if one.shape == "group":
            _without_empty_groups(one)
            if not one.inside:
                group.inside.remove(one)


def _read_line(
    line: str, group: _Box, page: _Box, known: dict[str, _Box]
) -> Iterator[_Line]:
    """`A[One] --> B & C -->|words| D`: the boxes, and the arrows between them."""
    before: list[str] = []
    arrow: re.Match[str] | None = None
    at = 0
    while at < len(line):
        here = []
        while found := NODE.match(line, at):
            here.append(_node(found, group, page, known))
            at = found.end()
            more = AND.match(line, at)
            if not more:
                break
            at = more.end()
        if not here:
            raise _UnreadableError(line)
        if arrow:
            label = _said(arrow[3] or arrow[5] or "")
            dashed, tail = arrow[2] == "-.", bool(arrow[1])
            thick, head = arrow[2] == "==", arrow[4] == ">"
            for start in before:
                for end in here:
                    yield _Line(start, end, label, dashed, head, tail, thick)
        before, arrow = here, ARROW.match(line, at)
        if at < len(line) and not arrow:
            raise _UnreadableError(line)
        at = arrow.end() if arrow else at


def _node(found: re.Match[str], group: _Box, page: _Box, known: dict[str, _Box]) -> str:
    name, words, kind = found[1], found[2] or "", found[3] or ""
    if name not in known:
        known[name] = _Box(name, lines=[name])
        group.inside.append(known[name])
    elif (
        group.shape == "group"
        and known[name].shape != "group"
        and known[name] in page.inside
    ):
        # A group that names a box from outside takes it in.
        page.inside.remove(known[name])
        group.inside.append(known[name])
    box = known[name]
    if words and box.shape != "group":
        box.lines = _pieces(words.strip("[](){}")) or [name]
        box.shape = "store" if words.startswith("[(") else "box"
        if words.startswith(("(", "{")):
            box.shape = "round"
    box.kind = kind or box.kind
    return name


def _read_tables(lines: Sequence[str]) -> tuple[_Box, list[_Line]]:
    page, now = _Box("", shape="page"), None
    known: dict[str, _Box] = {}
    arrows: list[_Line] = []

    def table(name: str) -> _Box:
        if name not in known:
            known[name] = _Box(name, lines=[name], shape="table", kind="data")
            page.inside.append(known[name])
        return known[name]

    for line in lines:
        if now is not None:
            if line == "}":
                now = None
            else:
                kind, _, rest = line.partition(" ")
                column, _, marks = rest.strip().partition(" ")
                keys = " ".join(re.findall(r"\b(?:PK|FK|UK)\b", marks.split('"')[0]))
                now.columns.append((f"{column} {keys}".strip(), kind))
        elif found := ENTITY.match(line):
            now = table(found[1])
        elif found := RELATION.match(line):
            table(found[1])
            table(found[3])
            ends = ENDS[found[2][0]], ENDS[found[2][-1]]
            label = _said(found[4] or "")
            dashed = ".." in found[2]
            arrows.append(
                _Line(found[1], found[3], label, dashed, head=False, ends=ends)
            )
        elif re.fullmatch(r"[\w.-]+", line):
            table(line)
        else:
            raise _UnreadableError(line)
    return page, arrows


def _boxes(page: _Box, arrows: Sequence[_Line]) -> tuple[list[str], Area]:
    """Everything of a drawing with boxes, and the room that it takes."""
    parts, area, _ = _placed(page, arrows)
    return parts, area


def _placed(page: _Box, arrows: Sequence[_Line]) -> tuple[list[str], Area, list[str]]:
    """The same, and the words on lines that found no room of their own.

    Where words would lie on each other, the rows get more room between them, as
    long as the letters stay as large as they were.
    """
    if not page.inside:
        raise _UnreadableError("nothing is in it")
    arrows = _paired(_joined(arrows))
    first = _placed_with(page, arrows, 0.0)
    if not first[2]:
        return first
    size = min(SMALLEST, _share(first[1]))
    tries = {0.0: first}
    for more in MORE_ROOM:
        tries[more] = _placed_with(page, arrows, more)
        if not tries[more][2] and _share(tries[more][1]) >= size:
            return tries[more]
    good = [more for more in tries if _share(tries[more][1]) >= size]
    best = min(good, key=lambda more: (len(tries[more][2]), more))
    # Once more, so that every box stands where this picture has it.
    return _placed_with(page, arrows, best)


def _placed_with(
    page: _Box, arrows: Sequence[_Line], more: float
) -> tuple[list[str], Area, list[str]]:
    """Everything of a drawing, with so much more room between its rows."""
    across = _arranged(page, arrows, more)
    every = {box.name: box for box in page.everything() if box is not page}
    solid = [box for box in every.values() if box.solid]
    groups = [box for box in every.values() if not box.solid]
    plates = [_plate(group) for group in groups]
    wanted = [
        one
        for one in arrows
        if one.start in every and one.end in every and _apart(every, one)
    ]
    ways = _ways(wanted, every, solid, plates, across)
    under = [_framed_group(group) for group in groups]
    lines = [_lined(one, way) for one, way in zip(wanted, ways, strict=True)]
    over = [_drawn(box) for box in solid]
    over += [_named(g, plate) for g, plate in zip(groups, plates, strict=True)]
    shut = [*(box.area for box in solid), *plates]
    frames = [edge for group in groups for edge in _edges(group)]
    words, taken, lost = _words_on(wanted, ways, shut, frames)
    points = [point for way in ways for point in way]
    areas = [*(box.area for box in every.values()), *plates, *taken]
    left = min([0.0, *(a[0] for a in areas), *(x - 4 for x, _ in points)])
    top = min([0.0, *(a[1] for a in areas), *(y - 4 for _, y in points)])
    right = max([page.wide, *(a[2] for a in areas), *(x + 4 for x, _ in points)])
    low = max([page.high, *(a[3] for a in areas), *(y + 4 for _, y in points)])
    return [*under, *lines, *over, *words], (left, top, right, low), lost


def _apart(every: Mapping[str, _Box], line: _Line) -> bool:
    """Whether a line joins two things of which neither holds the other."""
    start, end = every[line.start], every[line.end]
    return start not in end.everything() and end not in start.everything()


def _joined(arrows: Sequence[_Line]) -> list[_Line]:
    """One line for several between the same two boxes, with all their words."""
    found: dict[tuple[str, str, bool, bool], _Line] = {}
    for one in arrows:
        key = one.start, one.end, one.head, one.tail
        if key in found:
            first = found[key]
            words = "; ".join(filter(None, (first.label, one.label)))
            ends = one.ends if first.ends == one.ends else ("", "")
            dashed = first.dashed and one.dashed
            one = replace(one, label=words, ends=ends, dashed=dashed)
        found[key] = one
    return list(found.values())


def _paired(arrows: Sequence[_Line]) -> list[_Line]:
    """One line for a line there and a line back, with an arrow at both ends.

    Two lines side by side leave no room for their words, and nobody can tell which
    words belong to which of them.
    """
    plain = {
        (one.start, one.end): one
        for one in arrows
        if one.head and not one.tail and not one.ends[0] and one.start != one.end
    }
    found: list[_Line] = []
    gone: set[tuple[str, str]] = set()
    for one in arrows:
        there, back = (one.start, one.end), (one.end, one.start)
        other = plain.get(back) if plain.get(there) is one else None
        if there in gone:
            continue
        if other is None or (other.dashed, other.thick) != (one.dashed, one.thick):
            found.append(one)
            continue
        found.append(replace(one, tail=True, back=other.label))
        gone.add(back)
    return found


# Where everything stands.


def _arranged(page: _Box, arrows: Sequence[_Line], more: float = 0.0) -> bool:
    """Give everything its place, so that the letters stay as large as they can.

    A drawing runs the way that its writer asked for. It runs the other way when
    only that lets it fit on a page. Says whether it runs from left to right.
    """
    asked = bool(page.across)
    best: dict[bool, tuple[tuple[float, int, float], float]] = {}
    for across in (asked, not asked):
        tries = [
            (_laid_out(page, arrows, across, wide, more), wide)
            for wide in _widths(page, across)
        ]
        best[across] = max(tries)
    fits, other = best[asked][0][0], best[not asked][0][0]
    across = asked if fits >= 1 or other <= fits * 1.15 else not asked
    _laid_out(page, arrows, across, best[across][1], more)
    return across


def _laid_out(
    page: _Box, arrows: Sequence[_Line], across: bool, wide: float, more: float = 0.0
) -> tuple[float, int, float]:
    """Give everything its place, with boxes this wide. Says how good that is.

    First how much of their size the letters keep on a page, then how seldom a row
    had to go on below, then how wide the boxes are.
    """
    for box in page.everything():
        box.x = box.y = 0.0
    _sized(page, wide)
    breaks = _lay_out(page, arrows, WIDEST, across, more)
    fits = min(1.0, WIDEST / page.wide, HIGHEST / page.high)
    return round(fits, 2), -breaks, wide


def _widths(page: _Box, across: bool) -> list[float]:
    """How wide the boxes of a drawing can be: first as wide as their words like."""
    boxes = [box for box in page.everything() if box.plain]
    if not boxes:
        return [0.0]
    least, most = WIDTHS_IN_A_ROW if across else WIDTHS
    lines, words = zip(*(_room_for(box) for box in boxes), strict=True)
    # No word may be wider than its box.
    least = float(round(max(least, max(words) + 20)))
    found = [float(round(min(max(least, max(lines) + 24), max(most, least))))]
    while found[-1] - 14 > least:
        found.append(found[-1] - 14)
    return found if found[-1] == least else [*found, least]


def _room_for(box: _Box) -> tuple[float, float]:
    """How wide the words of a box are with each line in one, and its longest word."""
    sizes = [(SIZE, True), *[(SMALL, False)] * (len(box.lines) - 1)]
    both = list(zip(box.lines, sizes, strict=True))
    lines = [_wide(text, size, bold) for text, (size, bold) in both]
    words = [
        _wide(word, size, bold) for text, (size, bold) in both for word in text.split()
    ]
    return max(lines), max(words, default=0.0)


def _sized(page: _Box, wide: float) -> None:
    """Give every box its size. The boxes of one drawing are equally wide."""
    for box in page.everything():
        if box.shape == "table":
            rows = [
                _wide(a, SMALL, bold=True) + _wide(b, SMALL) + 34
                for a, b in box.columns
            ]
            name = _wide(box.name, SIZE, bold=True) + 26
            box.wide = float(round(max([150.0, name, *rows])))
            box.high = 27 + LINE * len(box.columns) + (7 if box.columns else 0)
        elif box.solid:
            _worded(box, wide)


def _worded(box: _Box, wide: float, edge: float = 10) -> None:
    """Break the words of a box into lines, and make it as high as they need."""
    room = wide - 2 * edge
    box.head = _wrapped(box.lines[0], room, SIZE, bold=True)
    box.more = [line for text in box.lines[1:] for line in _wrapped(text, room, SMALL)]
    box.wide = wide
    box.high = 22 + LINE * len(box.head) + (15 * len(box.more) + 2 if box.more else 0)


def _lay_out(
    group: _Box, arrows: Sequence[_Line], room: float, across: bool, more: float = 0.0
) -> int:
    """Give everything in a group its place, from the inside out.

    Says how often a row or a column found no room and went on below. `more` is room
    that the rows get on top, for the words of lines that run close together.
    """
    framed = group.shape == "group"
    side, top = (EDGE, EDGE + 10) if framed else (0.0, 0.0)
    breaks = 0
    for one in group.inside:
        if one.shape == "group":
            turned = across if one.across is None else one.across
            breaks += _lay_out(one, arrows, room - 2 * side, turned, more)
    layers = _layers(group.inside, arrows)
    links = _links(group, arrows)
    wide_at, high_at, level = _words_between(group, arrows, layers)
    count = range(len(layers))
    if across:
        gaps = [
            max(ALONG, wide_at.get(number, 0.0) + 18) + 2 * more for number in count
        ]
        wide, high, more = _in_columns(layers, links, room - 2 * side, gaps)
    else:
        gap = max(GAP, level + 18)
        downs = [max(DOWN, high_at.get(number, 0.0) + 30) + more for number in count]
        wide, high, more = _in_rows(layers, links, room - 2 * side, gap, downs)
    title = 0.0
    if framed:
        # A long name takes two lines, so that lines from above find their way in.
        name = group.lines[0]
        whole = _wide(name, SMALL, bold=True)
        rooms = [
            max(96.0, wide * 0.45),
            *(whole * share / 10 for share in range(6, 10)),
        ]
        halves = (_wrapped(name, room, SMALL, bold=True) for room in rooms)
        group.head = next((lines for lines in halves if len(lines) <= 2), [name])
        top += 15 * (len(group.head) - 1)
        title = max(_wide(line, SMALL, bold=True) for line in group.head) + 44
    inner = max(wide, title)
    for one in group.inside:
        one.move(side + round((inner - wide) / 2), top)
    group.wide, group.high = inner + 2 * side, top + high + side
    return breaks + more


def _links(group: _Box, arrows: Sequence[_Line]) -> dict[str, list[tuple[_Box, _Box]]]:
    """For each thing in a group, its lines to the other things in the group.

    Each line is the box at its own end, and the box at the other end.
    """
    home = {b.name: one.name for one in group.inside for b in one.everything()}
    box = {b.name: b for one in group.inside for b in one.everything()}
    found: dict[str, list[tuple[_Box, _Box]]] = {one.name: [] for one in group.inside}
    for arrow in arrows:
        start, end = home.get(arrow.start), home.get(arrow.end)
        if start is not None and end is not None and start != end:
            found[start].append((box[arrow.start], box[arrow.end]))
            found[end].append((box[arrow.end], box[arrow.start]))
    return found


def _words_between(
    group: _Box, arrows: Sequence[_Line], layers: Sequence[Sequence[_Box]]
) -> tuple[dict[int, float], dict[int, float], float]:
    """How much room the words on the lines in a group need.

    After each layer how wide and how high the words to the next layer are, and how
    wide the widest are between two things of one layer.
    """
    home = {
        b.name: number
        for number, layer in enumerate(layers)
        for box in layer
        for b in box.everything()
    }
    child = {b.name: box.name for box in group.inside for b in box.everything()}
    wide: dict[int, float] = {}
    high: dict[int, float] = {}
    level = 0.0
    for one in arrows:
        if not one.label or one.start not in child or one.end not in child:
            continue
        if child[one.start] == child[one.end]:
            continue
        words = _wrapped(one.label, 150, SMALL)
        widest = max(_wide(word, SMALL) for word in words) + 10
        first, last = sorted((home[one.start], home[one.end]))
        if first == last:
            level = max(level, widest)
        elif last - first == 1:
            wide[first] = max(wide.get(first, 0.0), widest)
            high[first] = max(high.get(first, 0.0), 15.0 * len(words))
    return wide, high, level


def _in_rows(
    layers: Sequence[Sequence[_Box]],
    links: Mapping[str, Sequence[tuple[_Box, _Box]]],
    room: float,
    gap: float,
    downs: Sequence[float],
) -> tuple[float, float, int]:
    """Each layer a row, below the one before, as far below as `downs` says.

    Says how wide and how high all of it is, and how many rows had to go on below.
    """
    rows: list[list[_Box]] = []
    below: list[float] = []
    for layer, down in zip(layers, downs, strict=True):
        parts = _banded([box.wide for box in layer], room, [gap] * len(layer))
        rows += [[layer[number] for number in part] for part in parts]
        below += [*[DOWN] * (len(parts) - 1), down]
    y = 0.0
    for row, down in zip(rows, below, strict=True):
        _evened([box for box in row if box.plain])
        for box in row:
            box.move(0, y - box.y)
        y += max(box.high for box in row) + down
    _packed(rows, gap, flat=True)
    _beside(rows, links, gap, flat=True)
    if _reach(rows, flat=True)[1] > room:
        _packed(rows, gap, flat=True)
    left, wide = _reach(rows, flat=True)
    for row in rows:
        for box in row:
            box.move(-left, 0)
    return wide, y - below[-1], len(rows) - len(layers)


def _in_columns(
    layers: Sequence[Sequence[_Box]],
    links: Mapping[str, Sequence[tuple[_Box, _Box]]],
    room: float,
    gaps: Sequence[float],
) -> tuple[float, float, int]:
    """Each layer a column, right of the one before, as far right as `gaps` says.

    A full row of columns goes on below. Says how wide and how high all of it is,
    and how many rows of columns it took more than one.
    """
    widths = [max(box.wide for box in layer) for layer in layers]
    bands = _banded(widths, room, gaps)
    inner, y = 0.0, 0.0
    for band in bands:
        columns = [layers[number] for number in band]
        _evened([box for column in columns for box in column if box.plain])
        x = 0.0
        for column, number in zip(columns, band, strict=True):
            for box in column:
                box.move(round(x + (widths[number] - box.wide) / 2) - box.x, 0)
            x += widths[number] + gaps[number]
        _packed(columns, BELOW, flat=False)
        _beside(columns, links, BELOW, flat=False)
        top, high = _reach(columns, flat=False)
        for column in columns:
            for box in column:
                box.move(0, y - top)
        inner, y = max(inner, x - gaps[band[-1]]), y + high + BAND
    return inner, y - BAND, len(bands) - 1


def _evened(boxes: Sequence[_Box]) -> None:
    """One height for boxes that stand together. None grows by more than two lines."""
    tallest = max((box.high for box in boxes), default=0.0)
    for box in boxes:
        box.high = min(tallest, box.high + 2 * LINE)


def _banded(
    widths: Sequence[float], room: float, gaps: Sequence[float]
) -> list[list[int]]:
    """These in as few rows as the room asks for, and the rows about equally full.

    After each of them comes its gap, when another one follows in the row.
    """

    def filled(limit: float) -> list[list[int]]:
        rows: list[list[int]] = [[]]
        used = 0.0
        for number, wide in enumerate(widths):
            if rows[-1] and used + gaps[number - 1] + wide > limit:
                rows.append([])
                used = 0.0
            used += (gaps[number - 1] if rows[-1] else 0.0) + wide
            rows[-1].append(number)
        return rows

    fewest = filled(room)
    sums = {
        sum(widths[first:last]) + sum(gaps[first : last - 1])
        for first in range(len(widths))
        for last in range(first + 1, len(widths) + 1)
    }
    for limit in sorted(sums):
        if limit <= room and len(rows := filled(limit)) == len(fewest):
            return rows
    return fewest


def _packed(layers: Sequence[Sequence[_Box]], gap: float, flat: bool) -> None:
    """The things of each layer close together, around one middle for all layers."""
    for layer in layers:
        sizes = [_along(one, flat)[1] for one in layer]
        at = -(sum(sizes) + gap * (len(sizes) - 1)) / 2
        for one, size in zip(layer, sizes, strict=True):
            _put(one, at, flat)
            at += size + gap


def _beside(
    layers: Sequence[Sequence[_Box]],
    links: Mapping[str, Sequence[tuple[_Box, _Box]]],
    gap: float,
    flat: bool,
) -> None:
    """Move the things of each layer along it, towards what they are joined to.

    So a line to the next layer can run straight. The layers are rows when `flat`,
    and columns otherwise.
    """
    home = {
        b.name: number
        for number, layer in enumerate(layers)
        for one in layer
        for b in one.everything()
    }
    axis = 0 if flat else 1
    for _ in range(24):
        for number in [*range(len(layers)), *reversed(range(len(layers)))]:
            wanted = []
            for one in layers[number]:
                pulls = [
                    other.middle[axis] - own.middle[axis]
                    for own, other in links[one.name]
                    if home.get(other.name, number) != number
                ]
                pull = sum(pulls) / len(pulls) if pulls else 0.0
                wanted.append(_along(one, flat)[0] + pull)
            sizes = [_along(one, flat)[1] for one in layers[number]]
            places = _spread(wanted, sizes, gap)
            for one, place in zip(layers[number], places, strict=True):
                _put(one, place, flat)


def _spread(wanted: Sequence[float], sizes: Sequence[float], gap: float) -> list[float]:
    """Places near the wanted ones, in the same order, and none on another."""
    # Of each run of neighbours that push each other: its first, how many they are,
    # the sum of where each wants the run to start, and how long the run is.
    runs: list[list[float]] = []
    for number, (want, size) in enumerate(zip(wanted, sizes, strict=True)):
        runs.append([number, 1, want, size])
        while len(runs) > 1:
            before, last = runs[-2], runs[-1]
            if before[2] / before[1] + before[3] + gap <= last[2] / last[1]:
                break
            before[2] += last[2] - (before[3] + gap) * last[1]
            before[1] += last[1]
            before[3] += gap + last[3]
            runs.pop()
    places = []
    for first, count, total, _ in runs:
        at = total / count
        for number in range(int(first), int(first + count)):
            places.append(at)
            at += sizes[number] + gap
    return places


def _along(box: _Box, flat: bool) -> tuple[float, float]:
    """Where a box starts along a row or along a column, and how long it is."""
    return (box.x, box.wide) if flat else (box.y, box.high)


def _put(box: _Box, at: float, flat: bool) -> None:
    box.move(round(at) - box.x if flat else 0, 0 if flat else round(at) - box.y)


def _reach(layers: Sequence[Sequence[_Box]], flat: bool) -> tuple[float, float]:
    """Where the layers start along a row or a column, and how long they are.

    A group that somebody left empty has no layers at all.
    """
    ends = [_along(one, flat) for layer in layers for one in layer]
    if not ends:
        return 0.0, 0.0
    start = min(at for at, _ in ends)
    return start, max(at + size for at, size in ends) - start


def _layers(boxes: Sequence[_Box], arrows: Sequence[_Line]) -> list[list[_Box]]:
    """The boxes in layers, so that most arrows point from one layer to the next."""
    home = {b.name: i for i, box in enumerate(boxes) for b in box.everything()}
    after: dict[int, set[int]] = {i: set() for i in range(len(boxes))}
    for arrow in arrows:
        start, end = home.get(arrow.start), home.get(arrow.end)
        if start is not None and end is not None and start != end:
            after[start].add(end)
    for start, ends in after.items():
        # Two that point at each other stand side by side, not one after the other.
        for end in [end for end in ends if start in after[end]]:
            ends.discard(end)
            after[end].discard(start)
    layer = dict.fromkeys(after, 0)
    seen: set[int] = set()

    def place(at: int, above: tuple[int, ...]) -> None:
        seen.add(at)
        for end in after[at]:
            # An arrow back to something above would never end.
            if end not in above and layer[end] < layer[at] + 1:
                layer[end] = layer[at] + 1
                place(end, (*above, end))

    starts = [i for i in after if not any(i in ends for ends in after.values())]
    for at in [*starts, *after]:
        if at not in seen:
            place(at, (at,))
    found: list[list[_Box]] = []
    order: dict[int, float] = {}
    for number in sorted(set(layer.values())):
        here = [i for i in after if layer[i] == number]
        pull = {at: _pulled(at, after, order) for at in here}
        here.sort(key=pull.__getitem__)
        order |= {at: (n + 1) / (len(here) + 1) for n, at in enumerate(here)}
        found.append([boxes[i] for i in here])
    return found


def _pulled(
    at: int, after: Mapping[int, set[int]], order: Mapping[int, float]
) -> float:
    """How far to the right a box belongs, so that few arrows cross."""
    above = [order[i] for i, ends in after.items() if at in ends and i in order]
    return sum(above) / len(above) if above else 0.5


# The ways of the lines.


class _Net:
    """The lanes on which lines may run, and which pieces of them are taken."""

    def __init__(
        self, ends: Iterable[_Box], solid: Sequence[_Box], plates: Sequence[Area]
    ) -> None:
        xs: set[float] = set()
        ys: set[float] = set()
        for box in ends:
            xs |= {box.x - AWAY, box.x + box.wide + AWAY}
            ys |= {box.y - AWAY, box.y + box.high + AWAY}
            xs |= {round(box.x + box.wide * share) for share in SHARES}
            ys |= {round(box.y + box.high * share) for share in SHARES}
        for x1, y1, x2, y2 in plates:
            xs |= {x1 - 6, x2 + 6}
            ys |= {y1 - 6, y2 + 6}
        self.xs, self.ys = _lanes(xs), _lanes(ys)
        self.column = {x: i for i, x in enumerate(self.xs)}
        self.row = {y: i for i, y in enumerate(self.ys)}
        near = AWAY - 1
        self.shut: list[Area] = [
            (b.x - near, b.y - near, b.x + b.wide + near, b.y + b.high + near)
            for b in solid
        ]
        self.shut += [(x1 - 3, y1 - 3, x2 + 3, y2 + 3) for x1, y1, x2, y2 in plates]
        self.taken: dict[tuple[Node, Node], int] = {}
        # What runs through a place: 1 for a piece that lies, 2 for one that stands.
        self.through: dict[Node, int] = {}
        self._free: dict[Point, bool] = {}

    def at(self, node: Node) -> Point:
        return self.xs[node[0]], self.ys[node[1]]

    def node(self, point: Point) -> Node | None:
        """The place of a point on the lanes, if a line may be there."""
        if point[0] in self.column and point[1] in self.row and self.free(point):
            return self.column[point[0]], self.row[point[1]]
        return None

    def free(self, point: Point) -> bool:
        if point not in self._free:
            x, y = point
            self._free[point] = not any(
                x1 < x < x2 and y1 < y < y2 for x1, y1, x2, y2 in self.shut
            )
        return self._free[point]

    def way(
        self, starts: Sequence[Door], goals: Sequence[Door]
    ) -> tuple[list[Point], int, int] | None:
        """The cheapest way from one of these doors to one of those.

        Says where the way runs, and which two doors it took.
        """
        ends: dict[Node, list[int]] = {}
        for number, door in enumerate(goals):
            if (end := self.node(door[1])) is not None:
                ends.setdefault(end, []).append(number)
        if not ends:
            return None
        spots = [self.at(end) for end in ends]

        def far(node: Node) -> float:
            x, y = self.at(node)
            return min(abs(x - a) + abs(y - b) for a, b in spots)

        # Of a place, and of the way on which a line came there: what it cost, where
        # it came from, and at which door it started.
        cost: dict[tuple[Node, int], float] = {}
        came: dict[tuple[Node, int], tuple[Node, int] | None] = {}
        first: dict[tuple[Node, int], int] = {}
        heap: list[tuple[float, float, int, Node, int, int]] = []
        count = 0
        for number, (_, stub, side, price) in enumerate(starts):
            start = self.node(stub)
            if start is not None and price < cost.get((start, side), float("inf")):
                cost[start, side], came[start, side] = price, None
                first[start, side] = number
                entry = (price + far(start), price, count, start, side, -1)
                heapq.heappush(heap, entry)
                count += 1
        while heap:
            _, paid, _, node, going, goal = heapq.heappop(heap)
            if goal >= 0:
                return self._walked(came, (node, going), first[node, going], goal)
            if paid > cost.get((node, going), float("inf")):
                continue
            for number in ends.get(node, ()):
                side, price = goals[number][2], goals[number][3]
                # The last piece runs into the box, against the side it enters.
                total = paid + price + (BEND if going != (side + 2) % 4 else 0.0)
                heapq.heappush(heap, (total, total, count, node, going, number))
                count += 1
            for way in range(4):
                step = None if way == (going + 2) % 4 else self._step(node, going, way)
                if step is None:
                    continue
                after, total = step[0], paid + step[1]
                if total < cost.get((after, way), float("inf")):
                    cost[after, way], came[after, way] = total, (node, going)
                    first[after, way] = first[node, going]
                    entry = (total + far(after), total, count, after, way, -1)
                    heapq.heappush(heap, entry)
                    count += 1
        return None

    def _step(self, node: Node, going: int, way: int) -> tuple[Node, float] | None:
        """The next place in this direction, and what it costs to go there."""
        after = node[0] + WAYS[way][0], node[1] + WAYS[way][1]
        if not (0 <= after[0] < len(self.xs) and 0 <= after[1] < len(self.ys)):
            return None
        (x1, y1), (x2, y2) = self.at(node), self.at(after)
        if not (self.free((x2, y2)) and self.free(((x1 + x2) / 2, (y1 + y2) / 2))):
            return None
        price = abs(x2 - x1) + abs(y2 - y1) + (BEND if way != going else 0.0)
        price += OVER * self.taken.get(_piece(node, after), 0)
        if self.through.get(after, 0) & (2 if way % 2 == 0 else 1):
            price += CROSS
        return after, price

    def _walked(
        self,
        came: Mapping[tuple[Node, int], tuple[Node, int] | None],
        last: tuple[Node, int],
        start: int,
        goal: int,
    ) -> tuple[list[Point], int, int]:
        """The way that ends here. From now on its pieces are taken."""
        nodes = [last[0]]
        at = last
        while (before := came[at]) is not None:
            nodes.append(before[0])
            at = before
        nodes.reverse()
        for one, other in zip(nodes, nodes[1:], strict=False):
            self.taken[_piece(one, other)] = self.taken.get(_piece(one, other), 0) + 1
            mark = 1 if one[1] == other[1] else 2
            self.through[one] = self.through.get(one, 0) | mark
            self.through[other] = self.through.get(other, 0) | mark
        return [self.at(node) for node in nodes], start, goal


def _piece(one: Node, other: Node) -> tuple[Node, Node]:
    return (one, other) if one <= other else (other, one)


def _lanes(values: Iterable[float]) -> list[float]:
    """These lanes in order, with one around all of them and one in each wide gap."""
    found = sorted({float(round(value)) for value in values})
    if not found:
        return []
    found = [found[0] - 2 * AWAY, *found, found[-1] + 2 * AWAY]
    between = [
        float(round((a + b) / 2))
        for a, b in zip(found, found[1:], strict=False)
        if b - a >= 30
    ]
    return sorted({*found, *between})


def _ways(
    lines: Sequence[_Line],
    every: Mapping[str, _Box],
    solid: Sequence[_Box],
    plates: Sequence[Area],
    across: bool,
) -> list[list[Point]]:
    """The way of each line, from the edge of one box to the edge of the other."""
    ends = {name: every[name] for one in lines for name in (one.start, one.end)}
    groups = [box for box in ends.values() if not box.solid]
    net = _Net([*solid, *groups], solid, plates)
    # Which way lines run at a place on a side: out of the box, or into it.
    used: dict[tuple[str, Point], str] = {}
    found: dict[int, list[Point]] = {}

    def length(number: int) -> float:
        (x1, y1), (x2, y2) = (
            ends[lines[number].start].middle,
            ends[lines[number].end].middle,
        )
        return abs(x1 - x2) + abs(y1 - y2)

    # The short lines first: they have the fewest ways to choose from.
    for number in sorted(range(len(lines)), key=length):
        start, end = ends[lines[number].start], ends[lines[number].end]
        leaving = _doors(start, end, used, "in", across)
        arriving = _doors(end, start, used, "out", across)
        way = net.way(leaving, arriving)
        if way is None:
            found[number] = [_border(start, end.middle), _border(end, start.middle)]
            continue
        points, first, last = way
        used[start.name, leaving[first][0]] = "out"
        used[end.name, arriving[last][0]] = "in"
        found[number] = _straight([leaving[first][0], *points, arriving[last][0]])
    return [found[number] for number in range(len(lines))]


def _doors(
    box: _Box,
    other: _Box,
    used: Mapping[tuple[str, Point], str],
    against: str,
    across: bool,
) -> list[Door]:
    """Where a line may leave a box on its way to another one.

    Each is a place on the edge, the place where the line reaches its lane, the side,
    and what it costs: least on the side that looks at the other box, and there least
    where the line can run straight into the middle of the other box.
    """
    (x, y), (ox, oy) = box.middle, other.middle
    beside = other.x >= box.x + box.wide or box.x >= other.x + other.wide
    above = other.y >= box.y + box.high or box.y >= other.y + other.high
    flat, upright = (0 if ox >= x else 2), (1 if oy >= y else 3)
    # In a drawing from left to right a line runs on at the side. One that has to
    # go back, to the start of the next row, leaves below and arrives from above.
    onward = ox > x if against == "in" else ox < x
    first = flat if beside and (not above or (across and onward)) else upright
    prices = dict.fromkeys(range(4), 70.0)
    prices[upright if first == flat else flat] = 14.0 if beside and above else 30.0
    prices[first] = 0.0
    found = []
    for side, (right, down) in enumerate(WAYS):
        if side % 2:
            places = [(round(box.x + box.wide * share), share) for share in SHARES]
            if box.x + 10 <= ox <= box.x + box.wide - 10:
                places.append((round(ox), 0.0))
            edge = box.y + (box.high if down > 0 else 0)
            doors = [((float(place), edge), share) for place, share in places]
        else:
            shares = SHARES if box.high >= 56 else SHARES[:1]
            places = [(round(box.y + box.high * share), share) for share in shares]
            if box.y + 8 <= oy <= box.y + box.high - 8:
                places.append((round(oy), 0.0))
            edge = box.x + (box.wide if right > 0 else 0)
            doors = [((edge, float(place)), share) for place, share in places]
        for door, share in doors:
            stub = door[0] + right * AWAY, door[1] + down * AWAY
            # Straight at the other box is best, then the middle of the side.
            price = prices[side] + {0.0: 0.0, 0.5: 3.0}.get(share, 8.0)
            # An arrow that ends where another one starts can't be told from it.
            price += 40.0 if used.get((box.name, door)) == against else 0.0
            found.append((door, stub, side, price + AWAY))
    return found


def _straight(points: Sequence[Point]) -> list[Point]:
    """The same way without the places where it doesn't turn."""
    found = [points[0]]
    for point, after in zip(points[1:], [*points[2:], None], strict=True):
        before = found[-1]
        if point == before:
            continue
        flat = after is not None and before[1] == point[1] == after[1]
        upright = after is not None and before[0] == point[0] == after[0]
        if not (flat or upright):
            found.append(point)
    return found


def _lined(line: _Line, way: Sequence[Point]) -> str:
    """A line on its way, with its arrowheads, or with what stands at a table's end."""
    marks = ' marker-end="url(#to)"' if line.head else ""
    marks += ' marker-start="url(#from)"' if line.tail else ""
    dash = ' stroke-dasharray="5 4"' if line.dashed else ""
    thick = 2.2 if line.thick else 1.3
    drawn = (
        f'<path d="{_bent(way)}" fill="none" stroke="{GREY}" '
        f'stroke-width="{thick}"{marks}{dash}/>'
    )
    if line.ends[0] and len(way) > 1:
        drawn += _foot(way[0], way[1], line.ends[0] == "many")
        drawn += _foot(way[-1], way[-2], line.ends[1] == "many")
    return drawn


def _foot(at: Point, before: Point, many: bool) -> str:
    """At a table: a fork where many rows can stand, and a bar for one."""
    far = max(abs(before[0] - at[0]) + abs(before[1] - at[1]), 1.0)
    along = (before[0] - at[0]) / far, (before[1] - at[1]) / far
    side = -along[1], along[0]
    out = at[0] + along[0] * 10, at[1] + along[1] * 10
    if many:
        ends = [(at[0] + side[0] * n, at[1] + side[1] * n) for n in (-6, 6)]
        path = "".join(f"M{out[0]:.0f} {out[1]:.0f} L{x:.0f} {y:.0f}" for x, y in ends)
    else:
        bar = at[0] + along[0] * 6, at[1] + along[1] * 6
        path = (
            f"M{bar[0] - side[0] * 5:.0f} {bar[1] - side[1] * 5:.0f} "
            f"L{bar[0] + side[0] * 5:.0f} {bar[1] + side[1] * 5:.0f}"
        )
    return f'<path d="{path}" fill="none" stroke="{GREY}" stroke-width="1.3"/>'


def _with_ends(parts: list[str], area: Area) -> tuple[list[str], Area]:
    """A drawing of tables, with what the ends of its lines mean below it."""
    left, top, right, low = area
    y = low + 22
    marks = (
        f'<path d="M{left + 4:.0f} {y:.0f} h26 M{left + 112:.0f} {y:.0f} h26" '
        f'fill="none" stroke="{GREY}" stroke-width="1.3"/>'
        + _foot((left + 30, y), (left + 4, y), many=False)
        + _foot((left + 138, y), (left + 112, y), many=True)
    )
    words = _text(left + 38, y + 4, ["one row"], GREY, "start", size=SMALL)
    words += _text(left + 146, y + 4, ["many rows"], GREY, "start", size=SMALL)
    return [*parts, marks, words], (left, top, max(right, left + 220), y + 10)


def _words_on(
    lines: Sequence[_Line],
    ways: Sequence[Sequence[Point]],
    shut: Sequence[Area],
    frames: Sequence[tuple[Point, Point]],
) -> tuple[list[str], list[Area], list[str]]:
    """The words of each line, where they lie on nothing else. And where that is.

    The line that has the fewest free places chooses first, so that a line with much
    room doesn't take the only place of another. Last come the words that still lie
    on other words, on a box or on another line: the drawing has no room for them.
    """
    pieces = [
        (number, a, b)
        for number, way in enumerate(ways)
        for a, b in zip(way, way[1:], strict=False)
    ]
    sizes: dict[int, tuple[list[str], float, float]] = {}
    waiting: dict[int, list[tuple[float, Area]]] = {}
    where: dict[int, dict[Area, tuple[Point, Point]]] = {}
    for number, (line, way) in enumerate(zip(lines, ways, strict=True)):
        words = _said_on(line)
        if not words:
            continue
        wide = max(_wide(word, SMALL) for word in words) + 10
        high = 15.0 * len(words) + 3
        others = [*((a, b) for at, a, b in pieces if at != number), *frames]
        spots = []
        where[number] = {}
        for a, b in zip(way, way[1:], strict=False):
            for price, area in _spots(a, b, wide, high):
                on = [_shared(area, other) for other in shut]
                price += sum(ON_WORDS + share for share in on if share)
                price += ON_A_LINE * sum(_cuts(area, p, q) for p, q in others)
                spots.append((price, area))
                where[number].setdefault(area, (a, b))
        if spots:
            sizes[number] = words, wide, high
            waiting[number] = spots
    taken: dict[int, Area] = {}
    while waiting:
        choices = {}
        for number, spots in waiting.items():
            priced = [
                (
                    price
                    + sum(
                        ON_WORDS + share
                        for other in taken.values()
                        if (share := _shared(area, other))
                    ),
                    area,
                )
                for price, area in spots
            ]
            free = sum(price < ON_A_LINE for price, _ in priced)
            choices[number] = free, min(priced, key=lambda one: one[0])
        number = min(choices, key=lambda one: (choices[one][0], one))
        taken[number] = choices[number][1][1]
        del waiting[number]
    drawn: list[str] = []
    lost: list[str] = []
    for number in sorted(taken):
        area = taken[number]
        words, wide, high = sizes[number]
        if lines[number].back is not None:
            # Now it is known which way the line runs where its words stand.
            words = _said_on(lines[number], *where[number][area])
        x, y = (area[0] + area[2]) / 2, area[1] + 13
        drawn.append(
            f'<rect x="{area[0]:.0f}" y="{area[1]:.0f}" width="{wide:.0f}" '
            f'height="{high:.0f}" rx="3" fill="#ffffff" opacity="0.94"/>'
            + _text(x, y, words, GREY, size=SMALL, down=15)
        )
        rest = [*shut, *(one for at, one in taken.items() if at != number)]
        # On a line that isn't theirs, they seem to belong to that one.
        astray = any(_cuts(area, a, b) for at, a, b in pieces if at != number)
        if astray or any(_shared(area, other) > 1 for other in rest):
            lost.append(lines[number].label or lines[number].back or "")
    return drawn, [taken[number] for number in sorted(taken)], lost


def _said_on(line: _Line, a: Point = (0.0, 0.0), b: Point = (1.0, 0.0)) -> list[str]:
    """The words of a line, as they stand at the piece of it that runs from a to b.

    A line that goes there and back says which words go which way.
    """
    if line.back is None:
        return _wrapped(line.label, 150, SMALL) if line.label else []
    turn = (b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1])
    there = ARROWS.get(turn, "\u2192")
    back = ARROWS.get((-turn[0], -turn[1]), "\u2190")
    said: list[str] = []
    for mark, words in ((there, line.label), (back, line.back)):
        if words:
            first, *more = _wrapped(words, 138, SMALL)
            said += [f"{mark} {first}", *more]
    return said


def _spots(
    a: Point, b: Point, wide: float, high: float
) -> Iterator[tuple[float, Area]]:
    """Where the words of a line could stand at one of its pieces, and how well."""
    flat = a[1] == b[1]
    long = abs(a[0] - b[0]) + abs(a[1] - b[1])
    short = 60.0 - min(long, 240.0) / 4
    # A place every 40 units, the middle first.
    steps = max(1, int(long // 40))
    shares = sorted(
        {0.5, *((step + 0.5) / steps for step in range(steps))},
        key=lambda share: (abs(share - 0.5), share),
    )
    for share in shares:
        x, y = a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share
        price = short + 16.0 * abs(share - 0.5)
        # On the line itself only where the line can be seen at both ends of them.
        seen = 2 * long * min(share, 1 - share) >= (wide if flat else high) + 16
        on = price + (0.0 if seen else 150.0)
        yield on, (x - wide / 2, y - high / 2, x + wide / 2, y + high / 2)
        for turn in (-1, 1):
            if flat:
                at = y + turn * (high / 2 + 4)
                yield price + 6, (
                    x - wide / 2,
                    at - high / 2,
                    x + wide / 2,
                    at + high / 2,
                )
            else:
                at = x + turn * (wide / 2 + 5)
                yield price + 6, (
                    at - wide / 2,
                    y - high / 2,
                    at + wide / 2,
                    y + high / 2,
                )


def _cuts(area: Area, a: Point, b: Point) -> bool:
    """Whether a straight piece of a line runs through this room."""
    x1, y1, x2, y2 = area
    left, right = min(a[0], b[0]), max(a[0], b[0])
    top, low = min(a[1], b[1]), max(a[1], b[1])
    return left < x2 and right > x1 and top < y2 and low > y1


def _edges(box: _Box) -> list[tuple[Point, Point]]:
    """The four lines around a group."""
    x1, y1, x2, y2 = box.area
    corners = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    return list(zip(corners, [*corners[1:], corners[0]], strict=True))


def _bent(points: Sequence[Point], radius: float = 7) -> str:
    """A line through these points, with round corners."""
    path = f"M{points[0][0]:.0f} {points[0][1]:.0f}"
    for before, (x, y), after in zip(points, points[1:], points[2:], strict=False):
        ends = []
        for x2, y2 in (before, after):
            far = max(abs(x2 - x) + abs(y2 - y), 1)
            share = min(radius, far / 2) / far
            ends.append(f"{x + (x2 - x) * share:.0f} {y + (y2 - y) * share:.0f}")
        path += f" L{ends[0]} Q{x:.0f} {y:.0f} {ends[1]}"
    return f"{path} L{points[-1][0]:.0f} {points[-1][1]:.0f}"


def _border(box: _Box, to: Point) -> Point:
    """Where the line from the middle of a box to a point leaves the box."""
    x, y = box.middle
    across, along = to[0] - x, to[1] - y
    if not across and not along:
        return x, y
    share = min(
        box.wide / 2 / abs(across) if across else float("inf"),
        box.high / 2 / abs(along) if along else float("inf"),
    )
    return x + across * min(share, 1), y + along * min(share, 1)


def _shared(one: Area, other: Area) -> float:
    wide = min(one[2], other[2]) - max(one[0], other[0])
    high = min(one[3], other[3]) - max(one[1], other[1])
    return wide * high if wide > 0 and high > 0 else 0


# What a box, a table and a group look like.


def _colours(box: _Box) -> tuple[str, str]:
    kind = box.kind or ("data" if box.shape == "store" else "")
    return KINDS[kind][:2] if kind in KINDS else PLAIN


def _drawn(box: _Box) -> str:
    if box.shape == "table":
        return _table(box)
    ground, edge = _colours(box)
    parts = [_rect(box, ground, edge, 14 if box.shape == "round" else 6)]
    if box.shape == "store":
        parts.append(
            f'<line x1="{box.x + 3:.0f}" x2="{box.x + box.wide - 3:.0f}" '
            f'y1="{box.y + 5:.0f}" y2="{box.y + 5:.0f}" stroke="{edge}"/>'
        )
    x = box.x + box.wide / 2
    block = LINE * len(box.head) + (15 * len(box.more) + 2 if box.more else 0)
    y = box.y + (box.high - block) / 2 + 13
    parts.append(_text(x, y, box.head, bold=True))
    if box.more:
        below = y + LINE * len(box.head) + 1
        parts.append(_text(x, below, box.more, GREY, size=SMALL, down=15))
    return "".join(parts)


def _table(box: _Box) -> str:
    edge = KINDS["data"][1]
    x, y, right = box.x, box.y, box.x + box.wide
    head = (
        f'<path d="M{x:.0f} {y + 26:.0f} L{x:.0f} {y + 5:.0f} Q{x:.0f} {y:.0f} '
        f"{x + 5:.0f} {y:.0f} L{right - 5:.0f} {y:.0f} Q{right:.0f} {y:.0f} "
        f'{right:.0f} {y + 5:.0f} L{right:.0f} {y + 26:.0f} z" fill="{edge}"/>'
    )
    parts = [_rect(box, "#ffffff", edge, 5), head]
    parts.append(_text(x + 10, y + 18, [box.name], "#ffffff", "start", bold=True))
    for number, (name, kind) in enumerate(box.columns):
        at = y + 26 + LINE * (number + 1) - 2
        key = bool(re.search(r"\b(?:PK|FK)\b", name))
        parts.append(_text(x + 10, at, [name], INK, "start", bold=key, size=SMALL))
        parts.append(_text(right - 10, at, [kind], GREY, "end", size=SMALL))
    return "".join(parts)


def _framed_group(group: _Box) -> str:
    ground, edge = ("#fafbfd", PALE)
    if group.kind in KINDS:
        ground, edge = KINDS[group.kind][:2]
    return (
        f'<rect x="{group.x:.0f}" y="{group.y:.0f}" width="{group.wide:.0f}" '
        f'height="{group.high:.0f}" rx="10" fill="{ground}" fill-opacity="0.45" '
        f'stroke="{edge}" stroke-width="1.2"/>'
    )


def _plate(group: _Box) -> Area:
    """Where the name of a group stands: on its upper edge, at the left."""
    lines = group.head or group.lines[:1]
    wide = max(_wide(line, SMALL, bold=True) for line in lines) + 14
    low = group.y + 9 + 15 * (len(lines) - 1)
    return group.x + 14, group.y - 9, group.x + 14 + wide, low


def _named(group: _Box, plate: Area) -> str:
    colour = KINDS[group.kind][1] if group.kind in KINDS else GREY
    lines = group.head or group.lines[:1]
    return (
        f'<rect x="{plate[0]:.0f}" y="{plate[1]:.0f}" '
        f'width="{plate[2] - plate[0]:.0f}" height="{plate[3] - plate[1]:.0f}" '
        f'rx="4" fill="#ffffff"/>'
        + _text(plate[0] + 7, group.y + 4, lines, colour, "start", True, SMALL, 15)
    )


# Steps between people and parts.


@dataclass
class _Frame:
    top: float
    left: int
    right: int
    word: str
    others: list[tuple[float, str]] = field(default_factory=list)


def _cast(lines: Sequence[str]) -> dict[str, _Box]:
    """Everybody who takes part, in the order in which they are named."""
    found: dict[str, _Box] = {}
    open_: list[str] = []
    for line in lines:
        if together := TOGETHER.match(line):
            open_.append(together[1].lower() if together[1].lower() in KINDS else "")
        elif FRAME.match(line):
            open_.append("-")
        elif line == "end" and open_:
            open_.pop()
        elif who := WHO.match(line):
            kind = next((one for one in reversed(open_) if one != "-"), "")
            kind = kind or ("people" if who[1] == "actor" else "")
            words = _pieces(who[3] or who[2]) or [who[2]]
            found[who[2]] = _Box(who[2], lines=words, kind=kind)
        elif said := MESSAGE.match(line):
            for key in (said[1].strip(), said[3].strip()):
                found.setdefault(key, _Box(key, lines=[key]))
    return found


def _steps(lines: Sequence[str]) -> tuple[list[str], Area]:
    cast = _cast(lines)
    if not cast:
        raise _UnreadableError("nobody takes part in it")
    keys = list(cast)
    step = min(max(WIDEST / len(keys), 114.0), 200.0)
    middle = {key: step / 2 + step * i for i, key in enumerate(keys)}
    for box in cast.values():
        _worded(box, step - 20, edge=8)
    head = max(box.high for box in cast.values())
    for key, box in cast.items():
        box.high, box.x, box.y = head, middle[key] - box.wide / 2, 0
    y: float = head + 30
    right = step * len(keys)
    parts: list[str] = []
    frames: list[_Frame] = []
    open_: list[str] = []
    count = 0
    for line in lines:
        if WHO.match(line) or ASIDE.match(line):
            continue
        if TOGETHER.match(line):
            open_.append("box")
        elif found := FRAME.match(line):
            open_.append("frame")
            word = f"{FRAMES.get(found[1], found[1])} {_said(found[2])}".strip()
            y += 6
            frames.append(_Frame(y, len(keys), -1, "" if found[1] == "rect" else word))
            y += 30
        elif found := OTHERWISE.match(line):
            if frames:
                word = "or" if found[1] != "and" else "and"
                frames[-1].others.append((y, f"{word} {_said(found[2])}".strip()))
                y += 30
        elif line == "end":
            if open_ and open_.pop() == "frame" and frames:
                parts.insert(0, _framed(frames, y, step))
                y += 14
        elif found := NOTE.match(line):
            who = [keys.index(k) for k in re.split(r"\s*,\s*", found[2]) if k in cast]
            if not who:
                raise _UnreadableError(line)
            _widen(frames, who)
            wide = max(step * (max(who) - min(who) + 1) - 24, 130)
            text = _wrapped(_said(found[3]), wide - 16, SMALL)
            x = (middle[keys[min(who)]] + middle[keys[max(who)]]) / 2
            if found[1].lower() != "over":
                turn = 1 if found[1].lower().startswith("right") else -1
                x += (wide / 2 + 14) * turn
            box = _Box("", wide, 15 * len(text) + 10, x=x - wide / 2, y=y - 13)
            parts.append(_rect(box, *KINDS["waiting"][:2], 4))
            parts.append(_text(x, y + 2, text, size=SMALL, down=15))
            y += box.high + 14
            right = max(right, x + wide / 2)
        elif found := MESSAGE.match(line):
            count += 1
            start, end = found[1].strip(), found[3].strip()
            _widen(frames, [keys.index(start), keys.index(end)])
            ends = middle[start], middle[end]
            drawn, y, far = _message(ends, count, _said(found[4]), found[2], y, step)
            parts.append(drawn)
            right = max(right, far)
        else:
            raise _UnreadableError(line)
    bottom = y + 4
    lives = [
        f'<line x1="{x:.0f}" x2="{x:.0f}" y1="{head:.0f}" y2="{bottom:.0f}" '
        f'stroke="{PALE}" stroke-dasharray="3 4"/>'
        for x in middle.values()
    ]
    heads = [_drawn(box) for box in cast.values()]
    under = [part for part in parts if part.startswith("<g")]
    over = [part for part in parts if not part.startswith("<g")]
    return [*under, *lives, *heads, *over], (0.0, 0.0, right, bottom + 4)


def _message(
    ends: tuple[float, float], number: int, words: str, kind: str, y: float, step: float
) -> tuple[str, float, float]:
    """One step from somebody to somebody. Where the next goes, and how far right."""
    x1, x2 = ends
    lost, back = kind.endswith("x"), kind.startswith("--")
    colour = KINDS["bad"][1] if lost else (SOFT if back else GREY)
    mark = "lost" if lost else ("back" if back else "to")
    look = f'fill="none" stroke="{colour}" stroke-width="1.3" marker-end="url(#{mark})"'
    look += ' stroke-dasharray="5 4"' if back else ""
    if x1 == x2:
        text = _wrapped(words, step * 1.15, 12)
        high = max(15 * len(text) - 2, 18)
        path = f"M{x1:.0f} {y - 7:.0f} h26 v{high:.0f} h-24"
        drawn = _counted(x1 + 34, y + 3, number, text, "start")
        wide = max(_wide(line, 12) for line in text) + 18
        return f'<path d="{path}" {look}/>{drawn}', y + high + 22, x1 + 34 + wide
    text = _wrapped(words, max(abs(x2 - x1) - 34, 96), 12)
    line = y + 15 * (len(text) - 1) + 8
    drawn = _counted((x1 + x2) / 2, y, number, text, "middle")
    path = f"M{x1:.0f} {line:.0f} L{x2:.0f} {line:.0f}"
    return f'<path d="{path}" {look}/>{_back(drawn)}', line + 26, 0.0


def _counted(x: float, y: float, number: int, lines: Sequence[str], anchor: str) -> str:
    """The words of a step, with its number in front."""
    first = (
        f'<tspan x="{x:.0f}" y="{y:.0f}" font-weight="bold">{number}</tspan>'
        f'<tspan dx="5">{escape(lines[0])}</tspan>'
    )
    rest = "".join(
        f'<tspan x="{x:.0f}" y="{y + 15 * n:.0f}">{escape(line)}</tspan>'
        for n, line in enumerate(lines[1:], 1)
    )
    return (
        f'<text text-anchor="{anchor}" font-size="12" fill="{INK}">{first}{rest}</text>'
    )


def _back(text: str) -> str:
    """Words with a white edge, so that a line behind them doesn't cross them out."""
    return text.replace(
        "<text ", '<text paint-order="stroke" stroke="#ffffff" stroke-width="4" ', 1
    )


def _widen(frames: Iterable[_Frame], who: Sequence[int]) -> None:
    for frame in frames:
        frame.left = min(frame.left, *who)
        frame.right = max(frame.right, *who)


def _framed(frames: list[_Frame], y: float, step: float) -> str:
    frame = frames.pop()
    left, right = max(min(frame.left, frame.right), 0), max(frame.right, 0)
    # A frame inside another one is a little narrower.
    inset = 6 * len(frames) + 4
    x = step * left + inset
    wide = step * (right - left + 1) - 2 * inset
    box = _Box("", wide, y - frame.top + 4, x=x, y=frame.top - 12)
    parts = [_rect(box, "#fafbfd", "#b8c2d3", 6)]
    colour = KINDS["data"][1]
    if frame.word:
        first = _short(frame.word, wide - 18, SMALL)
        parts.append(_text(x + 9, frame.top + 3, [first], colour, "start", True, SMALL))
    for at, word in frame.others:
        parts.append(
            f'<line x1="{x:.0f}" x2="{x + wide:.0f}" y1="{at - 12:.0f}" '
            f'y2="{at - 12:.0f}" stroke="#b8c2d3" stroke-dasharray="4 3"/>'
        )
        short = _short(word, wide - 18, SMALL)
        parts.append(_text(x + 9, at + 3, [short], colour, "start", True, SMALL))
    return f"<g>{''.join(parts)}</g>"


# What the colours mean.


def key() -> str:
    """What each colour of a box means. The same in every document of a set."""
    wide, high = 250.0, 26.0
    parts = []
    for number, (ground, edge, words) in enumerate(KINDS.values()):
        x, y = wide * (number % 3), high * (number // 3)
        box = _Box("", 24, 15, x=x, y=y)
        parts.append(_rect(box, ground, edge, 4))
        parts.append(_text(x + 33, y + 12, [words], INK, "start", size=12))
    area = (0.0, 0.0, 3 * wide, high * ((len(KINDS) + 2) // 3) - 8)
    return _sheet(parts, area)


# Small helpers.


def _said(text: str) -> str:
    return " ".join(_pieces(text))


def _pieces(text: str) -> list[str]:
    """What somebody wrote on a box: its name, and after each `<br/>` a line below."""
    text = text.strip()
    if len(text) > 1 and text[0] == text[-1] == '"':
        text = text[1:-1]
    text = re.sub(r"#(\d+);", lambda found: chr(int(found[1])), text)
    lines = (re.sub(r"</?\w+>|\*\*|`", "", line) for line in BROKEN.split(text))
    return [" ".join(line.split()) for line in lines if line.strip()]


def _wide(text: str, size: float = SIZE, bold: bool = False) -> float:
    """About how wide these words are, in the widest font that may draw them."""
    units = 0.0
    for letter in text:
        if letter in " .,:;|!'ijl()[]":
            units += 0.34
        elif letter in 'ftrI-/"':
            units += 0.42
        elif letter in "mwMW@%":
            units += 0.95
        elif letter.isupper() or letter.isdigit():
            units += 0.7
        else:
            units += 0.61
    return units * size * (1.09 if bold else 1)


def _wrapped(
    text: str, room: float, size: float = SIZE, bold: bool = False
) -> list[str]:
    """These words in lines that are no wider than the room."""
    lines, line = [], ""
    for word in text.split():
        longer = f"{line} {word}".strip()
        if line and _wide(longer, size, bold) > room:
            lines.append(line)
            line = word
        else:
            line = longer
    return [*lines, line]


def _short(text: str, room: float, size: float) -> str:
    """As many of these words as the room holds."""
    first = _wrapped(text, room, size, bold=True)[0]
    return first if first == text else f"{first} …"


def _rect(box: _Box, fill: str, edge: str, radius: float) -> str:
    return (
        f'<rect x="{box.x:.0f}" y="{box.y:.0f}" width="{box.wide:.0f}" '
        f'height="{box.high:.0f}" rx="{radius:.0f}" fill="{fill}" stroke="{edge}" '
        f'stroke-width="1.3"/>'
    )


def _text(
    x: float,
    y: float,
    lines: Sequence[str],
    colour: str = INK,
    anchor: str = "middle",
    bold: bool = False,
    size: float = SIZE,
    down: float = LINE,
) -> str:
    spans = "".join(
        f'<tspan x="{x:.0f}" y="{y + down * n:.0f}">{escape(line)}</tspan>'
        for n, line in enumerate(lines)
    )
    weight = ' font-weight="bold"' if bold else ""
    return (
        f'<text text-anchor="{anchor}" font-size="{size:g}" fill="{colour}"{weight}>'
        f"{spans}</text>"
    )


def _sheet(parts: Iterable[str], area: Area) -> str:
    """The whole picture, on white."""
    left, top, right, low = area
    wide, high = right - left, low - top
    marks = "".join(
        f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="{turn}"><path d="{shape}" fill="{fill}" '
        f'stroke="{edge}" stroke-width="1.6"/></marker>'
        for name, turn, shape, fill, edge in (
            ("to", "auto", "M0 0 L10 5 L0 10 z", GREY, "none"),
            ("from", "auto-start-reverse", "M0 0 L10 5 L0 10 z", GREY, "none"),
            ("back", "auto", "M0 0 L10 5 L0 10 z", SOFT, "none"),
            ("lost", "auto", "M2 1 L9 9 M9 1 L2 9", "none", KINDS["bad"][1]),
        )
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide + 16:.0f}" '
        f'height="{high + 16:.0f}" viewBox="{left - 8:.0f} -8 {wide + 16:.0f} '
        f'{high + 16:.0f}" font-family="{FACE}"><defs>{marks}</defs>'
        f'<rect x="{left - 8:.0f}" y="-8" width="100%" height="100%" fill="#ffffff"/>'
        f'<g transform="translate(0 {-top:.0f})">{"".join(parts)}</g></svg>'
    )
