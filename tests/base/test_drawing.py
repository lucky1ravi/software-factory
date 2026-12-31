"""Drawings from the words of an agent."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET

import pytest

from factory.drawing import draw, in_words

BOXES = """flowchart TB
  people([People at work]) -->|HTTPS| edge[CloudFront]
  subgraph aws [AWS Mumbai]
    edge --> app["App: 1 to 3 copies"]
    app -.->|logs| watch[CloudWatch]
    app --> db[(PostgreSQL 16)]
  end
"""
STEPS = """sequenceDiagram
  actor P as Person
  participant A as App
  P->>+A: Email and password
  Note over A: One transaction
  alt Correct
    A-->>-P: Home page
  else Wrong
    A-->>P: "Email or password is wrong"
  end
"""
TABLES = """erDiagram
  room ||--o{ booking : has
  room {
    bigint id PK
    text name
  }
  booking {
    bigint id PK
    bigint room_id FK
  }
"""


def _words(svg: str) -> str:
    root = ET.fromstring(svg)  # noqa: S314 - our own drawing
    return " ".join(" ".join(root.itertext()).split())


@pytest.mark.parametrize(
    ("text", "words"),
    [
        (BOXES, ["People at work", "HTTPS", "AWS Mumbai", "PostgreSQL 16", "logs"]),
        (STEPS, ["Person", "Email and password", "One transaction", "or Wrong"]),
        (TABLES, ["room", "booking", "room_id FK", "has (one to many)"]),
    ],
)
def test_every_word_of_a_drawing_is_there(text: str, words: list[str]) -> None:
    svg = draw(text)
    assert svg is not None
    said = _words(svg)
    for word in words:
        assert word in said


def test_boxes_do_not_lie_on_each_other() -> None:
    svg = draw(BOXES)
    assert svg is not None
    spot = r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"'
    found = [tuple(map(float, one)) for one in re.findall(spot, svg)]
    boxes = [one for one in found if one[3] < 80]
    assert len(boxes) >= 4
    for number, (x, y, wide, high) in enumerate(boxes):
        for x2, y2, wide2, high2 in boxes[number + 1 :]:
            inside = x2 >= x and x2 + wide2 <= x + wide
            apart = (
                x + wide <= x2 or x2 + wide2 <= x or y + high <= y2 or (y2 + high2 <= y)
            )
            assert apart or inside


def test_an_arrow_goes_around_what_is_in_its_way() -> None:
    svg = draw("""flowchart LR
      staff[Staff and admins] --> pages[Screens in the browser]
      subgraph cloud[AWS]
        front[Entrance] --> app[Application]
        app --> db[(Database)]
        app --> logs[Program log and alarms]
      end
      pages --> front
      setup[Setup, once] --> db
    """)
    assert svg is not None
    boxes = re.findall(
        r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg
    )
    solid = [one for one in (tuple(map(float, box)) for box in boxes) if one[3] < 80]
    ways = [way for way in re.findall(r'<path d="(M[^"]+)" fill="none"', svg)]
    bent = [way for way in ways if "Q" in way]
    assert bent
    for way in bent:
        points = [tuple(map(float, one)) for one in re.findall(r"(-?\d+) (-?\d+)", way)]
        for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
            middle = ((x1 + x2) / 2, (y1 + y2) / 2)
            for x, y, wide, high in solid:
                assert not (x < middle[0] < x + wide and y < middle[1] < y + high)


def test_two_lines_between_the_same_boxes_become_one_with_all_words() -> None:
    svg = draw("erDiagram\n  a ||--o{ b : who\n  a ||..o{ b : what\n")
    assert svg is not None
    assert "who (one to many); what (one to many)" in _words(svg)


def test_a_word_cannot_become_a_part_of_the_page() -> None:
    svg = draw('flowchart TB\n  a["<script>x</script> & more"] --> b[B]')
    assert svg is not None
    assert "<script" not in svg


@pytest.mark.parametrize(
    "text", ["", "stateDiagram\n  a --> b", "flowchart TB\n  a ??? b", "pie"]
)
def test_what_it_does_not_know_it_does_not_draw(text: str) -> None:
    assert draw(text) is None
    assert in_words(text) == []


def test_a_drawing_can_be_told_as_a_table() -> None:
    assert in_words(STEPS) == [
        ("Step", "From", "To", "What happens"),
        ("1", "Person", "App", "Email and password"),
        ("", "", "", "One transaction"),
        ("", "", "", "**If:** Correct"),
        ("2", "App", "Person", "Home page"),
        ("", "", "", "**Otherwise:** Wrong"),
        ("3", "App", "Person", "Email or password is wrong"),
    ]
    assert ("App: 1 to 3 copies", "CloudWatch", "logs") in in_words(BOXES)
    assert ("room", "booking", "has (one to many)") in in_words(TABLES)
