"""Drawings from the words of an agent."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET

import pytest

from factory import drawing
from factory.drawing import (
    KINDS,
    WIDEST,
    draw,
    faults,
    has_kinds,
    in_words,
    key,
    said_of,
    title_of,
)

BOXES = """flowchart TB
  accTitle: Every way to the data leads through the application
  accDescr: Nothing outside the cloud reaches the database.
  people([People at work]):::people -->|HTTPS| edge[CloudFront]:::entry
  subgraph aws [AWS Mumbai]
    edge --> app["App<br/>1 to 3 copies"]:::service
    app -.->|logs| watch[CloudWatch]:::outside
    app --> db[(PostgreSQL 16)]
  end
"""
STEPS = """sequenceDiagram
  accTitle: A wrong password tells nothing about the account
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
  accTitle: A booking belongs to one room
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
AROUND = """flowchart LR
  accTitle: The setup reaches the database without the application
  staff[Staff and admins]:::people --> pages[Screens in the browser]:::people
  subgraph cloud[AWS]
    front[Entrance]:::entry --> app[Application]:::service
    app --> db[(Database)]
    app --> logs[Log and alarms]:::service
  end
  pages --> front
  setup[Setup, once]:::service --> db
"""
SVG = "{http://www.w3.org/2000/svg}"
Area = tuple[float, float, float, float]


def _words(svg: str) -> str:
    root = ET.fromstring(svg)  # noqa: S314 - our own drawing
    return " ".join(" ".join(root.itertext()).split())


def _drawn(text: str) -> str:
    svg = draw(text)
    assert svg is not None
    return svg


def _boxes(svg: str) -> list[dict[str, str]]:
    """The boxes and tables of a drawing. Only they have an edge of this width."""
    root = ET.fromstring(svg)  # noqa: S314 - our own drawing
    found = [dict(one.attrib) for one in root.iter(f"{SVG}rect")]
    return [one for one in found if one.get("stroke-width") == "1.3"]


def _area(box: dict[str, str]) -> Area:
    x, y = float(box["x"]), float(box["y"])
    return x, y, x + float(box["width"]), y + float(box["height"])


def _ways(svg: str) -> list[list[tuple[float, float]]]:
    """Each line between two boxes, as the points that it passes.

    Such a line starts at the edge of a box and ends at one. The small marks at the
    end of a line between two tables don't.
    """
    areas = [_area(box) for box in _boxes(svg)]

    def at_an_edge(x: float, y: float) -> bool:
        return any(
            left - 1 <= x <= right + 1
            and top - 1 <= y <= low + 1
            and not (left + 1 < x < right - 1 and top + 1 < y < low - 1)
            for left, top, right, low in areas
        )

    paths = re.findall(r'<path d="(M[^"]+)" fill="none" stroke="#5b6475"', svg)
    ways = [
        [(float(x), float(y)) for x, y in re.findall(r"(-?\d+) (-?\d+)", path)]
        for path in paths
    ]
    return [way for way in ways if at_an_edge(*way[0]) and at_an_edge(*way[-1])]


@pytest.mark.parametrize(
    ("text", "words"),
    [
        (BOXES, ["People at work", "HTTPS", "AWS Mumbai", "PostgreSQL 16", "logs"]),
        (STEPS, ["Person", "Email and password", "One transaction", "or Wrong"]),
        (TABLES, ["room", "booking", "room_id FK", "has", "one row", "many rows"]),
    ],
)
def test_every_word_of_a_drawing_is_there(text: str, words: list[str]) -> None:
    said = _words(_drawn(text))
    for word in words:
        assert word in said


def test_the_title_of_a_drawing_is_for_the_text_above_its_picture() -> None:
    title = "Every way to the data leads through the application"
    assert said_of(BOXES) == (title, "Nothing outside the cloud reaches the database.")
    assert title_of(BOXES) == title
    # In the picture nobody could find it with a search.
    assert "Every way" not in _words(_drawn(BOXES))
    assert said_of("flowchart TB\n  a[A] --> b[B]") == ("", "")
    # Other tools write the title above the drawing.
    above = "---\ntitle: Who asks whom\n---\nflowchart TB\n  a[A] --> b[B]"
    assert title_of(above) == "Who asks whom"
    long = (
        "flowchart TB\n  accDescr {\n    Two lines\n    of words\n  }\n  a[A] --> b[B]"
    )
    assert said_of(long) == ("", "Two lines of words")
    assert _drawn(long)


def test_a_box_has_the_colour_of_what_it_is() -> None:
    fills = [box["fill"] for box in _boxes(_drawn(BOXES))]
    for kind in ("people", "entry", "service", "outside"):
        assert fills.count(KINDS[kind][0]) == 1
    # Where data is kept shows in the shape, so nobody has to say it again.
    assert fills.count(KINDS["data"][0]) == 1
    later = "flowchart TB\n  a[A] --> b[B]\n  class a,b message"
    assert [box["fill"] for box in _boxes(_drawn(later))] == [KINDS["message"][0]] * 2
    plain = "flowchart TB\n  a[A] --> b[B]"
    assert [box["fill"] for box in _boxes(_drawn(plain))] == ["#ffffff"] * 2
    assert has_kinds(BOXES) and has_kinds(STEPS)
    assert not has_kinds(plain) and not has_kinds(TABLES)


def test_the_key_names_every_kind_of_box() -> None:
    svg = key()
    said = _words(svg)
    for ground, _, means in KINDS.values():
        assert means in said
        assert f'fill="{ground}"' in svg


def test_below_its_name_a_box_says_what_it_does() -> None:
    svg = _drawn(BOXES)
    assert re.search(r'font-weight="bold"><tspan [^>]*>App</tspan>', svg)
    assert re.search(r'font-size="11.5" fill="#5b6475"><tspan [^>]*>1 to 3', svg)


@pytest.mark.parametrize("text", [BOXES, AROUND, TABLES])
def test_boxes_do_not_lie_on_each_other(text: str) -> None:
    areas = [_area(box) for box in _boxes(_drawn(text))]
    assert len(areas) >= 2
    for number, (left, top, right, low) in enumerate(areas):
        for left2, top2, right2, low2 in areas[number + 1 :]:
            assert right <= left2 or right2 <= left or low <= top2 or low2 <= top


@pytest.mark.parametrize("text", [BOXES, AROUND, TABLES])
def test_a_line_is_straight_and_goes_around_every_box(text: str) -> None:
    svg = _drawn(text)
    areas = [_area(box) for box in _boxes(svg)]
    ways = _ways(svg)
    assert ways
    for way in ways:
        for (x1, y1), (x2, y2) in zip(way, way[1:], strict=False):
            # A round corner is short. Everything else runs along or down.
            assert x1 == x2 or y1 == y2 or abs(x1 - x2) + abs(y1 - y2) <= 14
            x, y = (x1 + x2) / 2, (y1 + y2) / 2
            for left, top, right, low in areas:
                assert not (left < x < right and top < y < low)


def test_a_line_that_has_to_turn_has_round_corners() -> None:
    assert any(
        "Q" in path for path in re.findall(r'<path d="(M[^"]+)"', _drawn(AROUND))
    )


def test_many_steps_in_a_row_go_on_below_and_stay_readable() -> None:
    names = [f"s{n}[Step number {n}]:::good" for n in range(1, 11)]
    svg = _drawn("flowchart LR\n  accTitle: Ten steps\n  " + " --> ".join(names))
    root = ET.fromstring(svg)  # noqa: S314 - our own drawing
    assert float(root.attrib["width"]) <= WIDEST + 16
    tops = {_area(box)[1] for box in _boxes(svg)}
    assert len(_boxes(svg)) == 10 and len(tops) == 2
    assert faults("flowchart LR\n  accTitle: Ten steps\n  " + " --> ".join(names)) == []


def test_a_chain_that_is_too_high_for_half_a_page_is_laid_in_a_row() -> None:
    names = [f"s{n}[Step {n}]:::good" for n in range(1, 9)]
    svg = _drawn("flowchart TB\n  accTitle: Eight steps\n  " + " --> ".join(names))
    root = ET.fromstring(svg)  # noqa: S314 - our own drawing
    assert float(root.attrib["height"]) < 300


def test_the_steps_between_people_and_parts_are_counted() -> None:
    svg = _drawn(STEPS)
    said = _words(svg)
    for step in ("1 Email and password", "2 Home page", "3 Email or password"):
        assert step in said
    # A person has the colour of people, and a message that fails is red.
    assert KINDS["people"][0] in svg
    lost = _drawn("sequenceDiagram\n  A->>B: Ask\n  B-xA: Refused")
    assert (
        f'stroke="{KINDS["bad"][1]}" stroke-width="1.3" marker-end="url(#lost)"' in lost
    )


def test_parts_that_belong_together_get_their_kind_together() -> None:
    svg = _drawn(
        "sequenceDiagram\n  box data What we keep\n  participant D as Database\n"
        "  end\n  participant A as App\n  A->>D: Save"
    )
    assert [box["fill"] for box in _boxes(svg)] == [KINDS["data"][0], "#ffffff"]


def test_two_lines_between_the_same_boxes_become_one_with_all_words() -> None:
    svg = _drawn("erDiagram\n  a ||--o{ b : who\n  a ||..o{ b : what\n")
    assert "who; what" in _words(svg)
    assert len(_ways(svg)) == 1


def test_a_line_there_and_a_line_back_are_one_line_that_says_which_words_go_where() -> (
    None
):
    """Two lines side by side leave no room to tell whose words are whose."""
    across = _drawn(
        "flowchart LR\n  a[Shop]:::service -->|charge| b[Card provider]:::outside\n"
        "  b -->|paid or not| a\n"
    )
    assert len(_ways(across)) == 1
    assert 'marker-end="url(#to)"' in across and 'marker-start="url(#from)"' in across
    assert "\u2192 charge" in _words(across) and "\u2190 paid or not" in _words(across)
    down = _drawn(
        "flowchart TB\n  a[Shop]:::service -->|charge| b[Card provider]:::outside\n"
        "  b -->|paid or not| a\n"
    )
    assert "\u2193 charge" in _words(down) and "\u2191 paid or not" in _words(down)
    # Words for one way only are marked as well, and none at all leaves the arrows.
    one = _drawn("flowchart LR\n  a[Shop] --> b[Card provider]\n  b -->|paid| a\n")
    assert "\u2190 paid" in _words(one) and "\u2192" not in _words(one)
    none = _drawn("flowchart LR\n  a[Shop] --> b[Card provider]\n  b --> a\n")
    assert len(_ways(none)) == 1 and "\u2190" not in _words(none)
    # A dotted line back stays a line of its own, and so does a line between tables.
    dotted = _drawn("flowchart LR\n  a[Shop] -->|asks| b[Bank]\n  b -.->|says| a\n")
    assert len(_ways(dotted)) == 2
    assert in_words(
        "flowchart LR\n  a[Shop] -->|charge| b[Bank]\n  b -->|paid| a\n"
    ) == [("From", "To", "What"), ("Shop", "Bank", "charge"), ("Bank", "Shop", "paid")]


def test_a_word_cannot_become_a_part_of_the_page() -> None:
    svg = _drawn('flowchart TB\n  a["<script>x</script> & more"] --> b[B]')
    assert "<script" not in svg


def test_the_looks_of_another_tool_are_left_out() -> None:
    text = (
        "flowchart TB\n  classDef service fill:#f00\n  a[A]:::service --> b[B]\n"
        "  style b fill:#0f0\n  linkStyle 0 stroke:#00f"
    )
    svg = _drawn(text)
    assert "#f00" not in svg and "#0f0" not in svg and "#00f" not in svg
    assert [box["fill"] for box in _boxes(svg)] == [KINDS["service"][0], "#ffffff"]


@pytest.mark.parametrize(
    "text", ["", "stateDiagram\n  a --> b", "flowchart TB\n  a ??? b", "pie"]
)
def test_what_it_does_not_know_it_does_not_draw(text: str) -> None:
    assert draw(text) is None
    assert in_words(text) == []
    assert faults(text)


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
    assert ("App", "CloudWatch", "logs") in in_words(BOXES)
    assert ("room", "booking", "has (one to many)") in in_words(TABLES)


@pytest.mark.parametrize("text", [BOXES, STEPS, TABLES, AROUND])
def test_a_drawing_that_is_clear_has_no_faults(text: str) -> None:
    assert faults(text) == []


TITLED = "flowchart TB\n  accTitle: What it shows\n"
MANY = " --> ".join(f"b{n}[Box {n}]:::service" for n in range(13))
WIDE = "\n".join(
    f"  subgraph g{n} [Group {n}]\n    direction LR\n    "
    + " --> ".join(f"b{n}{m}[A box with a long name {n}{m}]:::data" for m in range(4))
    + "\n  end"
    for n in range(3)
)


@pytest.mark.parametrize(
    ("text", "says"),
    [
        ("", "it is empty"),
        ("stateDiagram\n  a --> b", "only a `flowchart`, a `sequenceDiagram` or an"),
        ("flowchart TB\n  a ??? b", "this line of it can't be read: `a ??? b`"),
        ("flowchart TB\n  accTitle: Nothing", "nothing is in it"),
        ("flowchart TB\n  a[A]:::service --> b[B]:::data", "it needs a title"),
        (f"{TITLED}  a[A]:::thing --> b[B]:::data", "`thing` is no kind of box"),
        (f"{TITLED}  a[Alpha] --> b[B]:::data", "need to say what they are"),
        (
            f"{TITLED}  a[A name that is far too long to stand in a box]:::data",
            "these boxes say too much",
        ),
        (
            f"{TITLED}  a[A<br/>one<br/>two<br/>three]:::data --> b[B]:::data",
            "these boxes say too much",
        ),
        (f"{TITLED}  {MANY}", "it has 13 boxes"),
        (
            "sequenceDiagram\n  accTitle: Many\n"
            + "\n".join(f"  P{n}->>P{n + 1}: Go on" for n in range(8)),
            "it has 9 people and parts",
        ),
    ],
)
def test_what_makes_a_drawing_hard_to_read_is_said(text: str, says: str) -> None:
    assert any(says in fault for fault in faults(text)), faults(text)


CLOSE = (
    f"{TITLED}"
    "  staff([Company staff<br/>buy and follow boosts]):::people -->|HTTPS| app\n"
    "  admin([Platform administrator<br/>prices and share]):::people -->|HTTPS| app\n"
    "  app[Our product<br/>gateway and 7 services]:::service\n"
    "  app -->|charge, ask result| card[Card provider<br/>as today]:::outside\n"
    "  card -->|payment message| app\n"
    "  tool[Delivery tool<br/>delivers each change]:::outside -->|new version| app\n"
)


def _plates(svg: str) -> list[tuple[float, float, float, float]]:
    """Where the words of the lines stand: each has a white plate below it."""
    found = re.findall(
        r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)" '
        r'rx="3" fill="#ffffff" opacity="0.94"/>',
        svg,
    )
    sizes = [tuple(float(number) for number in one) for one in found]
    return [(x, y, x + wide, y + high) for x, y, wide, high in sizes]


def _on_each_other(
    one: tuple[float, float, float, float], other: tuple[float, float, float, float]
) -> bool:
    wide = min(one[2], other[2]) - max(one[0], other[0])
    high = min(one[3], other[3]) - max(one[1], other[1])
    return wide > 1 and high > 1


def test_the_words_of_lines_that_run_close_together_dont_lie_on_each_other() -> None:
    """The rows move apart until each line has room for what it says."""
    svg = _drawn(CLOSE)
    plates = _plates(svg)
    # The line to the card provider and the one back share a line and a plate.
    assert len(plates) == 4
    assert re.search("[\u2190-\u2193] charge, ask result", _words(svg))
    assert re.search("[\u2190-\u2193] payment message", _words(svg))
    for number, one in enumerate(plates):
        assert not any(_on_each_other(one, other) for other in plates[number + 1 :])
        assert not any(_on_each_other(one, _area(box)) for box in _boxes(svg))
    assert faults(CLOSE) == []


def test_words_that_find_no_room_go_back_to_the_writer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three lines side by side: the one in the middle has no room for its words."""
    lines = [
        drawing._Line("a", "b", "the first words"),
        drawing._Line("c", "d", "the middle words"),
        drawing._Line("e", "f", "the last words"),
    ]
    ways = [[(at, 0.0), (at, 240.0)] for at in (100.0, 112.0, 124.0)]
    _, places, lost = drawing._words_on(lines, ways, [], [])
    assert len(places) == 3
    # Wherever the middle ones stand, they stand on a line that isn't theirs.
    assert lost == ["the middle words"]
    apart = [[(at, 0.0), (at, 240.0)] for at in (100.0, 400.0, 700.0)]
    assert drawing._words_on(lines, apart, [], [])[2] == []

    placed = drawing._placed
    monkeypatch.setattr(
        drawing, "_placed", lambda *given: (*placed(*given)[:2], ["new version"])
    )
    found = faults(f"{TITLED}  a[One]:::service -->|new version| b[Two]:::service")
    assert len(found) == 1
    assert "find no room of their own" in found[0] and '"new version"' in found[0]


def test_a_group_that_was_left_empty_is_left_out() -> None:
    text = (
        f"{TITLED}  subgraph zone [Nothing yet]\n  end\n"
        "  a[A]:::service --> b[(B)]\n  a --> zone"
    )
    svg = _drawn(text)
    assert "Nothing yet" not in _words(svg)
    assert len(_boxes(svg)) == 2
    assert in_words(text) == [("From", "To", "What"), ("A", "B", "")]
    assert faults(text) == []
    assert draw(f"{TITLED}  subgraph zone [Nothing yet]\n  end") is None


def test_a_drawing_with_far_too_much_in_it_is_not_laid_out() -> None:
    """Placing a hundred boxes would take minutes, and nobody could read them."""
    boxes = "\n".join(f"  b{n}[Box {n}]:::service" for n in range(40))
    lines = "\n".join(f"  b{n} --> b{(n * 7 + 3) % 40}" for n in range(40))
    text = f"{TITLED}{boxes}\n{lines}"
    assert draw(text) is None
    assert any("it has 40 boxes" in fault for fault in faults(text))
    tangled = TITLED + "\n".join(
        f"  b{n % 9}[Box {n % 9}]:::service -->|{n}| b{(n + 1 + n // 9) % 9}"
        for n in range(80)
    )
    assert draw(tangled) is None
    assert any(
        "it has 80 lines between its boxes" in fault for fault in faults(tangled)
    )
    tables = "erDiagram\n  accTitle: Many\n" + "\n".join(
        f"  t{n} ||--o{{ t{n + 1} : has" for n in range(40)
    )
    assert draw(tables) is None
    assert any("it has 41 tables" in fault for fault in faults(tables))


def test_a_fault_names_the_boxes_that_it_means() -> None:
    text = f"{TITLED}  first[Alpha] --> second[Beta]:::data --> third[Gamma]"
    (fault,) = faults(text)
    assert '"Alpha", "Gamma"' in fault
    assert "Beta" not in fault
    assert "`people`" in fault and "`bad`" in fault
