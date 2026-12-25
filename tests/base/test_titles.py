"""The title of a pull request reads well, also when the request is long."""

import pytest

from factory.engine import _short


@pytest.mark.parametrize(
    ("title", "shown"),
    [
        ("Fix the list", "Fix the list"),
        ("Fix the\nlist  now", "Fix the list now"),
        ("x" * 200, "x" * 119 + "…"),
    ],
)
def test_a_short_title(title: str, shown: str) -> None:
    assert _short(title) == shown


def test_a_long_title_is_cut_after_a_whole_word() -> None:
    title = "Deleting happens only after a person read the question, " * 4
    shown = _short(title)
    assert len(shown) <= 120 and shown.endswith("…")
    assert title.startswith(shown[:-1])
    assert title[len(shown) - 1] in " ,"
