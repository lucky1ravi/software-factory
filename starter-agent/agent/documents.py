"""The example tools: read the documents of one folder, and save a note beside them."""

from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from agent.tools import Tool, ToolError

KINDS = (".md", ".txt")
NOTE_NAME = re.compile(r"[a-z0-9-]{1,60}")
MOST_NOTE = 20_000


def document_tools(folder: Path) -> tuple[Tool, ...]:
    return (
        Tool(
            "list_documents",
            "The names of the documents that you can read.",
            _form({}),
            lambda given: "\n".join(_documents(folder)) or "There are no documents.",
        ),
        Tool(
            "read_document",
            "The text of one document, by its name from list_documents.",
            _form({"name": "The document's name"}),
            lambda given: _read(folder, given),
        ),
        Tool(
            "save_note",
            "Save a new note. A person is asked first.",
            _form({"name": "Small letters, numbers and hyphens", "text": "The note"}),
            lambda given: _save(folder, given),
            changes=True,
        ),
    )


def _form(fields: Mapping[str, str]) -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": list(fields),
        "properties": {
            name: {"type": "string", "description": words}
            for name, words in fields.items()
        },
    }


def _documents(folder: Path) -> list[str]:
    """Only real files right in the folder: a link could point anywhere."""
    return sorted(
        path.name
        for path in folder.iterdir()
        if path.suffix in KINDS and path.is_file() and not path.is_symlink()
    )


def _text(given: Mapping[str, Any], name: str) -> str:
    value = given.get(name)
    if not isinstance(value, str) or not value:
        raise ToolError(f"Give {name} as text.")
    return value


def _read(folder: Path, given: Mapping[str, Any]) -> str:
    name = _text(given, "name")
    # The name has to be one from the list, so no path can lead out of the folder.
    if name not in _documents(folder):
        raise ToolError("There is no document with this name.")
    return (folder / name).read_text(encoding="utf-8", errors="replace")


def _save(folder: Path, given: Mapping[str, Any]) -> str:
    name, text = _text(given, "name"), _text(given, "text")
    if not NOTE_NAME.fullmatch(name):
        raise ToolError("A name has small letters, numbers and hyphens only.")
    if len(text) > MOST_NOTE:
        raise ToolError(f"A note has at most {MOST_NOTE} characters.")
    notes = folder / "notes"
    if notes.is_symlink():
        raise ToolError("The notes folder is a link, so nothing is written there.")
    notes.mkdir(exist_ok=True)
    try:
        with (notes / f"{name}.md").open("x", encoding="utf-8") as file:
            file.write(text)
    except FileExistsError as error:
        raise ToolError("A note with this name is there already.") from error
    return f"Saved notes/{name}.md."
