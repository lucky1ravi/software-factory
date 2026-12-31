"""The list of what every product has is read, and says for which products it counts."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from conftest import REPO

from factory.checks import load_checks
from factory.config import load_factory
from factory.errors import ConfigError
from factory.standard import EVERY, KINDS, STANDARD_FILE, read_standard

WORDS = """| Word | The product | Always with |
| --- | --- | --- |
| every | whatever it is | |
| accounts | people sign in | |
| customers | serves several customer companies | accounts |
| sells | takes money | |
"""
HEAD = "| No. | Kind | Counts for | What is expected | How it is proved |\n| --- |\n"
ROWS = """| S-1 | asked | every | Who uses it? | The answer is written down |
| S-2 | always | accounts | A way back for a forgotten password | Tests |
| S-4 | offered | accounts, sells | A file for the accountant | Its sums are compared |
| S-7 | always | customers | No company sees another | Tried with two companies |
"""
AREA = "## 1. Accounts\n\n"


def written(
    folder: Path, rows: str = ROWS, area: str = AREA, words: str = WORDS
) -> Path:
    path = folder / "product-standard.md"
    path.write_text(f"# The list\n\n{words}\n{area}{HEAD}{rows}", encoding="utf-8")
    return path


def test_a_point_counts_for_the_products_that_its_words_name(tmp_path: Path) -> None:
    standard = read_standard(written(tmp_path))

    def numbers(*product: str) -> list[str]:
        return [point.number for point in standard.for_product(product)]

    assert list(standard.words) == ["every", "accounts", "customers", "sells"]
    assert standard.areas == ("Accounts",)
    # A calculator has no accounts and takes no money.
    assert numbers() == numbers(EVERY) == ["S-1"]
    assert numbers("accounts") == ["S-1", "S-2", "S-4"]
    # One of a point's words is enough.
    assert numbers("sells") == ["S-1", "S-4"]
    [password] = [point for point in standard.points if point.number == "S-2"]
    assert (password.kind, password.area) == ("always", "Accounts")
    assert password.expected == "A way back for a forgotten password"
    assert password.proof == "Tests"


def test_a_word_brings_along_what_always_comes_with_it(tmp_path: Path) -> None:
    """Whoever forgets to say that customer companies sign in loses no point."""
    standard = read_standard(written(tmp_path))

    assert standard.described(["customers"]) == {"customers", "accounts"}
    assert [point.number for point in standard.for_product(["customers"])] == [
        "S-1",
        "S-2",
        "S-4",
        "S-7",
    ]


def test_a_word_that_the_list_does_not_have_is_never_passed_over(
    tmp_path: Path,
) -> None:
    """With a slip of the pen, the points of that word would silently be gone."""
    standard = read_standard(written(tmp_path))

    with pytest.raises(ValueError, match="no word 'acounts'"):
        standard.for_product(["sells", "acounts"])


def test_a_factory_without_the_list_has_none(tmp_path: Path) -> None:
    standard = read_standard(tmp_path / "product-standard.md")

    assert standard.points == ()
    assert standard.for_product([]) == ()


@pytest.mark.parametrize(
    ("rows", "why"),
    [
        (
            "| S-1 | always | every | a | b |\n| S-1 | asked | every | c? | d |",
            " uses a number twice: S-1",
        ),
        (
            "| S-1 | always | every | Sign  in | b |\n"
            "| S-2 | always | every | sign in | b |",
            ": S-1 and S-2 say the same",
        ),
        ("| S-1 | sometimes | every | a | b |", ": S-1 is of the kind 'sometimes'"),
        ("| S-1 | always | shops | a | b |", ": S-1 counts for 'shops'"),
        ("| S-1 | always | every, shops | a | b |", ": S-1 counts for 'shops'"),
        ("| S-1 | always |  | a | b |", ": S-1 doesn't say for which products"),
        ("| S-1 | always | every | a |", ": S-1 needs a number, a kind"),
        ("| S-1 | always | every | a | b | c |", ": S-1 needs a number, a kind"),
        ("| S-1 | always | every |  | b |", ": S-1 needs a sentence"),
        ("| S-1 | always | every | a |  |", ": S-1 needs a sentence"),
        (f"| S-1 | always | every | {'a' * 301} | b |", ": S-1 is longer than 300"),
        # A row that isn't read as a point would be a point that nobody misses.
        ("| S-one | always | every | a | b |", ": S-one isn't a number"),
        ("| 12 | always | every | a | b |", ": 12 isn't a number"),
        ("| s-12 | always | every | a | b |", ": s-12 isn't a number"),
        ("|  | always | every | a | b |", ": a row isn't a number"),
    ],
)
def test_a_wrong_list_is_refused(tmp_path: Path, rows: str, why: str) -> None:
    with pytest.raises(ConfigError, match=f"^product-standard.md{re.escape(why)}"):
        read_standard(written(tmp_path, f"{rows}\n"))


def test_a_table_without_its_head_loses_no_point(tmp_path: Path) -> None:
    path = written(tmp_path)
    path.write_text(path.read_text(encoding="utf-8").replace(HEAD, ""), "utf-8")

    numbers = [point.number for point in read_standard(path).points]

    assert numbers == ["S-1", "S-2", "S-4", "S-7"]


def test_a_table_about_something_else_is_left_alone(tmp_path: Path) -> None:
    path = written(tmp_path)
    more = "\n| Kind | What happens |\n| --- | --- |\n| always | It goes in |\n"
    path.write_text(path.read_text(encoding="utf-8") + more, encoding="utf-8")

    assert len(read_standard(path).points) == 4


def test_a_point_outside_every_area_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="S-1 stands before the first area"):
        read_standard(written(tmp_path, area=""))


@pytest.mark.parametrize(
    ("row", "why"),
    [
        ("| sells | takes money once more | |", "has the word 'sells' twice"),
        ("| public | all | acounts |", "'public' brings along 'acounts'"),
    ],
)
def test_a_wrong_table_of_words_is_refused(tmp_path: Path, row: str, why: str) -> None:
    with pytest.raises(ConfigError, match=why):
        read_standard(written(tmp_path, words=f"{WORDS}{row}\n"))


def test_a_list_without_its_table_of_words_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="S-1 counts for 'every'"):
        read_standard(written(tmp_path, words=""))


# From here on: the factory's own list.
OWN = read_standard(REPO / STANDARD_FILE)


def test_the_factorys_own_list_reads() -> None:
    assert OWN.points, "the list is empty"
    assert {point.kind for point in OWN.points} == set(KINDS)
    assert len(OWN.areas) == len(set(OWN.areas))
    assert {point.area for point in OWN.points} <= set(OWN.areas)
    rows = re.findall(
        r"(?m)^\| *S-", (REPO / STANDARD_FILE).read_text(encoding="utf-8")
    )
    assert len(rows) == len(OWN.points), "a row of the file isn't read as a point"


def test_every_word_of_the_table_is_used_and_a_small_tool_gets_little() -> None:
    used = {word for point in OWN.points for word in point.counts_for}

    assert used == set(OWN.words)
    # "A calculator sees about 5", says the plan.
    for_all = OWN.for_product([])
    assert 1 <= len(for_all) <= 6
    assert all(point.counts_for == (EVERY,) for point in for_all)
    assert len(OWN.for_product(OWN.words)) == len(OWN.points)


def test_whoever_signs_in_gets_the_points_about_accounts() -> None:
    with_accounts = set(OWN.for_product(["accounts"]))

    assert len(with_accounts) > len(OWN.for_product([]))
    for word in ("company", "customers", "public"):
        assert with_accounts < set(OWN.for_product([word])), word


def test_what_is_asked_is_a_question_and_nothing_else_is() -> None:
    for point in OWN.points:
        assert ("?" in point.expected) == (point.kind == "asked"), point.number


def test_a_point_for_a_requirement_has_no_word_that_requirements_refuse() -> None:
    """The analyst writes such a point into a requirement, in the list's own words."""
    checks = load_checks(load_factory(REPO), "product-analyst")
    vague: re.Pattern[str] = vars(checks)["VAGUE"]

    for point in OWN.points:
        if point.kind != "asked":
            found = vague.search(point.expected)
            assert not found, f"{point.number} says {found[0] if found else ''!r}"


def test_no_point_stands_in_two_files() -> None:
    """The screens, the situations and the packs have their own files."""
    others = [
        path
        for path in (REPO / ".factory").rglob("*.md")
        if path.name != Path(STANDARD_FILE).name
    ]
    assert len(others) > 4
    for path in others:
        text = " ".join(path.read_text(encoding="utf-8").split())
        assert not re.search(r"\bS-\d+\b", text), path.name
        for point in OWN.points:
            for sentence in re.split(r"(?<=[.?]) ", point.expected):
                assert sentence not in text, f"{point.number} is in {path.name} too"


def test_the_pack_that_the_list_points_to_has_those_numbers() -> None:
    own = (REPO / STANDARD_FILE).read_text(encoding="utf-8")
    named = re.search(r"`personal-data` \((P\d+) to (P\d+)\)", own)
    pack = (REPO / ".factory/packs/personal-data.md").read_text(encoding="utf-8")
    numbers = re.findall(r"(?m)^- \*\*(P\d+) ", pack)

    assert named, "the list no longer points to the pack"
    assert (numbers[0], numbers[-1]) == named.groups()
