"""What later runs are told about the finished ones."""

from __future__ import annotations

from pathlib import Path

from conftest import Bench

from factory import earlier
from factory.records import Records
from factory.state import RunState


def put(
    records: Records, run_id: str, status: str, app: str | None, request: str
) -> None:
    state = RunState(run_id, "me", "2026-12-23T10:00:00+00:00", "test", 40, 360, [])
    state.status, state.app = status, app  # type: ignore[assignment]
    records.save(state)
    folder = records.folder(run_id)
    (folder / "00-request.md").write_text(request, encoding="utf-8")
    (folder / "02-prd.md").write_text(
        f"# PRD\n\n## Requirements\nRule of {run_id}\n", encoding="utf-8"
    )
    (folder / "adr").mkdir(exist_ok=True)
    (folder / "adr" / "1.md").write_text(
        "# Keep one list\n\n## Decision\nOne shared list.\n", encoding="utf-8"
    )


def test_only_finished_work_on_this_app_is_told(tmp_path: Path) -> None:
    records = Records(tmp_path)
    put(records, "0001-a", "done", "Bench Tracker", "# M1: sign-in\n")
    put(records, "0002-b", "stopped", "Bench Tracker", "# M2: given up\n")
    put(records, "0003-c", "done", "Other", "# Something else\n")
    text = earlier.work(records, "Bench Tracker")
    assert "## M1: sign-in" in text and "Rule of 0001-a" in text
    assert "Keep one list: One shared list." in text
    assert "0002-b" not in text and "0003-c" not in text
    assert earlier.work(records, "New App") == ""


def test_a_long_history_is_cut(tmp_path: Path) -> None:
    records = Records(tmp_path)
    for number in range(10):
        run_id = f"000{number}-x"
        put(records, run_id, "done", "App", f"# Change {number}\n")
        (records.folder(run_id) / "02-prd.md").write_text(
            "## Requirements\n" + "word " * 3000, encoding="utf-8"
        )
    text = earlier.work(records, "App")
    assert len(text) < earlier.LONGEST_ALL + 1000
    assert "Change 0" in text and "Change 9" in text


def picture(records: Records, run_id: str, task: str, name: str) -> Path:
    path = records.folder(run_id) / task / "screens" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"png of " + run_id.encode())
    return path


def test_the_newest_finished_pictures_show_the_app_today(tmp_path: Path) -> None:
    records = Records(tmp_path)
    for run_id, status, app in (
        ("0001-a", "done", "Bench Tracker"),
        ("0002-b", "done", "Bench Tracker"),
        ("0003-c", "stopped", "Bench Tracker"),
        ("0004-d", "done", "Other"),
    ):
        put(records, run_id, status, app, "# Work\n")
        state = records.load(run_id)
        state.started_at = f"2026-12-2{run_id[3]}T10:00:00+00:00"
        records.save(state)
        picture(records, run_id, "tasks/T-001", "early-desktop.png")
        picture(records, run_id, "tasks/T-002", "home-desktop.png")
    found = earlier.screens(records, "Bench Tracker")
    folder = records.folder("0002-b") / "tasks/T-002/screens"
    assert found == {"home-desktop.png": folder / "home-desktop.png"}
    assert earlier.screens(records, "New App") == {}


def test_a_small_fix_shows_the_app_today_too(tmp_path: Path) -> None:
    records = Records(tmp_path)
    for run_id in ("0001-a", "0002-b"):
        put(records, run_id, "done", "Bench Tracker", "# Work\n")
        state = records.load(run_id)
        state.started_at = f"2026-12-2{run_id[3]}T10:00:00+00:00"
        records.save(state)
    picture(records, "0001-a", "tasks/T-001", "home-desktop.png")
    # It has no requirements and no tasks.
    (records.folder("0002-b") / "02-prd.md").unlink()
    newest = picture(records, "0002-b", ".", "home-desktop.png")
    found = earlier.screens(records, "Bench Tracker")
    assert found["home-desktop.png"].samefile(newest)
    assert "0002-b" not in earlier.work(records, "Bench Tracker")


def test_each_app_of_a_joint_run_has_its_own_pictures(tmp_path: Path) -> None:
    records = Records(tmp_path)
    put(records, "0001-a", "done", None, "# Both\n")
    state = records.load("0001-a")
    state.apps = ["Bench Tracker", "Room Booking"]
    records.save(state)
    for app in ("bench-tracker", "room-booking"):
        picture(records, "0001-a", f"apps/{app}/tasks/T-001", f"{app}-phone.png")
    assert list(earlier.screens(records, "Room Booking")) == ["room-booking-phone.png"]


def test_only_those_who_make_screens_get_the_pictures(bench: Bench) -> None:
    put(bench.records, "0001-a", "done", "PropertyOS", "# Before\n")
    picture(bench.records, "0001-a", "tasks/T-001", "home-desktop.png")
    bench.play({}, app="PropertyOS", changes=["screens"])
    bench.start()
    given: dict[str, set[str]] = {}
    while bench.state().status == "ready":
        agent = bench.state().step.name
        folder = bench.plan().folder
        assert folder is not None
        given[agent] = {p.name for p in folder.work.glob("app-today/*/*")}
        bench.work(folder)
        bench.engine.save(bench.state().run_id, folder)
    assert "prototype-builder" in given, (bench.state(), list(given))
    assert given["prototype-builder"] == {"home-desktop.png"}
    assert given["product-analyst"] == set()
