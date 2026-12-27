"""A document as a Word file, with who prepared and approved it.

The agents write Markdown. This reads the parts of it that they use: headings, text,
lists, tables and code, and writes them in Word's own form. No library is needed.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Iterator, Sequence
from html import escape

MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
NAMESPACE = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
# Signs that Word's files can't hold at all.
UNSAFE = re.compile("[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")
INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\n]+?\*(?![\w*]))")
LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
BULLET = re.compile(r"^(\s*)[-*] (.*)$")
NUMBER = re.compile(r"^(\s*)\d+[.)] (.*)$")
ROW = re.compile(r"^\s*\|.*\|\s*$")
RULE = re.compile(r"^[\s|:-]+$")
DEEPEST = 2


def word_file(title: str, control: Sequence[tuple[str, str]], markdown: str) -> bytes:
    """The document with its title, its control table and its text."""
    body = [_paragraph(title, "Title"), _table([list(row) for row in control], False)]
    body.extend(_blocks(markdown))
    document = (
        f'<w:document xmlns:w="{NAMESPACE}"><w:body>{"".join(body)}'
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" '
        'w:right="1134" w:bottom="1134" w:left="1134" w:header="567" '
        'w:footer="567" w:gutter="0"/></w:sectPr>'
        "</w:body></w:document>"
    )
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as file:
        file.writestr("[Content_Types].xml", _TYPES)
        file.writestr("_rels/.rels", _ROOT_LINKS)
        file.writestr("word/_rels/document.xml.rels", _DOCUMENT_LINKS)
        file.writestr("word/styles.xml", _styles())
        file.writestr("word/numbering.xml", _numbering())
        file.writestr("word/document.xml", document)
    return packed.getvalue()


def _blocks(markdown: str) -> Iterator[str]:
    lines = markdown.replace("\r\n", "\n").split("\n")
    at = 0
    while at < len(lines):
        line = lines[at]
        heading = re.match(r"^(#{1,6}) (.*)$", line)
        if line.startswith("```"):
            end = next(
                (i for i in range(at + 1, len(lines)) if lines[i].startswith("```")),
                len(lines),
            )
            yield from (
                _paragraph(code, "Code", plain=True) for code in lines[at + 1 : end]
            )
            at = end + 1
            continue
        if ROW.match(line):
            rows = []
            while at < len(lines) and ROW.match(lines[at]):
                if not RULE.match(lines[at]):
                    cells = lines[at].strip()[1:-1].split("|")
                    rows.append([cell.strip() for cell in cells])
                at += 1
            yield _table(rows, True)
            continue
        item = BULLET.match(line) or NUMBER.match(line)
        if heading:
            yield _paragraph(heading[2], f"Heading{min(len(heading[1]), 4)}")
        elif item:
            style = "ListBullet" if BULLET.match(line) else "ListNumber"
            yield _paragraph(item[2], style, level=min(len(item[1]) // 2, DEEPEST))
        elif line.strip() and not re.match(r"^\s*(?:---+|\*\*\*+)\s*$", line):
            yield _paragraph(line.lstrip("> ").strip(), "Normal")
        at += 1


def _paragraph(text: str, style: str, level: int = 0, plain: bool = False) -> str:
    numbered = ""
    if style.startswith("List"):
        kind = 1 if style == "ListBullet" else 2
        numbered = (
            f'<w:numPr><w:ilvl w:val="{level}"/><w:numId w:val="{kind}"/></w:numPr>'
        )
    runs = _run(text) if plain else "".join(_runs(text))
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{numbered}</w:pPr>{runs}</w:p>'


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
    edges = "".join(
        f'<w:{side} w:val="single" w:sz="4" w:color="A0A7B4"/>'
        for side in ("top", "left", "bottom", "right", "insideH", "insideV")
    )
    written = []
    for number, row in enumerate(rows):
        head = heading and number == 0
        cells = []
        for cell in row + [""] * (columns - len(row)):
            shade = '<w:shd w:val="clear" w:fill="E8EBF1"/>' if head else ""
            text = "".join(_runs(f"**{cell}**" if head and cell else cell))
            cells.append(
                f"<w:tc><w:tcPr>{shade}</w:tcPr>"
                f'<w:p><w:pPr><w:pStyle w:val="Cell"/></w:pPr>{text}</w:p></w:tc>'
            )
        repeat = "<w:trPr><w:tblHeader/></w:trPr>" if head else ""
        written.append(f"<w:tr>{repeat}{''.join(cells)}</w:tr>")
    grid = "<w:gridCol/>" * columns
    return (
        f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>{edges}'
        f"</w:tblBorders></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(written)}"
        # Two tables with nothing between them would become one.
        "</w:tbl><w:p/>"
    )


def _styles() -> str:
    def style(name: str, size: int, extra: str = "", space: int = 120) -> str:
        return (
            f'<w:style w:type="paragraph" w:styleId="{name}"><w:name w:val="{name}"/>'
            # Word wants the parts in this order.
            f'<w:pPr>{"<w:keepNext/>" if size > 22 else ""}'
            f'<w:spacing w:after="{space}"/>'
            f'</w:pPr><w:rPr>{extra}<w:sz w:val="{size}"/></w:rPr></w:style>'
        )

    blue = '<w:b/><w:color w:val="1D4F91"/>'
    mono = '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>'
    styles = [
        style("Normal", 22),
        style("Title", 40, blue, 240),
        style("Heading1", 32, blue),
        style("Heading2", 28, blue),
        style("Heading3", 24, blue),
        style("Heading4", 23, "<w:b/>"),
        style("ListBullet", 22, space=40),
        style("ListNumber", 22, space=40),
        style("Code", 18, mono, 0),
        style("Cell", 19, space=0),
    ]
    return (
        f'<w:styles xmlns:w="{NAMESPACE}"><w:docDefaults><w:rPrDefault><w:rPr>'
        '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr></w:rPrDefault>'
        f"</w:docDefaults>{''.join(styles)}</w:styles>"
    )


def _numbering() -> str:
    def levels(shape: str, mark: str) -> str:
        return "".join(
            f'<w:lvl w:ilvl="{n}"><w:start w:val="1"/><w:numFmt w:val="{shape}"/>'
            f'<w:lvlText w:val="{mark.format(n + 1)}"/><w:pPr>'
            f'<w:ind w:left="{(n + 1) * 567}" w:hanging="360"/></w:pPr></w:lvl>'
            for n in range(DEEPEST + 1)
        )

    return (
        f'<w:numbering xmlns:w="{NAMESPACE}">'
        f'<w:abstractNum w:abstractNumId="1">{levels("bullet", "•")}</w:abstractNum>'
        '<w:abstractNum w:abstractNumId="2">'
        f'{levels("decimal", "%{0}.")}</w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num>'
        '<w:num w:numId="2"><w:abstractNumId w:val="2"/></w:num></w:numbering>'
    )


_PACKAGE = "http://schemas.openxmlformats.org/package/2006"
_OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_WORD = "application/vnd.openxmlformats-officedocument.wordprocessingml"
_TYPES = (
    f'<Types xmlns="{_PACKAGE}/content-types">'
    '<Default Extension="rels" '
    'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    f'<Override PartName="/word/document.xml" ContentType="{_WORD}.document.main+xml"/>'
    f'<Override PartName="/word/styles.xml" ContentType="{_WORD}.styles+xml"/>'
    f'<Override PartName="/word/numbering.xml" ContentType="{_WORD}.numbering+xml"/>'
    "</Types>"
)
_ROOT_LINKS = (
    f'<Relationships xmlns="{_PACKAGE}/relationships"><Relationship Id="r1" '
    f'Type="{_OFFICE}/officeDocument" Target="word/document.xml"/></Relationships>'
)
_DOCUMENT_LINKS = (
    f'<Relationships xmlns="{_PACKAGE}/relationships">'
    f'<Relationship Id="r1" Type="{_OFFICE}/styles" Target="styles.xml"/>'
    f'<Relationship Id="r2" Type="{_OFFICE}/numbering" Target="numbering.xml"/>'
    "</Relationships>"
)
