"""What later runs are told about the finished ones."""

from __future__ import annotations

from pathlib import Path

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
