"""The tools can't leave their folder."""

from __future__ import annotations

from pathlib import Path

import pytest

from agent.documents import document_tools
from agent.tools import Tool, ToolError


def tools(folder: Path) -> dict[str, Tool]:
    return {tool.name: tool for tool in document_tools(folder)}


@pytest.mark.parametrize("name", ["../secret.md", "/etc/passwd", "notes/a.md", "x.py"])
def test_only_listed_documents_are_read(tmp_path: Path, name: str) -> None:
    folder = tmp_path / "documents"
    folder.mkdir()
    (tmp_path / "secret.md").write_text("secret")
    (folder / "x.py").write_text("code")
    with pytest.raises(ToolError):
        tools(folder)["read_document"].run({"name": name})


def test_a_link_out_of_the_folder_is_not_a_document(tmp_path: Path) -> None:
    folder = tmp_path / "documents"
    folder.mkdir()
    (tmp_path / "secret.md").write_text("secret")
    (folder / "link.md").symlink_to(tmp_path / "secret.md")
    assert "link.md" not in tools(folder)["list_documents"].run({})


@pytest.mark.parametrize("name", ["../x", "A", "a b", "x" * 61])
def test_a_note_gets_a_plain_name(tmp_path: Path, name: str) -> None:
    with pytest.raises(ToolError):
        tools(tmp_path)["save_note"].run({"name": name, "text": "t"})


def test_a_note_is_never_written_over(tmp_path: Path) -> None:
    save = tools(tmp_path)["save_note"]
    save.run({"name": "a", "text": "first"})
    with pytest.raises(ToolError):
        save.run({"name": "a", "text": "second"})
    assert (tmp_path / "notes" / "a.md").read_text() == "first"
