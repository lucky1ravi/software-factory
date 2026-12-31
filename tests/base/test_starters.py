"""What people read about each starter is right, and can't fall behind."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml
from conftest import REPO

from factory.errors import ConfigError
from factory.new_app import KITS
from factory.starters import ABOUT, files, read


def test_every_starter_is_described_with_todays_versions() -> None:
    starters = {one["id"]: one for one in read(REPO)}
    assert starters.keys() == KITS.keys()
    for one in starters.values():
        assert (REPO / one["folder"]).is_dir()
        assert one["ready"] and one["missing"] and one["good_for"] and one["not_for"]
        # An unquoted comma in the file would cut a text off and make a new key of it.
        assert all(part.keys() == {"title", "text"} for part in one["ready"])
        about = yaml.safe_load((REPO / one["folder"] / ABOUT).read_text("utf-8"))
        known = {"part", "tool", "does", "file", "find", "with"}
        assert all(tool.keys() <= known for tool in about["stack"])
    tools = {tool["tool"]: tool["version"] for tool in starters["web"]["stack"]}
    pom = (REPO / "starters/web/backend/pom.xml").read_text(encoding="utf-8")
    assert f"<version>{tools['Spring Boot']}</version>" in pom
    assert tools["Terraform"].endswith(" or newer")


def test_a_version_that_moved_is_noticed(tmp_path: Path) -> None:
    for path in set(files(REPO)):
        there = tmp_path / path.relative_to(REPO)
        there.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, there)
    # The published app has only these files, and says the same.
    assert read(tmp_path) == read(REPO)
    (tmp_path / "starters/web/compose.yaml").write_text("services: {}\n")
    with pytest.raises(ConfigError, match="the version of PostgreSQL"):
        read(tmp_path)
    (tmp_path / "starters/web" / ABOUT).unlink()
    assert "web" not in {one["id"] for one in read(tmp_path)}
