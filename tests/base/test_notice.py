"""The message for Teams."""

from __future__ import annotations

import json
from pathlib import Path

from conftest import RUN, Bench

from factory import cli

LINK = "https://github.example/o/r/issues/7"


def told(bench: Bench, tmp_path: Path) -> str:
    """What would be sent now."""
    out = tmp_path / "notice.json"
    out.unlink(missing_ok=True)
    home = bench.home
    places = ["--home", home, "--settings", home / ".factory"]
    places += ["--records", home / ".factory" / "runs"]
    words = ["notice", RUN, "--link", LINK, "--out", str(out)]
    assert cli.main([*map(str, places), *words]) == 0
    return json.dumps(json.loads(out.read_text())) if out.is_file() else ""


def test_teams_hears_only_when_a_person_has_to_act(
    bench: Bench, tmp_path: Path
) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    assert told(bench, tmp_path) == ""

    bench.go()

    message = told(bench, tmp_path)
    assert f"Run {RUN}: your approval at Merge." in message
    assert LINK in message
    # Nothing of the request itself goes out.
    assert "amenities" not in message
