"""A document as a Word file: what it holds, and that the app hands it out."""

from __future__ import annotations

import io
import re
import zipfile

from defusedxml import ElementTree
from fastapi.testclient import TestClient
from test_web import SCOPE, client, remote, service

from factory.word import MIME, NAMESPACE, Cover, word_book, word_file

__all__ = ["client", "remote", "service"]
W = f"{{{NAMESPACE}}}"
TEXT = """## Rules

Only **leads** approve, in `under` *two* days. See [the policy](https://example.com/p).

- One
  - Two
1. First

| Role | May |
| --- | --- |
| Lead | Approve <all> & more |

```
x = 1
```
"""


def paragraphs(data: bytes) -> list[tuple[str, str]]:
    """Every paragraph of a Word file with its style, table cells included."""
    with zipfile.ZipFile(io.BytesIO(data)) as packed:
        for name in packed.namelist():
            if not name.endswith(".png"):
                ElementTree.fromstring(packed.read(name))
        root = ElementTree.fromstring(packed.read("word/document.xml"))
    found = []
    for one in root.iter(f"{W}p"):
        style = one.find(f"{W}pPr/{W}pStyle")
        words = "".join(t.text or "" for t in one.iter(f"{W}t"))
        named = "" if style is None else style.get(f"{W}val", "")
        if words:
            found.append((named, words))
    return found


def _body(text: str) -> str:
    """What stands in the file for this text."""
    with zipfile.ZipFile(io.BytesIO(word_file("A", [], text))) as packed:
        return packed.read("word/document.xml").decode("utf-8")


def test_markdown_becomes_headings_lists_and_tables() -> None:
    data = word_file("Requirements", [("Version", "2.0")], TEXT)
    assert paragraphs(data) == [
        ("Title", "Requirements"),
        ("Cell", "Version"),
        ("Cell", "2.0"),
        ("Heading2", "Rules"),
        (
            "Normal",
            "Only leads approve, in under two days. "
            "See the policy (https://example.com/p).",
        ),
        ("ListBullet", "One"),
        ("ListBullet", "Two"),
        ("ListNumber", "First"),
        ("Cell", "Role"),
        ("Cell", "May"),
        ("Cell", "Lead"),
        ("Cell", "Approve <all> & more"),
        ("Code", "x = 1"),
    ]


def test_signs_that_word_cannot_hold_are_left_out() -> None:
    assert paragraphs(word_file("A\x00B", [], "C\x0bD"))[0] == ("Title", "AB")


def test_the_file_keeps_to_the_order_and_parts_that_word_asks_for() -> None:
    with zipfile.ZipFile(io.BytesIO(word_file("A", [], "## B"))) as file:
        styles = file.read("word/styles.xml").decode()
        document = file.read("word/document.xml").decode()
    assert "<w:keepNext/><w:spacing" in styles
    assert not re.search(r"<w:spacing [^>]*/><w:keepNext/>", styles)
    margins = re.search(r"<w:pgMar [^>]*/>", document)
    assert margins
    for side in ("top", "right", "bottom", "left", "header", "footer", "gutter"):
        assert f"w:{side}=" in margins[0]


def test_every_numbered_list_starts_at_one() -> None:
    with zipfile.ZipFile(
        io.BytesIO(word_file("A", [], "1. a\n2. b\n\nx\n\n1. c"))
    ) as f:
        document = f.read("word/document.xml").decode()
        numbering = f.read("word/numbering.xml").decode()
    assert re.findall(r'<w:numId w:val="(\d+)"/>', document) == ["2", "2", "3"]
    assert '<w:num w:numId="3">' in numbering


def test_a_star_after_code_is_a_mark_and_not_italics() -> None:
    text = "`GET /a`*; `POST /b`* and *this*"
    assert paragraphs(word_file("A", [], text))[1][1] == "GET /a*; POST /b* and this"


def test_a_formal_document_has_a_cover_contents_and_page_numbers() -> None:
    history = [("0.1", "2026-12-01", "Architect", "Wrote it.")]
    cover = Cover("Rooms", "Architecture", "M1", [("Version", "0.1")], history, "Draft")
    data = word_book(cover, "# Parts\n\n## Server\n\n> Open.\n\n![Gone](x.png)")
    found = paragraphs(data)
    assert ("CoverTitle", "Architecture") in found
    assert ("Cell", "Wrote it.") in found
    assert ("TOC1", "1  Parts") in found
    assert ("TOC2", "1.1  Server") in found
    assert ("Heading2", "1.1  Server") in found
    assert ("Note", "Open.") in found
    # A picture that isn't there still leaves its words.
    assert ("Normal", "Gone") in found
    with zipfile.ZipFile(io.BytesIO(data)) as file:
        document = file.read("word/document.xml").decode()
        footer = file.read("word/footer1.xml").decode()
    assert "Rooms · Draft" in footer
    assert " PAGE " in footer
    # Each line of the contents leads to its chapter.
    for mark in re.findall(r'w:anchor="(\w+)"', document):
        assert f'w:name="{mark}"' in document


def test_a_picture_is_a_figure_with_a_number_and_says_above_what_it_shows() -> None:
    cover = Cover("Rooms", "Architecture", "M1", [("Version", "0.1")], [], "Draft")
    png = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + (600).to_bytes(4, "big") * 2 + b"rest"
    text = (
        "# Parts\n\n![](key)\n\n![The parts](a)\n\nText.\n\n"
        '![The steps](b "Nothing is saved before the last one.")\n'
    )
    data = word_book(cover, text, {"key": png, "a": png, "b": png})
    found = paragraphs(data)
    captions = [words for style, words in found if style == "Caption"]
    # A picture without words is none of the figures.
    assert captions == ["Figure 1 \u00b7 The parts", "Figure 2 \u00b7 The steps"]
    assert ("CaptionMore", "Nothing is saved before the last one.") in found
    with zipfile.ZipFile(io.BytesIO(data)) as file:
        document = file.read("word/document.xml").decode()
        styles = file.read("word/styles.xml").decode()
    assert document.count("<w:drawing>") == 3
    # The words come first, and they stay on the page of their picture.
    assert document.index("The steps") < document.index("Nothing is saved")
    assert document.index("Nothing is saved") < document.rindex("<w:drawing>")
    for name in ("Caption", "CaptionMore"):
        style = re.search(rf'<w:style [^>]*w:styleId="{name}">.*?</w:style>', styles)
        assert style and "<w:keepNext/>" in style[0] and "<w:i/>" not in style[0]
    # After the contents a list names the figures, and each line leads to its figure.
    at = found.index(("Front", "Figures"))
    assert found[at + 1 : at + 3] == [
        ("Figures", "1  The parts"),
        ("Figures", "2  The steps"),
    ]
    assert found.index(("Front", "Contents")) < at
    for mark in ("_figure1", "_figure2"):
        assert f'w:anchor="{mark}"' in document
        assert f'w:name="{mark}"' in document
    marks = re.findall(r'<w:bookmarkStart w:id="(\d+)"', document)
    assert len(marks) == len(set(marks)) == 3
    # The list isn't torn apart by the end of a page.
    assert document.count('<w:pStyle w:val="Figures"/><w:keepNext/>') == 1
    assert document.count('<w:pStyle w:val="Figures"/></w:pPr>') == 1
    # A document without figures has no such list.
    assert ("Front", "Figures") not in paragraphs(word_book(cover, "# Parts\n\nText."))


def test_the_app_hands_out_a_document_with_its_status(
    client: TestClient,
) -> None:
    answer = client.get(f"/api/runs/{SCOPE}/word", params={"name": "02-prd.md"})
    assert answer.status_code == 200
    assert answer.headers["content-type"] == MIME
    assert answer.headers["content-disposition"].startswith("attachment;")
    cells = [words for style, words in paragraphs(answer.content) if style == "Cell"]
    row = dict(zip(cells[::2], cells[1::2], strict=False))
    assert row["Document"] == f"{SCOPE}/02-prd.md"
    assert row["Status"] == "Draft, not approved"
    assert row["Version"] == "1.0"
    assert row["Prepared by"]
    missing = client.get(f"/api/runs/{SCOPE}/word", params={"name": "state.json"})
    assert missing.status_code == 404


def test_each_box_to_tick_has_its_own_line_in_a_table() -> None:
    text = (
        "| Step | Done when |\n| --- | --- |\n| 1 | \u2610 One \u2610 Two<br>Three |\n"
    )
    body = _body(text)
    assert body.count("<w:br/>") == 2
    assert "&lt;br" not in body


def test_text_after_code_and_after_a_list_keeps_its_distance() -> None:
    body = _body("- one\n- two\n\n```sql\nSELECT 1;\nSELECT 2;\n```\nText.")
    assert body.count('w:after="160"') == 2


def test_a_table_keeps_its_head_with_its_first_row_and_the_line_above() -> None:
    data = word_file(
        "Notes", [], "What follows.\n\n| A | B |\n| --- | --- |\n| 1 | 2 |"
    )
    with zipfile.ZipFile(io.BytesIO(data)) as packed:
        root = ElementTree.fromstring(packed.read("word/document.xml"))
    kept = {
        "".join(text.text or "" for text in one.iter(f"{W}t")): one.find(
            f"{W}pPr/{W}keepNext"
        )
        is not None
        for one in root.iter(f"{W}p")
    }
    assert {name: kept[name] for name in ("What follows.", "A", "B", "1", "2")} == {
        **dict.fromkeys(("What follows.", "A", "B"), True),
        **dict.fromkeys(("1", "2"), False),
    }


def test_the_contents_ask_word_for_the_page_of_each_chapter() -> None:
    cover = Cover("Bench", "Design")
    data = word_book(cover, "## Parts\n\nText.\n\n## End\n\nText.")
    with zipfile.ZipFile(io.BytesIO(data)) as packed:
        text = packed.read("word/document.xml").decode()
        settings = packed.read("word/settings.xml").decode()
    assert text.count("PAGEREF _part") == 2
    assert "updateFields" in settings
    with zipfile.ZipFile(io.BytesIO(word_file("Notes", [], "Text."))) as packed:
        assert "updateFields" not in packed.read("word/settings.xml").decode()
