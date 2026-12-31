#!/usr/bin/env python3
"""Share the test files out among the containers of scripts/tests.sh.

    deal_tests.py deal 10 3 times.txt tests/base/test_a.py ...   what part 3 of 10 runs
    deal_tests.py deal 10 all times.txt tests/base/test_a.py ... every part, a line each
    deal_tests.py took part-3.txt                                how long each file took

A part gets the longest file that is left, until all are dealt, so that the parts end at
about the same time. Without a time from an earlier run, the size of a file stands in.
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

BROWSER = "tests/base/test_browser.py"
# Two tests take as long as all the other browser tests together, so each is dealt by
# itself. They are the same two as in .github/workflows/tests.yml.
ALONE = (
    f"{BROWSER}::test_the_example_of_the_kit_has_no_problems",
    f"{BROWSER}::test_too_many_screens_are_cut",
)
# What a test that is dealt by itself counts for until it has a time, and how many
# bytes of a test file take about a second.
UNKNOWN, BYTES_A_SECOND = 120.0, 2500
TOOK = re.compile(r"^(\d+\.\d+)s (?:call|setup|teardown)\s+(\S+?\.py)(::\w+)?", re.M)


def deal(parts: int, files: list[str], took: dict[str, float]) -> list[list[str]]:
    """What each part runs, as arguments for pytest."""
    units = [*files, *(ALONE if BROWSER in files else ())]
    weight = {unit: took.get(unit, _guess(unit)) for unit in units}
    sums: list[float] = [0.0] * parts
    dealt: list[list[str]] = [[] for _ in range(parts)]
    for unit in sorted(units, key=lambda unit: (-weight[unit], unit)):
        least = sums.index(min(sums))
        sums[least] += weight[unit]
        dealt[least].append(unit)
    return [_arguments(part) for part in dealt]


def _guess(unit: str) -> float:
    if unit in ALONE:
        return UNKNOWN
    path = Path(unit)
    return path.stat().st_size / BYTES_A_SECOND if path.is_file() else 1.0


def _arguments(part: list[str]) -> list[str]:
    """A file stands for all of its tests, so those of another part are left out."""
    if BROWSER not in part:
        return part
    rest = [unit for unit in part if unit not in ALONE]
    return [*rest, *(f"--deselect={one}" for one in ALONE if one not in part)]


def took(output: str) -> dict[str, float]:
    """The seconds of each file, and of each test that is dealt by itself."""
    seconds: dict[str, float] = defaultdict(float)
    for time, path, test in TOOK.findall(output):
        unit = path + test
        seconds[unit if unit in ALONE else path] += float(time)
    return dict(seconds)


def _known(path: Path) -> dict[str, float]:
    known = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            seconds, _, unit = line.partition(" ")
            if unit:
                known[unit] = float(seconds)
    return known


def main(arguments: list[str]) -> None:
    match arguments:
        case ["deal", parts, part, times, *files]:
            dealt = deal(int(parts), files, _known(Path(times)))
            wanted = dealt if part == "all" else [dealt[int(part) - 1]]
            sys.stdout.writelines(" ".join(one) + "\n" for one in wanted)
        case ["took", *outputs]:
            for output in outputs:
                text = Path(output).read_text(encoding="utf-8", errors="replace")
                for unit, seconds in sorted(took(text).items()):
                    # A little more, so that a file that took no time still counts.
                    sys.stdout.write(f"{seconds + 0.5:.1f} {unit}\n")
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
