"""The tests of the tiny app. A line `name: word` wants that word in the source."""

from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    """Run the tests of one folder, and write a report in the JUnit format."""
    words = " ".join(path.read_text() for path in Path("src").iterdir()).split()
    cases = []
    for path in sorted(Path(sys.argv[1]).rglob("*.test")):
        for line in path.read_text().splitlines():
            name, _, word = line.partition(": ")
            fault = "" if word in words else f'<failure message="{word} is missing"/>'
            place = f'classname="{path.stem}" name="{name}"'
            cases.append(f"<testcase {place}>{fault}</testcase>")
    Path("results").mkdir(exist_ok=True)
    report = f"<testsuite>{''.join(cases)}</testsuite>"
    Path("results", "tests.xml").write_text(report)
    return int("<failure" in report)


if __name__ == "__main__":
    sys.exit(main())
