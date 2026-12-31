"""Draws the pictures of a design from the text that an agent wrote.

Agents write a drawing as text, in the language of Mermaid. This reads the three kinds
that the design documents use: boxes with arrows, the steps between people and parts,
and tables with the lines between them. It makes an SVG of each. No library is needed,
and nothing is sent anywhere.
"""

from __future__ import annotations

import re
import textwrap
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from html import escape

SIZE, LINE = 14, 19
# About how wide one letter is, and the widest line of text in a box.
LETTER, IN_BOX, ON_ARROW = 7.6, 24, 26
GAP, DOWN, EDGE = 44, 62, 26
# A row of boxes that is wider than this goes on in the next row.
WIDEST = 980
INK, BLUE, GREY, SOFT = "#1f2a3c", "#1d4f91", "#5b6475", "#f4f6fa"
FACE = "Arial, Helvetica, 'DejaVu Sans', sans-serif"

NODE = re.compile(
    r"([A-Za-z_]\w*(?:-\w+)*)\s*"
    r"(\[\(.*?\)\]|\(\[.*?\]\)|\[\[.*?\]\]|\(\(.*?\)\)|\{\{.*?\}\}"
    r"|\[.*?\]|\(.*?\)|\{.*?\})?(?::::\w+)?\s*"
)
ARROW = re.compile(
    r"\s*(<)?(--|==|-\.)(?:\s*\"?([^->|=.\"][^|]*?)\"?\s*(?:--|==|\.-))?"
    r"[-=.]*([>ox])?\s*(?:\|\s*\"?(.*?)\"?\s*\|)?\s*"
)
SUBGRAPH = re.compile(
    r"^subgraph\s+([\w-]+)?\s*(?:\[\s*\"?(.*?)\"?\s*\]|\"(.*?)\")?\s*$"
)
MESSAGE = re.compile(r"^(.+?)\s*(<?<?--?>?>|--?[x)])\s*[+-]?(.+?)\s*:\s*(.*)$")
WHO = re.compile(r"^(?:create\s+)?(participant|actor)\s+(\S+)(?:\s+as\s+(.+))?$")
NOTE = re.compile(r"^note\s+(over|left of|right of)\s+(.+?)\s*:\s*(.+)$", re.IGNORECASE)
FRAME = re.compile(r"^(alt|opt|loop|par|critical|break|rect)\b\s*(.*)$")
OTHERWISE = re.compile(r"^(else|and|option)\b\s*(.*)$")
ENTITY = re.compile(r"^\"?([\w.-]+)\"?\s*(?:\[\s*\"?.*?\"?\s*\])?\s*\{$")
RELATION = re.compile(
    r"^\"?([\w.-]+)\"?\s+([|}o]{1,2}(?:--|\.\.)[|{o]{1,2})\s+\"?([\w.-]+)\"?"
    r"(?:\s*:\s*\"?(.*?)\"?)?$"
)
FRAMES = {"alt": "if", "opt": "only if", "loop": "again", "par": "together"}
ENDS = {"|": "1", "o": "0", "{": "many", "}": "many"}


@dataclass
class _Box:
    """Something that has a place: a box, a table, or a group of boxes."""

    name: str
    wide: float = 0
    high: float = 0
    lines: list[str] = field(default_factory=list)
    shape: str = "box"
    x: float = 0
    y: float = 0
    # For a group, what is in it. For a table, its columns.
    inside: list[_Box] = field(default_factory=list)
    columns: list[tuple[str, str]] = field(default_factory=list)

    @property
    def middle(self) -> tuple[float, float]:
        return self.x + self.wide / 2, self.y + self.high / 2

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


def draw(text: str) -> str | None:
    """The drawing as an SVG, or None for a kind that this can't read."""
    lines = [
        line.strip()
        for line in text.strip().splitlines()
        if line.strip() and not line.strip().startswith("%%")
    ]
    if not lines:
        return None
    try:
        if re.match(r"(?:flowchart|graph)\b", lines[0]):
            return _boxes(*_read_boxes(lines[1:]))
        if lines[0] == "sequenceDiagram":
            return _steps(lines[1:])
        if lines[0] == "erDiagram":
            return _boxes(*_read_tables(lines[1:]))
    except _UnreadableError:
        return None
    return None


def in_words(text: str) -> list[tuple[str, ...]]:
    """The same drawing as rows of a table, for a place that can't show pictures."""
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    try:
        if lines and lines[0] == "sequenceDiagram":
            return [("Step", "From", "To", "What happens"), *_told(lines[1:])]
        if lines and re.match(r"(?:flowchart|graph)\b", lines[0]):
            page, arrows = _read_boxes(lines[1:])
        elif lines and lines[0] == "erDiagram":
            page, arrows = _read_tables(lines[1:])
        else:
            return []
    except _UnreadableError:
        return []
    names = {box.name: " ".join(box.lines) for box in page.everything()}
    rows = [(names[one.start], names[one.end], one.label or "") for one in arrows]
    return [("From", "To", "What"), *rows]


def _told(lines: Sequence[str]) -> Iterator[tuple[str, ...]]:
    names, count = _everybody(lines), 0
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


# Boxes with arrows.


def _read_boxes(lines: Sequence[str]) -> tuple[_Box, list[_Line]]:
    page = _Box("", shape="page")
    groups = [page]
    known: dict[str, _Box] = {}
    arrows: list[_Line] = []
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
            elif not re.match(r"(?:direction|classDef|class|style|linkStyle)\b", line):
                arrows += _read_line(line, groups[-1], page, known)
    return page, arrows


def _read_line(
    line: str, group: _Box, page: _Box, known: dict[str, _Box]
) -> Iterator[_Line]:
    """`A[One] --> B & C -->|words| D`: the boxes, and the arrows between them."""
    before, arrow, at = [], None, 0
    while at < len(line):
        here = []
        while found := NODE.match(line, at):
            here.append(_node(found[1], found[2] or "", group, page, known))
            at = found.end()
            if line[at : at + 1] != "&":
                break
            at = re.compile(r"&\s*").match(line, at).end()  # type: ignore[union-attr]
        if not here:
            raise _UnreadableError(line)
        if arrow:
            label = _said(arrow[3] or arrow[5] or "")
            for start in before:
                for end in here:
                    dashed, tail = arrow[2] == "-.", bool(arrow[1])
                    yield _Line(start, end, label, dashed, arrow[4] == ">", tail)
        before, arrow = here, ARROW.match(line, at)
        if at < len(line) and not arrow:
            raise _UnreadableError(line)
        at = arrow.end() if arrow else at


def _node(
    name: str, words: str, group: _Box, page: _Box, known: dict[str, _Box]
) -> str:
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
    if words:
        box = known[name]
        box.lines = _wrapped(_said(words.strip("[](){}")), IN_BOX)
        box.shape = "store" if words.startswith("[(") else "box"
        if words.startswith(("(", "{")):
            box.shape = "round"
    return name


def _read_tables(lines: Sequence[str]) -> tuple[_Box, list[_Line]]:
    page, now = _Box("", shape="page"), None
    known: dict[str, _Box] = {}
    arrows: list[_Line] = []

    def table(name: str) -> _Box:
        if name not in known:
            known[name] = _Box(name, lines=[name], shape="table")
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
            left, right = ENDS[found[2][0]], ENDS[found[2][-1]]
            many = {"many": "many", "1": "one", "0": "one"}
            label = f"{many[left]} to {many[right]}"
            words = f"{found[4]} ({label})" if found[4] else label
            arrows.append(_Line(found[1], found[3], words, head=False))
        elif re.fullmatch(r"[\w.-]+", line):
            table(line)
        else:
            raise _UnreadableError(line)
    return page, arrows


def _boxes(page: _Box, arrows: Sequence[_Line]) -> str:
    if not page.inside:
        raise _UnreadableError("empty")
    arrows = _joined(arrows)
    _lay_out(page, arrows)
    every = {box.name: box for box in page.everything() if box is not page}
    under: list[str] = []
    over: list[str] = []
    for box in every.values():
        (under if box.shape == "group" else over).append(_drawn(box))
        if box.shape == "group":
            title = _text(box.x + 14, box.y + 24, box.lines, GREY, "start", bold=True)
            over.append(_back(title))
    solid = [box for box in every.values() if box.shape != "group"]
    taken: list[tuple[float, float, float, float]] = []
    for arrow in arrows:
        start, end = every.get(arrow.start), every.get(arrow.end)
        if start and end and start is not end:
            line, label = _arrow(arrow, start, end, solid, taken)
            under.append(line)
            over.append(label)
    left = min([0.0, *(area[0] - 12 for area in taken)])
    right = max([page.wide, *(area[2] + 12 for area in taken)])
    return _svg(right - left, page.high, [*under, *over], left)


def _joined(arrows: Sequence[_Line]) -> list[_Line]:
    """One line for several between the same two boxes, with all their words."""
    found: dict[tuple[str, str, bool, bool], _Line] = {}
    for one in arrows:
        key = one.start, one.end, one.head, one.tail
        if key in found:
            first = found[key]
            words = "; ".join(filter(None, (first.label, one.label)))
            one = replace(one, label=words, dashed=first.dashed and one.dashed)
        found[key] = one
    return list(found.values())


def _lay_out(group: _Box, arrows: Sequence[_Line]) -> None:
    """Give everything in a group its size and place, from the inside out."""
    for one in group.inside:
        if one.shape == "group" and one.inside:
            _lay_out(one, arrows)
        elif one.shape == "table":
            letters = [
                len(one.name) + 2,
                *(len(a) + len(b) + 3 for a, b in one.columns),
            ]
            one.wide = max(letters) * LETTER + 20
            one.high = LINE * (len(one.columns) + 1) + 18
        else:
            one.wide = max(map(len, one.lines)) * LETTER + 30
            one.high = LINE * len(one.lines) + 24
    top = EDGE + 20 if group.shape == "group" else 12
    side = EDGE if group.shape == "group" else 12
    rows = _rows(group.inside, arrows)
    widths = [sum(b.wide for b in row) + GAP * (len(row) - 1) for row in rows]
    title = len(group.lines[0]) * LETTER + 24 if group.lines else 0
    group.wide = max(*widths, title, 1) + 2 * side
    # Long words on an arrow need more space between the rows.
    inside = {box.name for box in group.everything()}
    most = max(
        (
            len(_wrapped(one.label, ON_ARROW))
            for one in arrows
            if one.label and {one.start, one.end} <= inside
        ),
        default=1,
    )
    down = max(DOWN, 30 + most * LINE * 0.86)
    y: float = top
    for row, wide in zip(rows, widths, strict=True):
        x = (group.wide - wide) / 2
        tallest = max(box.high for box in row)
        for box in row:
            box.move(x - box.x, y + (tallest - box.high) / 2 - box.y)
            x += box.wide + GAP
        y += tallest + down
    group.high = y - down + side


def _rows(boxes: Sequence[_Box], arrows: Sequence[_Line]) -> list[list[_Box]]:
    """The boxes in rows, so that most arrows point down."""
    home = {b.name: i for i, box in enumerate(boxes) for b in box.everything()}
    after: dict[int, set[int]] = {i: set() for i in range(len(boxes))}
    for arrow in arrows:
        start, end = home.get(arrow.start), home.get(arrow.end)
        if start is not None and end is not None and start != end:
            after[start].add(end)
    row = dict.fromkeys(after, 0)
    seen: set[int] = set()

    def place(at: int, above: tuple[int, ...]) -> None:
        seen.add(at)
        for end in after[at]:
            # An arrow back to something above would never end.
            if end not in above and row[end] < row[at] + 1:
                row[end] = row[at] + 1
                place(end, (*above, end))

    starts = [i for i in after if not any(i in ends for ends in after.values())]
    for at in [*starts, *after]:
        if at not in seen:
            place(at, (at,))
    found: list[list[_Box]] = []
    order: dict[int, float] = {}
    for number in sorted(set(row.values())):
        here = [i for i in after if row[i] == number]

        pull = {at: _pulled(at, after, order) for at in here}
        here.sort(key=pull.__getitem__)
        order |= {at: (n + 1) / (len(here) + 1) for n, at in enumerate(here)}
        line: list[_Box] = []
        for box in (boxes[i] for i in here):
            if line and sum(b.wide + GAP for b in line) + box.wide > WIDEST:
                found.append(line)
                line = []
            line.append(box)
        found.append(line)
    return found


def _pulled(
    at: int, after: Mapping[int, set[int]], order: Mapping[int, float]
) -> float:
    """How far to the right a box belongs, so that few arrows cross."""
    above = [order[i] for i, ends in after.items() if at in ends and i in order]
    return sum(above) / len(above) if above else 0.5


def _drawn(box: _Box) -> str:
    if box.shape == "group":
        return _rect(box, "#fafbfd", "#c3cad6", 10, "5 4")
    if box.shape == "table":
        head = _Box("", box.wide, LINE + 9, x=box.x, y=box.y)
        parts = [_rect(box, "#ffffff", BLUE, 4), _rect(head, BLUE, BLUE, 4)]
        parts.append(
            _text(box.x + 10, box.y + 19, [box.name], "#ffffff", "start", True)
        )
        for number, (name, kind) in enumerate(box.columns, 1):
            y = box.y + 20 + LINE * number + 4
            key = "PK" in name or "FK" in name
            parts.append(_text(box.x + 10, y, [name], INK, "start", key))
            parts.append(_text(box.x + box.wide - 10, y, [kind], GREY, "end"))
        return "".join(parts)
    radius = {"round": box.high / 2, "store": 4}.get(box.shape, 6)
    fill = "#e6eefa" if box.shape == "store" else "#ffffff"
    x, y = box.middle
    start = y - LINE * (len(box.lines) - 1) / 2 + 5
    lid = ""
    if box.shape == "store":
        lid = (
            f'<line x1="{box.x:.0f}" x2="{box.x + box.wide:.0f}" y1="{box.y + 6:.0f}" '
            f'y2="{box.y + 6:.0f}" stroke="{BLUE}"/>'
        )
    return _rect(box, fill, BLUE, radius) + lid + _text(x, start, box.lines)


def _arrow(
    arrow: _Line,
    start: _Box,
    end: _Box,
    solid: Sequence[_Box],
    taken: list[tuple[float, float, float, float]],
) -> tuple[str, str]:
    """The line from border to border, and its words where nothing else stands."""
    marks = ' marker-end="url(#to)"' if arrow.head else ""
    marks += ' marker-start="url(#from)"' if arrow.tail else ""
    dash = ' stroke-dasharray="5 4"' if arrow.dashed else ""
    path, points = _way(start, end, solid, taken)
    line = (
        f'<path d="{path}" fill="none" stroke="{GREY}" '
        f'stroke-width="1.4"{marks}{dash}/>'
    )
    if not arrow.label:
        return line, ""
    words = _wrapped(arrow.label, ON_ARROW)
    wide = max(map(len, words)) * LETTER * 0.86 + 8
    high = LINE * 0.86 * len(words) + 4
    blocked = [(b.x, b.y, b.x + b.wide, b.y + b.high) for b in solid]
    best, least = points[0], float("inf")
    for x, y in points:
        area = (x - wide / 2, y - high / 2, x + wide / 2, y + high / 2)
        covers = sum(_shared(area, other) for other in [*blocked, *taken])
        if covers < least:
            best, least = (x, y), covers
        if not covers:
            break
    x, y = best
    taken.append((x - wide / 2, y - high / 2, x + wide / 2, y + high / 2))
    back = (
        f'<rect x="{x - wide / 2:.0f}" y="{y - high / 2:.0f}" width="{wide:.0f}" '
        f'height="{high:.0f}" fill="#ffffff" opacity="0.93"/>'
    )
    first = y - LINE * 0.86 * (len(words) - 1) / 2 + 4
    return line, back + _text(x, first, words, GREY, size=12)


def _way(
    start: _Box,
    end: _Box,
    solid: Sequence[_Box],
    taken: list[tuple[float, float, float, float]],
) -> tuple[str, list[tuple[float, float]]]:
    """The way of an arrow, and the places on it where its words could stand.

    It goes straight if nothing is between the two boxes, and otherwise around.
    """
    (x1, y1), (x2, y2) = _border(start, end.middle), _border(end, start.middle)
    between = [
        box for box in solid if box not in (start, end) and _hits(box, x1, y1, x2, y2)
    ]
    if not between:
        bend = (y2 - y1) * 0.35 if abs(y2 - y1) > 30 else 0
        path = (
            f"M{x1:.0f} {y1:.0f} C{x1:.0f} {y1 + bend:.0f} {x2:.0f} "
            f"{y2 - bend:.0f} {x2:.0f} {y2:.0f}"
        )
        shares = (0.5, 0.4, 0.6, 0.3, 0.7, 0.22, 0.78)
        return path, [(x1 + (x2 - x1) * s, y1 + (y2 - y1) * s) for s in shares]
    if _level(start, end, end) or _level(end, start, start):
        # Side by side, with something between them: below it.
        low = max(b.y + b.high for b in solid if _level(b, start, end)) + 20
        below = [(b.middle[0], b.y + b.high) for b in (start, end)]
        (x1, y1), (x2, y2) = below
        return _bent([(x1, y1), (x1, low), (x2, low), (x2, y2)]), [
            (x1 + (x2 - x1) * share, low) for share in (0.5, 0.35, 0.65)
        ]
    row = [box for box in solid if _level(box, start, end)]
    others = [box for box in solid if box not in (start, end)]
    sides = []
    for turn, edge in (
        (1, max(b.x + b.wide for b in row)),
        (-1, min(b.x for b in row)),
    ):
        x = edge + turn * 22
        while any(
            area[0] - 6 < x < area[2] + 6 and area[0] == area[2] for area in taken
        ):
            x += turn * 12
        far = abs(x - start.middle[0]) + abs(x - end.middle[0])
        # A side with a neighbour can't be used. Then the way starts above or below.
        shut = [
            any(
                _hits(other, box.middle[0], box.middle[1], x, box.middle[1])
                for other in others
            )
            for box in (start, end)
        ]
        sides.append((far + 100 * sum(shut), turn, x, shut))
    _, turn, x, shut = min(sides)
    down = 1 if end.y > start.y else -1
    points = [
        *_leaving(start, turn, x, down if shut[0] else 0, 14),
        *reversed(_leaving(end, turn, x, -down if shut[1] else 0, 24)),
    ]
    y1, y2 = points[0][1], points[-1][1]
    # The next arrow on this side keeps its distance.
    taken.append((x, min(y1, y2), x, max(y1, y2)))
    return _bent(points), [(x, y1 + (y2 - y1) * s) for s in (0.5, 0.35, 0.65, 0.2, 0.8)]


def _leaving(
    box: _Box, turn: int, x: float, down: int, step: float
) -> list[tuple[float, float]]:
    """From a box to the way at x: from its side, or from above or below."""
    if not down:
        return [
            (box.x + box.wide if turn > 0 else box.x, box.middle[1]),
            (x, box.middle[1]),
        ]
    out = box.middle[0] + turn * box.wide / 4
    edge = box.y + box.high if down > 0 else box.y
    return [(out, edge), (out, edge + down * step), (x, edge + down * step)]


def _bent(points: Sequence[tuple[float, float]], radius: float = 10) -> str:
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


def _level(box: _Box, start: _Box, end: _Box) -> bool:
    """Whether a box stands at a height that an arrow between these two passes."""
    top = min(start.y, end.y)
    low = max(start.y + start.high, end.y + end.high)
    return box.y < low and box.y + box.high > top


def _hits(box: _Box, x1: float, y1: float, x2: float, y2: float) -> bool:
    """Whether a straight line runs through a box."""
    points = ((x1 + (x2 - x1) * n / 40, y1 + (y2 - y1) * n / 40) for n in range(1, 40))
    return any(
        box.x - 4 < x < box.x + box.wide + 4 and box.y - 4 < y < box.y + box.high + 4
        for x, y in points
    )


def _border(box: _Box, to: tuple[float, float]) -> tuple[float, float]:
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


def _shared(
    one: tuple[float, float, float, float], other: tuple[float, float, float, float]
) -> float:
    wide = min(one[2], other[2]) - max(one[0], other[0])
    high = min(one[3], other[3]) - max(one[1], other[1])
    return wide * high if wide > 0 and high > 0 else 0


# Steps between people and parts.


@dataclass
class _Frame:
    top: float
    left: int
    right: int
    word: str
    others: list[tuple[float, str]] = field(default_factory=list)


def _steps(lines: Sequence[str]) -> str:
    names = _everybody(lines)
    if not names:
        raise _UnreadableError("nobody")
    keys = list(names)
    step = max(150.0, min(230.0, WIDEST / len(keys)))
    middle = {key: step / 2 + 20 + step * i for i, key in enumerate(keys)}
    wrapped = {
        key: _wrapped(name, int(step / LETTER) - 4) for key, name in names.items()
    }
    head = LINE * max(map(len, wrapped.values())) + 18
    y: float = head + 34
    parts: list[str] = []
    frames: list[_Frame] = []
    count = 0
    for line in lines:
        if WHO.match(line) or re.match(
            r"(?:autonumber|activate|deactivate|box)\b", line
        ):
            continue
        if found := FRAME.match(line):
            y += 6
            word = f"{FRAMES.get(found[1], found[1])} {_said(found[2])}".strip()
            frames.append(_Frame(y, len(keys), -1, word))
            y += 34
        elif found := OTHERWISE.match(line):
            if frames:
                word = "or" if found[1] != "and" else "and"
                frames[-1].others.append((y, f"{word} {_said(found[2])}".strip()))
                y += 34
        elif line == "end":
            if frames:
                parts.insert(0, _framed(frames, y, step))
                y += 16
        elif found := NOTE.match(line):
            who = [keys.index(k) for k in re.split(r"\s*,\s*", found[2]) if k in names]
            if not who:
                raise _UnreadableError(line)
            _widen(frames, who)
            wide = max(step * (max(who) - min(who) + 1) - 24, 120)
            text = _wrapped(_said(found[3]), int(wide / LETTER) - 2)
            x = (middle[keys[min(who)]] + middle[keys[max(who)]]) / 2
            box = _Box("", wide, LINE * len(text) + 12, x=x - wide / 2, y=y - 12)
            parts.append(_rect(box, "#fdf6e7", "#d9a441", 3))
            parts.append(_text(x, y + 7, text))
            y += box.high + 14
        elif found := MESSAGE.match(line):
            count += 1
            start, end = (_known(names, found[n].strip()) for n in (1, 3))
            _widen(frames, [keys.index(start), keys.index(end)])
            words = _said(f"{count}. {found[4]}")
            drawn, y = _message(middle, start, end, words, found[2], y, step)
            parts.append(drawn)
        else:
            raise _UnreadableError(line)
    bottom = y + 6
    lives = [
        f'<line x1="{x:.0f}" x2="{x:.0f}" y1="{head + 8:.0f}" y2="{bottom:.0f}" '
        f'stroke="#c3cad6" stroke-dasharray="4 4"/>'
        for x in middle.values()
    ]
    heads = []
    for key, text in wrapped.items():
        box = _Box("", step - 24, head, x=middle[key] - step / 2 + 12, y=8)
        heads.append(_rect(box, "#e6eefa", BLUE, 6))
        first = 8 + head / 2 - LINE * (len(text) - 1) / 2 + 5
        heads.append(_text(middle[key], first, text, bold=True))
    frame_first = [part for part in parts if part.startswith("<g")]
    rest = [part for part in parts if not part.startswith("<g")]
    wide = step * len(keys) + 40
    return _svg(wide, bottom + 10, [*frame_first, *lives, *heads, *rest])


def _everybody(lines: Sequence[str]) -> dict[str, str]:
    """Everybody who takes part, in the order in which they are named."""
    names: dict[str, str] = {}
    for line in lines:
        if found := WHO.match(line):
            names[found[2]] = _said(found[3] or found[2])
        elif found := MESSAGE.match(line):
            for who in (found[1].strip(), found[3].strip()):
                names.setdefault(who, who)
    return names


def _known(names: Mapping[str, str], who: str) -> str:
    """The one who sends or gets a message."""
    if who not in names:
        raise _UnreadableError(who)
    return who


def _message(
    middle: Mapping[str, float],
    start: str,
    end: str,
    words: str,
    kind: str,
    y: float,
    step: float,
) -> tuple[str, float]:
    dash = ' stroke-dasharray="5 4"' if kind.startswith("--") else ""
    x1, x2 = middle[start], middle[end]
    look = f'stroke="{INK}" stroke-width="1.3" fill="none" marker-end="url(#to)"{dash}'
    if start == end:
        text = _wrapped(words, int(step / LETTER * 1.1))
        drawn = _text(x1 + 34, y, text, INK, "start", size=13)
        height = max(LINE * len(text) - 4, 18)
        path = f"M{x1:.0f} {y - 8:.0f} h24 v{height:.0f} h-22"
        return f'<path d="{path}" {look}/>{_back(drawn)}', y + height + 24
    room = abs(x2 - x1)
    text = _wrapped(words, max(int(room / LETTER) - 1, 16))
    last = y + LINE * (len(text) - 1)
    line = last + 9
    drawn = _text((x1 + x2) / 2, y, text, size=13)
    path = f"M{x1:.0f} {line:.0f} L{x2:.0f} {line:.0f}"
    return f'<path d="{path}" {look}/>{_back(drawn)}', line + 28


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
    x = 20 + step * left + inset
    wide = step * (right - left + 1) - 2 * inset
    box = _Box("", wide, y - frame.top + 4, x=x, y=frame.top - 12)
    parts = [_rect(box, "none", "#9fb3d1", 4)]
    room = int(wide / LETTER / 0.9) - 2
    first = textwrap.shorten(frame.word, max(room, 20), placeholder=" …")
    parts.append(_text(x + 8, frame.top + 4, [first], BLUE, "start", True, 12))
    for at, word in frame.others:
        parts.append(
            f'<line x1="{x:.0f}" x2="{x + wide:.0f}" y1="{at - 12:.0f}" '
            f'y2="{at - 12:.0f}" stroke="#9fb3d1" stroke-dasharray="4 3"/>'
        )
        short = textwrap.shorten(word, max(room, 20), placeholder=" …")
        parts.append(_text(x + 8, at + 4, [short], BLUE, "start", True, 12))
    return f"<g>{''.join(parts)}</g>"


# Small helpers.


def _said(text: str) -> str:
    text = re.sub(r"<br\s*/?>", " ", text.strip())
    if len(text) > 1 and text[0] == text[-1] == '"':
        text = text[1:-1]
    text = re.sub(r"#(\d+);", lambda found: chr(int(found[1])), text)
    return " ".join(re.sub(r"</?\w+>|\*\*|`", "", text).split())


def _wrapped(text: str, letters: int) -> list[str]:
    return textwrap.wrap(text, max(letters, 8)) or [""]


def _rect(box: _Box, fill: str, edge: str, radius: float, dash: str = "") -> str:
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{box.x:.0f}" y="{box.y:.0f}" width="{box.wide:.0f}" '
        f'height="{box.high:.0f}" rx="{radius:.0f}" fill="{fill}" stroke="{edge}" '
        f'stroke-width="1.3"{dashed}/>'
    )


def _text(
    x: float,
    y: float,
    lines: Sequence[str],
    colour: str = INK,
    anchor: str = "middle",
    bold: bool = False,
    size: int = SIZE,
) -> str:
    down = LINE * size / SIZE
    spans = "".join(
        f'<tspan x="{x:.0f}" y="{y + down * n:.0f}">{escape(line)}</tspan>'
        for n, line in enumerate(lines)
    )
    weight = ' font-weight="bold"' if bold else ""
    return (
        f'<text text-anchor="{anchor}" font-size="{size}" fill="{colour}"{weight}>'
        f"{spans}</text>"
    )


def _svg(wide: float, high: float, parts: Iterable[str], left: float = 0) -> str:
    marks = "".join(
        f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" '
        f'markerHeight="8" orient="{turn}"><path d="M0 0 L10 5 L0 10 z" fill="{GREY}"/>'
        "</marker>"
        for name, turn in (("to", "auto"), ("from", "auto-start-reverse"))
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide:.0f}" '
        f'height="{high:.0f}" viewBox="{left:.0f} 0 {wide:.0f} {high:.0f}" '
        f'font-family="{FACE}"><defs>{marks}</defs>'
        f'<rect x="{left:.0f}" width="100%" height="100%" fill="#ffffff"/>'
        f"{''.join(parts)}</svg>"
    )
