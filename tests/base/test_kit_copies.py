"""Prototypes and finished products look the same because they use the same parts.

An app is made from one folder, so each starter has a copy.
These tests keep the copies equal.
"""

from pathlib import Path

import pytest

FACTORY = Path(__file__).parents[2]
SERVER = FACTORY / "starters/web/frontend/src/kit"
PAGE = FACTORY / "starters/page/frontend/src/kit"
# What needs a server, or needs that there is none.
OWN = {"DataTable.tsx", "Loaded.tsx", "photo.ts", "kit.test.tsx", "loaded.test.tsx"}
OWN |= {"ListTable.tsx", "kept.ts", "place.ts", "page.test.tsx"}


def test_the_starter_has_the_styles_of_the_kit() -> None:
    kit = (FACTORY / "src/factory/kit/kit.css").read_text(encoding="utf-8")
    own = (SERVER / "kit.css").read_text(encoding="utf-8")
    assert own == kit, "Copy src/factory/kit/kit.css to starters/web/frontend/src/kit/."


NAMES = {f.name for folder in (SERVER, PAGE) for f in folder.iterdir()}


@pytest.mark.parametrize("name", sorted(NAMES - OWN))
def test_both_starters_have_the_same_parts(name: str) -> None:
    one, other = ((folder / name) for folder in (SERVER, PAGE))
    assert one.is_file() and other.is_file(), f"{name} is only in one starter."
    assert one.read_text(encoding="utf-8") == other.read_text(encoding="utf-8")
