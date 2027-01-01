"""A document as a Word file, with who prepared and approved it.

The agents write Markdown. This reads the parts of it that they use: headings, text,
lists, tables, pictures and code, and writes them in Word's own form. No library is
needed. `word_file` makes a plain copy of one document. `word_book` makes a formal one,
with a cover, a history, contents and page numbers.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from html import escape

MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
NAMESPACE = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
# Signs that Word's files can't hold at all.
UNSAFE = re.compile("[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")
# A star right after code or a word is a mark for a note, not the start of italics.
INLINE = re.compile(
    r"(\*\*.+?\*\*|`[^`]+`|(?<![\w*`)])\*(?=\S)[^*\n]+?(?<=\S)\*(?![\w*]))"
)
LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
BULLET = re.compile(r"^(\s*)[-*] (.*)$")
NUMBER = re.compile(r"^(\s*)\d+[.)] (.*)$")
# A picture, with what it shows and, in quotes, a sentence that says more about it.
PICTURE = re.compile(r'^!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)\s*$')
ROW = re.compile(r"^\s*\|.*\|\s*$")
# A line inside a cell is written as \\| in Markdown.
CELL_EDGE = re.compile(r"(?<!\\)\|")
RULE = re.compile(r"^[\s|:-]+$")
DEEPEST = 2
# The room for text on a page of A4, in twentieths of a point: 17 cm.
TEXT_WIDTH = 9638
# About how wide one letter is in a table, in the same unit.
LETTER = 105
# Longer words, such as web addresses, may break in a narrow column.
LONGEST_WORD, LONGEST_CELL = 24, 70
# Word measures pictures in 360,000 parts of a centimetre.
CENTIMETRE = 360_000
WIDEST, HIGHEST = 17.0, 11.5
# A drawing keeps its own size, so that its words are as large as those around it. Its
# picture has two points for each one of the drawing. It may fill a page.
DRAWING = "drawing-"
# Between the number of a figure and what it shows. Then where their marks start.
DOT, FIRST_FIGURE = "\u00b7", 10_000
DRAWN, HIGHEST_DRAWN = 0.0106, 21.0
# In a table, each box to tick starts a line, and so does what follows a <br>.
NEW_LINE = re.compile(r"\s*<br\s*/?>\s*|(?<=\S)\s+(?=\u2610)")
# A light ground sets code apart from the text.
CODE_GROUND = '<w:shd w:val="clear" w:color="auto" w:fill="F4F6FA"/>'
# This paragraph stays on the same page as the next one.
KEEP = "<w:keepNext/>"
# A table with more columns than this gets smaller letters.
MANY_COLUMNS = 5
PNG = b"\x89PNG\r\n\x1a\n"


@dataclass(frozen=True)
class Cover:
    """What stands before the text of a formal document.

    `control` has its version, status and people. `history` has a row for each version:
    the version, the date, who made it and what changed.
    """

    product: str
    title: str
    subtitle: str = ""
    control: Sequence[tuple[str, str]] = ()
    history: Sequence[tuple[str, str, str, str]] = ()
    status: str = ""


@dataclass
class _Pages:
    """What the parts of one file share: its pictures and its numbered headings."""

    pictures: Mapping[str, bytes] = field(default_factory=dict)
    numbered: bool = False
    used: list[str] = field(default_factory=list)
    # What each picture shows that says so. Each of those is a figure with a number.
    figures: list[str] = field(default_factory=list)
    headings: list[tuple[int, str]] = field(default_factory=list)
    # How many numbered lists there are. Each starts at 1 again.
    lists: int = 1
    _at: list[int] = field(default_factory=lambda: [0, 0])

    def heading(self, depth: int, text: str) -> str:
        """A heading, with its number and a mark that the contents point to."""
        if not self.numbered or depth > 2:
            return _paragraph(text, f"Heading{min(depth, 4)}")
        self._at = (
            [self._at[0] + 1, 0] if depth == 1 else [self._at[0], self._at[1] + 1]
        )
        number = ".".join(str(one) for one in self._at[:depth])
        self.headings.append((depth, f"{number}  {_plain(text)}"))
        mark = len(self.headings)
        inside = f"{_run(f'{number}  ')}{''.join(_runs(text))}"
        return (
            f'<w:p><w:pPr><w:pStyle w:val="Heading{depth}"/></w:pPr>'
            f'<w:bookmarkStart w:id="{mark}" w:name="_part{mark}"/>{inside}'
            f'<w:bookmarkEnd w:id="{mark}"/></w:p>'
        )

    def picture(self, name: str, caption: str, more: str = "") -> str:
        """A picture, as large as the page allows.

        What it shows stands above it with the number of the figure, so that a reader
        knows what to look for, and can find it with a search.
        """
        if name not in self.used:
            self.used.append(name)
        number = self.used.index(name) + 1
        wide, high = _size(self.pictures[name])
        scale = min(WIDEST / wide, HIGHEST / high)
        edge = _PICTURE_EDGE
        if name.startswith(DRAWING):
            scale, edge = min(DRAWN, WIDEST / wide, HIGHEST_DRAWN / high), ""
        size = (
            f'cx="{int(wide * scale * CENTIMETRE)}" '
            f'cy="{int(high * scale * CENTIMETRE)}"'
        )
        said = escape(UNSAFE.sub("", caption))
        about = f'id="{number}" name="Picture {number}" descr="{said}"'
        drawing = (
            f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f"<wp:extent {size}/><wp:docPr {about}/>"
            f'<a:graphic><a:graphicData uri="{_DRAWING}/picture"><pic:pic>'
            f"<pic:nvPicPr><pic:cNvPr {about}/><pic:cNvPicPr/></pic:nvPicPr>"
            f'<pic:blipFill><a:blip r:embed="p{number}"/>'
            "<a:stretch><a:fillRect/></a:stretch></pic:blipFill>"
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext {size}/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            f"{edge}</pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>"
        )
        shown = (
            f'<w:p><w:pPr><w:pStyle w:val="Picture"/></w:pPr><w:r>{drawing}</w:r></w:p>'
        )
        if not caption.strip():
            return shown
        self.figures.append(_plain(caption))
        count = len(self.figures)
        # The marks of the headings count from 1, so these can't meet them.
        mark = f'w:id="{FIRST_FIGURE + count}"'
        above = (
            '<w:p><w:pPr><w:pStyle w:val="Caption"/></w:pPr>'
            f'<w:bookmarkStart {mark} w:name="_figure{count}"/>'
            f"{_run(f'Figure {count} ', _GREY)}{_run(DOT, _GREY)}"
            f"{_run(f' {_plain(caption)}', '<w:b/>')}<w:bookmarkEnd {mark}/></w:p>"
        )
        if more.strip():
            above += _paragraph(more, "CaptionMore", plain=True)
        return f"{above}{shown}"


def word_book(
    cover: Cover, markdown: str, pictures: Mapping[str, bytes] | None = None
) -> bytes:
    """A formal document. `#` starts a chapter, `##` a part of it.

    A line `![words](name)` shows the picture of that name. A line that starts with `>`
    stands out as a note.
    """
    known = {n: data for n, data in (pictures or {}).items() if data.startswith(PNG)}
    pages = _Pages(known, numbered=True)
    text = list(_blocks(markdown, pages))
    front = [
        _paragraph(cover.product, "CoverProduct"),
        _paragraph(cover.title, "CoverTitle"),
        _paragraph(cover.subtitle, "CoverText") if cover.subtitle else "",
        _paragraph(cover.status, "CoverStatus") if cover.status else "",
        _paragraph("Document control", "Front"),
        _table([list(row) for row in cover.control], False),
    ]
    if cover.history:
        head = ["Version", "Date", "By", "What changed"]
        rows = [head, *(list(row) for row in cover.history)]
        front += [_paragraph("History", "Front"), _table(rows, True)]
    front += [_NEW_PAGE, _paragraph("Contents", "Front"), *_contents(pages.headings)]
    if pages.figures:
        front += [_paragraph("Figures", "Front"), *_figures(pages.figures)]
    body = [*front, _NEW_PAGE, *text]
    foot = " · ".join(one for one in (cover.product, cover.status) if one)
    return _packed(body, pages, cover, (cover.title, foot))


def word_file(title: str, control: Sequence[tuple[str, str]], markdown: str) -> bytes:
    """The document with its title, its control table and its text."""
    pages = _Pages()
    body = [_paragraph(title, "Title"), _table([list(row) for row in control], False)]
    return _packed([*body, *_blocks(markdown, pages)], pages)


def _packed(
    body: Sequence[str],
    pages: _Pages,
    cover: Cover | None = None,
    around: tuple[str, str] | None = None,
) -> bytes:
    """All parts of the file in one package. `around` is for the top and the bottom."""
    edges = ""
    if around:
        edges = (
            '<w:headerReference w:type="default" r:id="r3"/>'
            '<w:footerReference w:type="default" r:id="r4"/>'
        )
    document = (
        f'<w:document {_NAMES}><w:body>{"".join(body)}'
        f'<w:sectPr>{edges}<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" '
        'w:right="1134" w:bottom="1134" w:left="1134" w:header="567" '
        f'w:footer="567" w:gutter="0"/>{"<w:titlePg/>" if around else ""}</w:sectPr>'
        "</w:body></w:document>"
    )
    links = _DOCUMENT_LINKS + "".join(
        f'<Relationship Id="p{number}" Type="{_OFFICE}/image" '
        f'Target="media/{number}.png"/>'
        for number, _ in enumerate(pages.used, 1)
    )
    types = _TYPES
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as file:
        if around and cover:
            links += _EDGE_LINKS
            types += _EDGE_TYPES
            file.writestr("word/header1.xml", _header(around[0]))
            file.writestr("word/footer1.xml", _footer(around[1]))
            file.writestr("docProps/core.xml", _about(cover))
        file.writestr("[Content_Types].xml", types + "</Types>")
        file.writestr("_rels/.rels", _root_links(with_about=around is not None))
        file.writestr("word/_rels/document.xml.rels", links + "</Relationships>")
        file.writestr("word/styles.xml", _styles())
        file.writestr("word/numbering.xml", _numbering(pages.lists))
        file.writestr("word/settings.xml", _settings(with_contents=around is not None))
        file.writestr("word/document.xml", document)
        for number, name in enumerate(pages.used, 1):
            file.writestr(f"word/media/{number}.png", pages.pictures[name])
    return packed.getvalue()


def _size(png: bytes) -> tuple[int, int]:
    """How wide and high a picture is. A PNG says it right after its first signs."""
    wide, high = (int.from_bytes(png[at : at + 4], "big") for at in (16, 20))
    return max(wide, 1), max(high, 1)


def _contents(headings: Sequence[tuple[int, str]]) -> Iterator[str]:
    """The list of chapters. A click goes there. The reader's Word fills in the pages.

    Only the program that lays out the pages knows their numbers, so each is a field.
    """
    last = len(headings)
    for mark, (depth, text) in enumerate(headings, 1):
        start = end = ""
        if mark == 1:
            start = (
                f"{_FIELD.format('begin')}<w:r><w:instrText "
                'xml:space="preserve"> TOC \\o "1-2" \\h </w:instrText></w:r>'
                f"{_FIELD.format('separate')}"
            )
        if mark == last:
            end = _FIELD.format("end")
        page = _field(rf"PAGEREF _part{mark} \h", "")
        yield (
            f'<w:p><w:pPr><w:pStyle w:val="TOC{depth}"/></w:pPr>{start}'
            f'<w:hyperlink w:anchor="_part{mark}" w:history="1">{_run(text)}'
            f"<w:r><w:tab/></w:r>{page}"
            f"</w:hyperlink>{end}</w:p>"
        )


def _figures(shown: Sequence[str]) -> Iterator[str]:
    """The list of pictures. Read in a row, they say what the document found.

    The list stays on one page, under its heading.
    """
    for number, text in enumerate(shown, 1):
        page = _field(rf"PAGEREF _figure{number} \h", "")
        keep = KEEP if number < len(shown) else ""
        yield (
            f'<w:p><w:pPr><w:pStyle w:val="Figures"/>{keep}</w:pPr>'
            f'<w:hyperlink w:anchor="_figure{number}" w:history="1">'
            f'{_run(f"{number}  {text}")}<w:r><w:tab/></w:r>{page}</w:hyperlink></w:p>'
        )


def _field(name: str, shown: str) -> str:
    """Something that Word works out itself, and what stands there until then."""
    return (
        f"{_FIELD.format('begin')}<w:r><w:instrText "
        f'xml:space="preserve"> {name} </w:instrText></w:r>'
        f"{_FIELD.format('separate')}{_run(shown)}{_FIELD.format('end')}"
    )


def _header(title: str) -> str:
    return f"<w:hdr {_NAMES}>{_paragraph(title, 'Edge', plain=True)}</w:hdr>"


def _footer(text: str) -> str:
    return (
        f'<w:ftr {_NAMES}><w:p><w:pPr><w:pStyle w:val="Edge"/></w:pPr>{_run(text)}'
        f"<w:r><w:tab/></w:r>{_run('Page ')}{_field('PAGE', '1')}{_run(' of ')}"
        f"{_field('NUMPAGES', '1')}</w:p></w:ftr>"
    )


def _about(cover: Cover) -> str:
    """What Word shows as the properties of the file."""
    title = escape(UNSAFE.sub("", f"{cover.product}: {cover.title}"), quote=False)
    return (
        f'<cp:coreProperties xmlns:cp="{_PACKAGE}/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f"<dc:title>{title}</dc:title></cp:coreProperties>"
    )


def _plain(text: str) -> str:
    """The words of a line without its marks for bold, code and links."""
    return re.sub(r"\*\*|`", "", LINK.sub(r"\1", text))


def _blocks(markdown: str, pages: _Pages) -> Iterator[str]:
    lines = markdown.replace("\r\n", "\n").split("\n")
    at, in_list = 0, False
    while at < len(lines):
        line = lines[at]
        heading = re.match(r"^(#{1,6}) (.*)$", line)
        if line.startswith("```"):
            end = next(
                (i for i in range(at + 1, len(lines)) if lines[i].startswith("```")),
                len(lines),
            )
            yield from (
                _paragraph(lines[i], "Code", plain=True, last=i == end - 1)
                for i in range(at + 1, end)
            )
            at = end + 1
            continue
        if ROW.match(line):
            rows = []
            while at < len(lines) and ROW.match(lines[at]):
                if not RULE.match(lines[at]):
                    cells = CELL_EDGE.split(lines[at].strip()[1:-1])
                    rows.append([cell.strip().replace(r"\|", "|") for cell in cells])
                at += 1
            yield _table(rows, True)
            continue
        item = BULLET.match(line) or NUMBER.match(line)
        shown = PICTURE.match(line)
        if heading:
            yield pages.heading(len(heading[1]), heading[2])
        elif shown:
            # A picture that isn't there still leaves its words.
            if shown[2] in pages.pictures:
                yield pages.picture(shown[2], shown[1], shown[3] or "")
            else:
                yield _paragraph(shown[1], "Normal")
        elif item:
            level = min(len(item[1]) // 2, DEEPEST)
            below = lines[at + 1] if at + 1 < len(lines) else ""
            last = not (BULLET.match(below) or NUMBER.match(below))
            if BULLET.match(line):
                yield _paragraph(item[2], "ListBullet", level, last=last)
            else:
                if in_list and level == 0 and re.match(r"1\D", line):
                    pages.lists += 1
                in_list = True
                yield _paragraph(
                    item[2], "ListNumber", level, kind=pages.lists + 1, last=last
                )
        elif line.strip() and not re.match(r"^\s*(?:---+|\*\*\*+)\s*$", line):
            style = "Note" if line.startswith(">") else "Normal"
            following = next((one for one in lines[at + 1 :] if one.strip()), "")
            leads = bool(ROW.match(following) or PICTURE.match(following))
            yield _paragraph(line.lstrip("> ").strip(), style, leads=leads)
        at += 1


def _paragraph(
    text: str,
    style: str,
    level: int = 0,
    plain: bool = False,
    kind: int = 1,
    last: bool = False,
    leads: bool = False,
) -> str:
    """One paragraph. The last one of a list or of code keeps the next text away.

    One that leads to a table or a picture stays on the same page with it.
    """
    numbered = ""
    if style.startswith("List"):
        numbered = (
            f'<w:numPr><w:ilvl w:val="{level}"/><w:numId w:val="{kind}"/></w:numPr>'
        )
    below = '<w:spacing w:after="160"/>' if last else ""
    runs = _run(text) if plain else "".join(_runs(text))
    looks = f'<w:pStyle w:val="{style}"/>{KEEP if leads else ""}{numbered}{below}'
    return f"<w:p><w:pPr>{looks}</w:pPr>{runs}</w:p>"


def _runs(text: str) -> Iterator[str]:
    """A line, with its bold, italic and code parts."""
    for piece in INLINE.split(LINK.sub(r"\1 (\2)", text)):
        if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
            yield _run(piece[2:-2], "<w:b/>")
        elif piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
            yield _run(piece[1:-1], '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>')
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2:
            yield _run(piece[1:-1], "<w:i/>")
        elif piece:
            yield _run(piece)


def _run(text: str, look: str = "") -> str:
    safe = escape(UNSAFE.sub("", text), quote=False)
    return f'<w:r><w:rPr>{look}</w:rPr><w:t xml:space="preserve">{safe}</w:t></w:r>'


def _table(rows: list[list[str]], heading: bool) -> str:
    if not rows:
        return ""
    columns = max(len(row) for row in rows)
    widths = _widths(rows, columns)
    edges = "".join(
        f'<w:{side} w:val="single" w:sz="4" w:color="A0A7B4"/>'
        for side in ("top", "left", "bottom", "right", "insideH", "insideV")
    )
    written = []
    style = "Cell" if columns <= MANY_COLUMNS else "CellSmall"
    for number, row in enumerate(rows):
        head = heading and number == 0
        cells = []
        for width, cell in zip(widths, row + [""] * (columns - len(row)), strict=True):
            shade = '<w:shd w:val="clear" w:fill="E8EBF1"/>' if head else ""
            lines = NEW_LINE.split(f"**{cell}**" if head and cell else cell)
            text = "<w:r><w:br/></w:r>".join("".join(_runs(one)) for one in lines)
            # The head never stands alone at the foot of a page.
            keep = KEEP if head else ""
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{shade}</w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{keep}</w:pPr>{text}</w:p>'
                "</w:tc>"
            )
        # A row stays on one page, and the first one comes back on each.
        repeat = "<w:cantSplit/><w:tblHeader/>" if head else "<w:cantSplit/>"
        written.append(f"<w:tr><w:trPr>{repeat}</w:trPr>{''.join(cells)}</w:tr>")
    grid = "".join(f'<w:gridCol w:w="{width}"/>' for width in widths)
    return (
        f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/>'
        f'<w:tblBorders>{edges}</w:tblBorders><w:tblLayout w:type="fixed"/>'
        '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="85" w:type="dxa"/>'
        '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
        f"</w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(written)}"
        # Two tables with nothing between them would become one.
        "</w:tbl><w:p/>"
    )


def _widths(rows: Sequence[Sequence[str]], columns: int) -> list[int]:
    """How wide each column is: enough for its longest word, the rest by its text."""
    least, wanted = [], []
    for at in range(columns):
        cells = [_plain(row[at]) for row in rows if at < len(row)]
        words = [len(word) for cell in cells for word in cell.split()]
        longest = min(max(words, default=1), LONGEST_WORD)
        average = sum(min(len(cell), LONGEST_CELL) for cell in cells) / len(cells)
        least.append(longest * LETTER + 200)
        wanted.append(max(average, longest))
    room = TEXT_WIDTH - sum(least)
    if room < 0:
        return [TEXT_WIDTH * one // sum(least) for one in least]
    return [
        small + int(room * share / sum(wanted))
        for small, share in zip(least, wanted, strict=True)
    ]


def _styles() -> str:
    def style(
        name: str,
        size: int,
        extra: str = "",
        space: int = 120,
        *,
        before: int = 0,
        look: str = "",
        place: str = "",
    ) -> str:
        # Word knows its own headings by these names, for its list of chapters.
        known = re.sub(r"^Heading(\d)$", r"heading \1", name)
        known = re.sub(r"^TOC(\d)$", r"toc \1", known)
        above = f' w:before="{before}"' if before else ""
        # A heading stays with its text, and the words of a figure with its picture.
        keep = KEEP if size > 22 or name.startswith("Caption") else ""
        depth = re.fullmatch(r"Heading(\d)", name)
        level = f'<w:outlineLvl w:val="{int(depth[1]) - 1}"/>' if depth else ""
        return (
            f'<w:style w:type="paragraph" w:styleId="{name}"><w:name w:val="{known}"/>'
            # Word wants the parts in this order.
            f"<w:pPr>{keep}{look}"
            f'<w:spacing{above} w:after="{space}"/>{place}{level}'
            f'</w:pPr><w:rPr>{extra}<w:sz w:val="{size}"/></w:rPr></w:style>'
        )

    blue = '<w:b/><w:color w:val="1D4F91"/>'
    grey = _GREY
    mono = '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
    styles = [
        style("Normal", 22),
        style("Title", 40, blue, 240),
        style("Heading1", 32, blue, before=360),
        style("Heading2", 26, blue, before=240),
        style("Heading3", 24, blue, before=160),
        style("Heading4", 23, "<w:b/>"),
        style("ListBullet", 22, space=40),
        style("ListNumber", 22, space=40),
        style("Code", 18, mono, 0, look=CODE_GROUND),
        style("Cell", 19, space=0),
        style("CellSmall", 17, space=0),
        style("Note", 21, look=_NOTE, before=60, place='<w:ind w:left="140"/>'),
        style("Caption", 20, "", 40, before=160),
        style("CaptionMore", 18, grey, 40),
        style("Picture", 22, space=200, before=40),
        style("Edge", 17, grey, 0, look=_TAB_RIGHT),
        style("Front", 28, blue, before=360),
        style("CoverProduct", 30, grey, 80, before=2400),
        style("CoverTitle", 60, blue, 120),
        style("CoverText", 26, "", 120),
        style("CoverStatus", 24, "<w:b/>", 600),
        style("TOC1", 21, "<w:b/>", 20, before=60, look=_DOTS_RIGHT),
        style("TOC2", 20, "", 0, look=_DOTS_RIGHT, place='<w:ind w:left="400"/>'),
        style("Figures", 20, "", 20, look=_DOTS_RIGHT),
    ]
    return (
        f'<w:styles xmlns:w="{NAMESPACE}"><w:docDefaults><w:rPrDefault><w:rPr>'
        '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr></w:rPrDefault>'
        f"</w:docDefaults>{''.join(styles)}</w:styles>"
    )


def _settings(*, with_contents: bool) -> str:
    """Word works like today's version, and fills in the page numbers when it opens."""
    update = '<w:updateFields w:val="true"/>' if with_contents else ""
    return (
        f'<w:settings xmlns:w="{NAMESPACE}">{update}<w:compat>'
        '<w:compatSetting w:name="compatibilityMode" '
        'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/>'
        "</w:compat></w:settings>"
    )


def _numbering(lists: int) -> str:
    def levels(shape: str, mark: str) -> str:
        return "".join(
            f'<w:lvl w:ilvl="{n}"><w:start w:val="1"/><w:numFmt w:val="{shape}"/>'
            f'<w:lvlText w:val="{mark.format(n + 1)}"/><w:pPr>'
            f'<w:tabs><w:tab w:val="left" w:pos="{(n + 1) * 567}"/></w:tabs>'
            f'<w:ind w:left="{(n + 1) * 567}" w:hanging="360"/></w:pPr></w:lvl>'
            for n in range(DEEPEST + 1)
        )

    # Without this, the second list would go on where the first one ended.
    more = "".join(
        f'<w:num w:numId="{number + 1}"><w:abstractNumId w:val="2"/>'
        '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
        for number in range(1, lists + 1)
    )
    return (
        f'<w:numbering xmlns:w="{NAMESPACE}">'
        f'<w:abstractNum w:abstractNumId="1">{levels("bullet", "•")}</w:abstractNum>'
        '<w:abstractNum w:abstractNumId="2">'
        f'{levels("decimal", "%{0}.")}</w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num>'
        f"{more}</w:numbering>"
    )


_PACKAGE = "http://schemas.openxmlformats.org/package/2006"
_OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_WORD = "application/vnd.openxmlformats-officedocument.wordprocessingml"
_DRAWING = "http://schemas.openxmlformats.org/drawingml/2006"
_NAMES = (
    f'xmlns:w="{NAMESPACE}" xmlns:r="{_OFFICE}" xmlns:a="{_DRAWING}/main" '
    f'xmlns:pic="{_DRAWING}/picture" xmlns:wp="{_DRAWING}/wordprocessingDrawing"'
)
_FIELD = '<w:r><w:fldChar w:fldCharType="{}"/></w:r>'
_NEW_PAGE = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
_GREY = '<w:color w:val="5B6475"/>'
_PICTURE_EDGE = (
    '<a:ln w="6350"><a:solidFill><a:srgbClr val="C9CED8"/></a:solidFill></a:ln>'
)
_NOTE = (
    '<w:pBdr><w:left w:val="single" w:sz="24" w:space="6" w:color="D9A441"/></w:pBdr>'
    '<w:shd w:val="clear" w:fill="FDF6E7"/>'
)
_DOTS_RIGHT = (
    f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_WIDTH}"/></w:tabs>'
)
_TAB_RIGHT = f'<w:tabs><w:tab w:val="right" w:pos="{TEXT_WIDTH}"/></w:tabs>'
_TYPES = (
    f'<Types xmlns="{_PACKAGE}/content-types">'
    '<Default Extension="rels" '
    'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Default Extension="png" ContentType="image/png"/>'
    f'<Override PartName="/word/document.xml" ContentType="{_WORD}.document.main+xml"/>'
    f'<Override PartName="/word/styles.xml" ContentType="{_WORD}.styles+xml"/>'
    f'<Override PartName="/word/numbering.xml" ContentType="{_WORD}.numbering+xml"/>'
    f'<Override PartName="/word/settings.xml" ContentType="{_WORD}.settings+xml"/>'
)
_EDGE_TYPES = (
    f'<Override PartName="/word/header1.xml" ContentType="{_WORD}.header+xml"/>'
    f'<Override PartName="/word/footer1.xml" ContentType="{_WORD}.footer+xml"/>'
    '<Override PartName="/docProps/core.xml" '
    'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
)
_DOCUMENT_LINKS = (
    f'<Relationships xmlns="{_PACKAGE}/relationships">'
    f'<Relationship Id="r1" Type="{_OFFICE}/styles" Target="styles.xml"/>'
    f'<Relationship Id="r2" Type="{_OFFICE}/numbering" Target="numbering.xml"/>'
    f'<Relationship Id="r5" Type="{_OFFICE}/settings" Target="settings.xml"/>'
)
_EDGE_LINKS = (
    f'<Relationship Id="r3" Type="{_OFFICE}/header" Target="header1.xml"/>'
    f'<Relationship Id="r4" Type="{_OFFICE}/footer" Target="footer1.xml"/>'
)


def _root_links(*, with_about: bool) -> str:
    about = (
        f'<Relationship Id="r2" Type="{_PACKAGE}/relationships/metadata/'
        'core-properties" Target="docProps/core.xml"/>'
    )
    return (
        f'<Relationships xmlns="{_PACKAGE}/relationships"><Relationship Id="r1" '
        f'Type="{_OFFICE}/officeDocument" Target="word/document.xml"/>'
        f"{about if with_about else ''}</Relationships>"
    )
