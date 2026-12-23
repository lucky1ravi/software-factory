"""Asking a running app whether it is up."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
import yaml

from factory import health
from factory.cli import main
from factory.config import load_apps, load_factory
from factory.errors import ConfigError, RecordError

REPO = Path(__file__).parents[2]
ADDRESS = "https://app.example.com/actuator/health/liveness"
NOW = "2027-01-14 08:00"


def answers(*each: str) -> health.Fetch:
    """An address that answers in this order."""
    left: Iterator[str] = iter(each)
    return lambda _: next(left)


def test_an_app_that_answers_is_left_alone() -> None:
    found = health.look(ADDRESS, "", NOW, answers(""), sleep=lambda _: None)
    assert (found.signal, found.down_since) == (None, "")


def test_one_failed_try_is_not_an_outage() -> None:
    fetch = answers("no answer (TimeoutError)", "")
    found = health.look(ADDRESS, "", NOW, fetch, sleep=lambda _: None)
    assert found.signal is None


def test_an_app_that_stops_answering_is_reported_once() -> None:
    down = answers(*["it answered 503"] * 6)
    first = health.look(ADDRESS, "", NOW, down, sleep=lambda _: None)
    assert first.signal
    assert first.signal["source"] == "alert"
    assert "503" in first.signal["text"]
    later = health.look(ADDRESS, first.down_since, NOW, down, sleep=lambda _: None)
    assert (later.signal, later.down_since) == (None, NOW)


def test_an_app_that_comes_back_is_forgotten() -> None:
    found = health.look(ADDRESS, NOW, NOW, answers(""), sleep=lambda _: None)
    assert (found.signal, found.down_since) == (None, "")
    assert NOW in found.note


def test_what_was_seen_is_kept(tmp_path: Path) -> None:
    seen = tmp_path / "health" / "app.json"
    health.write_down_since(seen, "")
    assert not seen.exists()
    health.write_down_since(seen, NOW)
    assert health.read_down_since(seen) == NOW
    health.write_down_since(seen, "")
    assert health.read_down_since(seen) == ""
    seen.write_text("not json", encoding="utf-8")
    with pytest.raises(RecordError):
        health.read_down_since(seen)


def test_the_command_writes_signals_when_an_app_stops(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    said = [""]
    monkeypatch.setattr(health, "_fetch", lambda _: said[0])
    monkeypatch.setattr(health, "BETWEEN_TRIES_SECONDS", 0)
    apps = f'apps:\n  - name: Desk\n    about: Desks\n    health: "{ADDRESS}"\n'
    (tmp_path / "apps.yaml").write_text(apps, encoding="utf-8")
    signals = tmp_path / "signals.yaml"
    places = ["--home", str(REPO), "--settings", str(tmp_path)]
    places += ["--records", str(tmp_path / "records")]
    words = [*places, "health", "--app", "Desk", "--signals", str(signals)]
    assert main(words) == 0
    assert not signals.exists()
    said[0] = "it answered 500"
    assert main(words) == 0
    assert yaml.safe_load(signals.read_text())["signals"][0]["source"] == "alert"
    signals.unlink()
    assert main(words) == 0
    assert not signals.exists()


def test_a_health_address_must_be_https(tmp_path: Path) -> None:
    apps = tmp_path / "apps.yaml"
    apps.write_text(
        "apps:\n  - name: Desk\n    about: Desks\n    health: file:///etc/passwd\n",
        encoding="utf-8",
    )
    with pytest.raises(ConfigError):
        load_apps(load_factory(REPO), apps)
