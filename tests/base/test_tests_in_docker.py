"""How scripts/tests.sh shares these tests out among its containers."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import REPO

DEAL = REPO / "scripts" / "deal_tests.py"
BROWSER = "tests/base/test_browser.py"
LONG = [
    f"{BROWSER}::test_the_example_of_the_kit_has_no_problems",
    f"{BROWSER}::test_too_many_screens_are_cut",
]


def script(*arguments: str) -> str:
    command = [sys.executable, str(DEAL), *arguments]
    done = subprocess.run(command, cwd=REPO, capture_output=True, text=True, check=True)
    return done.stdout


def dealt(parts: int, files: list[str], times: Path) -> list[list[str]]:
    """What each part gets to run."""
    every = script("deal", str(parts), "all", str(times), *files).split("\n")[:-1]
    assert len(every) == parts
    return [part.split() for part in every]


def runs(part: list[str], test: str) -> bool:
    """Whether a part runs this test: by itself, or with the rest of its file."""
    file = test.partition("::")[0]
    return test in part or (file in part and f"--deselect={test}" not in part)


@pytest.mark.parametrize("parts", [1, 3, 10, 200])
def test_every_test_runs_in_exactly_one_container(tmp_path: Path, parts: int) -> None:
    files = sorted(
        f"tests/base/{path.name}" for path in REPO.glob("tests/base/test_*.py")
    )
    assert BROWSER in files
    every = dealt(parts, files, tmp_path / "no-times-yet.txt")
    given = [one for part in every for one in part if one.endswith(".py")]
    assert sorted(given) == files
    for test in LONG:
        assert sum(runs(part, test) for part in every) == 1, test
    others = [one for part in every for one in part if one not in files]
    assert all(one.removeprefix("--deselect=") in LONG for one in others), others


def test_the_parts_take_about_as_long_as_each_other(tmp_path: Path) -> None:
    took = {"a.py": 60, "b.py": 40, "c.py": 40, "d.py": 20, "e.py": 20}
    times = tmp_path / "times.txt"
    times.write_text("".join(f"{s}.0 {name}\n" for name, s in took.items()), "utf-8")
    every = dealt(3, sorted(took), times)
    assert sorted(sum(took[name] for name in part) for part in every) == [60, 60, 60]


def test_a_file_without_a_time_counts_by_its_size(tmp_path: Path) -> None:
    large = max(REPO.glob("tests/base/test_*.py"), key=lambda path: path.stat().st_size)
    small = min(REPO.glob("tests/base/test_*.py"), key=lambda path: path.stat().st_size)
    files = [f"tests/base/{small.name}", f"tests/base/{large.name}"]
    every = dealt(2, [*files, "tests/base/test_agents.py"], tmp_path / "none.txt")
    assert every[0] == [files[1]]


def test_one_container_asks_for_its_own_part(tmp_path: Path) -> None:
    files = ["tests/base/test_agents.py", "tests/base/test_asking.py", BROWSER]
    every = dealt(4, files, tmp_path / "none.txt")
    for number, part in enumerate(every, 1):
        own = script("deal", "4", str(number), str(tmp_path / "none.txt"), *files)
        assert own.split() == part


def test_what_each_file_took_is_read_from_what_pytest_printed(tmp_path: Path) -> None:
    printed = tmp_path / "part-1.txt"
    lines = [
        "============ slowest durations ============",
        '12.00s call     tests/base/test_a.py::test_one[The path "Path 1": step 1]',
        "0.50s setup    tests/base/test_a.py::test_one[x]",
        f"133.47s call     {LONG[0]}",
        f"5.00s call     {BROWSER}::test_a_good_prototype_has_no_problems",
        "0.25s teardown tests/base/test_b.py::TestThings::test_two",
        "3 passed in 151.22s (0:02:31)",
    ]
    printed.write_text("\n".join(lines), encoding="utf-8")
    assert script("took", str(printed)).splitlines() == [
        "13.0 tests/base/test_a.py",
        "0.8 tests/base/test_b.py",
        f"5.5 {BROWSER}",
        f"134.0 {LONG[0]}",
    ]


def test_the_same_two_tests_run_alone_here_and_on_github() -> None:
    """Both places give the two longest tests a machine of their own."""
    workflow = (REPO / ".github" / "workflows" / "tests.yml").read_text("utf-8")
    longest = re.search(r"LONGEST: (.+)", workflow)
    assert longest is not None
    assert [f"{BROWSER}::{name}" for name in longest[1].split(" or ")] == LONG
    assert all(test.partition("::")[2] in DEAL.read_text("utf-8") for test in LONG)
