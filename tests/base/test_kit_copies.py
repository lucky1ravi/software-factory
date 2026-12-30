"""The finished products look like their prototypes because both use the same styles."""

from pathlib import Path

FACTORY = Path(__file__).parents[2]


def test_the_starter_has_the_styles_of_the_kit() -> None:
    kit = (FACTORY / "src/factory/kit/kit.css").read_text(encoding="utf-8")
    own = (FACTORY / "starter/frontend/src/kit/kit.css").read_text(encoding="utf-8")
    assert own == kit, "Copy src/factory/kit/kit.css to starter/frontend/src/kit/."
