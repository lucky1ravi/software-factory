"""New weak points in the apps' packages."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import REPO

from factory.cli import main
from factory.packages import Package
from factory.watch import look, read_known, write_known

NOW = "2026-12-24 06:53"
WEAK = {
    "GHSA-1": {"summary": "Old", "database_specific": {"severity": "HIGH"}},
    "GHSA-2": {
        "summary": "New",
        "database_specific": {"severity": "CRITICAL"},
        "affected": [
            {
                "package": {"name": "a"},
                "ranges": [{"type": "ECOSYSTEM", "events": [{"fixed": "3"}]}],
            }
        ],
    },
    "GHSA-3": {"summary": "Small", "database_specific": {"severity": "LOW"}},
}


def answers(found: list[str]) -> Any:
    def ask(path: str, body: Any) -> dict[str, Any]:
        del body
        if path == "querybatch":
            return {"results": [{"vulns": [{"id": n} for n in found]}]}
        detail: dict[str, Any] = dict(WEAK[path.removeprefix("vulns/")])  # type: ignore[call-overload]
        return detail

    return ask


def test_the_first_look_only_remembers_and_later_ones_report() -> None:
    a = [Package("PyPI", "a", "1")]
    first = look(a, None, NOW, answers(["GHSA-1"]))
    assert first.signals == () and first.known == ("GHSA-1 a",)
    again = look(a, frozenset(first.known), NOW, answers(["GHSA-1", "GHSA-3"]))
    assert again.signals == ()
    later = look(a, frozenset(first.known), NOW, answers(["GHSA-1", "GHSA-2"]))
    (signal,) = later.signals
    assert (signal["source"], signal["package"]) == ("dependency", "a")
    assert "New." in signal["text"] and "Fixed in 3." in signal["text"]
    assert later.known == ("GHSA-1 a", "GHSA-2 a")


def test_what_was_seen_is_kept(tmp_path: Path) -> None:
    path = tmp_path / "watch" / "a.json"
    assert read_known(path) is None
    write_known(path, ["x a"])
    assert read_known(path) == frozenset({"x a"})


def test_the_command_writes_signals_for_agent_13(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    (tmp_path / "code").mkdir()
    (tmp_path / "code" / "requirements.txt").write_text("a==1\n")
    found = ["GHSA-1"]
    monkeypatch.setattr(
        "factory.packages._ask_osv",
        lambda path, body: answers(found)(path, body),
    )
    words = [
        "--home",
        str(REPO),
        "--settings",
        str(REPO / ".factory"),
        "--records",
        str(tmp_path / "records"),
        "watch",
        "--app",
        "smart-queue",
        "--code",
        str(tmp_path / "code"),
        "--signals",
        str(tmp_path / "signals.yaml"),
        "--outputs",
        str(tmp_path / "out.txt"),
    ]
    assert main(words) == 0
    assert not (tmp_path / "signals.yaml").exists()
    found.append("GHSA-2")
    assert main(words) == 0
    data = yaml.safe_load((tmp_path / "signals.yaml").read_text())
    assert data["signals"][0]["id"] == "D1"
    assert "found=true" in (tmp_path / "out.txt").read_text()
    capsys.readouterr()
