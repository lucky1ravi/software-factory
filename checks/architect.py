"""Fixed checks on the Architect's design: it's complete, and its numbers are right."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import yaml

from factory import product
from factory.checks import CheckInput, Finding
from factory.documents import PRD, part, readable, requirements, table_rows
from factory.several import CONTRACT, CONTRACT_PARTS, calls, examples

DESIGN, DATA, COST = "05-architecture.md", "05-data-model.md", "05-cost-estimate.md"
RECORDS, STANDARDS, PRICES = "adr", "standards.md", "prices.yaml"
NEW, NO_PRICE = "New in the stack", "Not in the price list"
PARTS = {
    DESIGN: (
        "In short",
        "Tools",
        NEW,
        "Parts",
        "Main flow",
        "API",
        "Easy to get wrong",
        "Targets",
        "What I assumed",
        "Not needed now",
        "Requirements",
    ),
    DATA: ("Tables", "Migration", "Going back", "Personal data"),
    COST: ("What I assumed", "Cost", NO_PRICE, "Compared with our limit"),
}
RECORD_PARTS = ("Context", "Decision", "Alternatives considered", "Consequences")
RECORD_NAME = re.compile(r"(\d+)-[a-z0-9]+(?:-[a-z0-9]+)*\.md")
FEWEST_OPTIONS = 2
ID = re.compile(r"REQ-\d+")
# "Every page", or "All other pages", in place of a page's name.
SEVERAL = re.compile(
    r"\b(?:every|all|each|any|both|other)\b.*\bpages?\b", re.IGNORECASE
)
AMOUNT = re.compile(r"([\d,.]+) = ([\d,.]+)")
# "No order gets lost" and "not slower than today" are as exact as a number.
EXACT = re.compile(
    r"\d|\b(?:no|none|never|every|each|all|always|today)\b", re.IGNORECASE
)
NONE = re.compile(r"none\b", re.IGNORECASE)
LIMIT = re.compile(r"Limit: US\$([\d,]+) a month")
ESTIMATES = ("low", "expected", "high")
# What can go otherwise on a page: its headings are the groups to think of.
SITUATIONS, PAGES = "situations.md", "Pages and situations"


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Architect hands over."""
    match given.answer["status"]:
        case "done":
            found = [*_problems(given), *_contract(given)]
            problems = [Finding("fix", text) for text in found]
            return problems or [Finding("note", text) for text in _notes(given.files)]
    return []


def _contract(given: CheckInput) -> Iterator[str]:
    """With several apps, the agreement between them is complete."""
    if not given.run_apps:
        return
    path = given.files / CONTRACT
    if not path.is_file():
        yield f"{CONTRACT} is missing. This request changes several apps."
        return
    text = _text(path)
    for heading in CONTRACT_PARTS:
        if not part(text, heading):
            yield f'{CONTRACT} needs "## {heading}".'
    for app in given.run_apps:
        if app not in (part(text, "Apps") or ""):
            yield f'{CONTRACT}: say under "## Apps" what {app} offers and uses.'
    if not calls(text):
        yield f'{CONTRACT} needs one "### name" under "## Calls" for each call.'
    for name, found in examples(path.read_text(encoding="utf-8")).items():
        if not found or None in found:
            yield (
                f"{CONTRACT}: {name} needs an example of a request and its answer "
                "in a ```json block that is valid JSON."
            )


def _problems(given: CheckInput) -> Iterator[str]:
    missing = [name for name in PARTS if not (given.files / name).is_file()]
    if missing:
        yield from (f"{name} is missing." for name in missing)
        return
    for name, headings in PARTS.items():
        text = _text(given.files / name)
        for heading in headings:
            if not part(text, heading):
                yield f'{name} needs "## {heading}". Write "None" if there is nothing.'
    design = _text(given.files / DESIGN)
    # There is one design for the whole product, also in the run of one milestone.
    known = {item.name for item in requirements(product.whole(given.files))}
    yield from _coverage(design, known)
    yield from _calls(design, known)
    yield from _flow(given.files / DESIGN)
    yield from _targets(design)
    yield from _situations(given.files, design)
    yield from _records(given.files, design)
    yield from _cost(given.files)


def _coverage(design: str, known: set[str]) -> Iterator[str]:
    """Every requirement is met somewhere, and none is made up."""
    rows = [row for row in _rows(design, "Requirements") if len(row) == 2]
    counts = Counter(row[0] for row in rows)
    for name in sorted(known, key=_number):
        if counts[name] != 1:
            yield (
                f'{DESIGN}: {name} is {counts[name]} times in the table under "## '
                'Requirements", not once.'
            )
    for name in counts.keys() - known:
        yield f'{DESIGN}: "{name}" is in that table, but {PRD} has no such requirement.'
    for name, how in rows:
        if not how:
            yield f"{DESIGN}: say how {name} is met."


def _calls(design: str, known: set[str]) -> Iterator[str]:
    """Every call exists for a requirement."""
    text = part(design, "API") or ""
    if text and not NONE.match(text) and not _rows(design, "API"):
        yield f'{DESIGN}: "## API" needs its table, or "None".'
    for row in _rows(design, "API"):
        ids = set(ID.findall(row[-1])) if len(row) == 5 else set()
        if not ids or not ids <= known:
            yield (
                f'{DESIGN}: the call "{row[0]}" needs all 5 columns, and the last one '
                "names the requirements that need it."
            )


def _flow(path: Path) -> Iterator[str]:
    flow = part(path.read_text(encoding="utf-8"), "Main flow")
    if flow and "```mermaid" not in flow:
        yield f'{DESIGN}: draw the main flow as a "mermaid" diagram.'


def _targets(design: str) -> Iterator[str]:
    rows = _rows(design, "Targets")
    if not rows and part(design, "Targets"):
        yield f'{DESIGN}: "## Targets" needs its table.'
    for row in rows:
        if len(row) != 3 or not EXACT.search(row[1]) or not row[2]:
            yield (
                f'{DESIGN}: the target "{row[0]}" needs a number, or a word such as '
                '"every", "no" or "than today", and a way to test it.'
            )


def _situations(folder: Path, design: str) -> Iterator[str]:
    """For each page, somebody thought of every group of situations."""
    path = folder / SITUATIONS
    if not path.is_file():
        return
    said = part(design, PAGES)
    drawn = any((folder / "prototype").glob("**/*.*"))
    if not said or (NONE.match(said) and drawn):
        why = "with a row for each approved page" if drawn else 'or "None"'
        yield f'{DESIGN} needs "## {PAGES}", {why}.'
        return
    if NONE.match(said):
        return
    rows = _rows(design, PAGES)
    if not rows:
        yield f'{DESIGN}: "## {PAGES}" needs its table.'
    groups = re.findall(r"^## (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
    for row in rows:
        if len(row) != 4:
            yield f'{DESIGN}: the page "{row[0]}" needs all 4 columns of "## {PAGES}".'
            continue
        if SEVERAL.search(row[0]):
            yield (
                f'{DESIGN}: give each page a row of its own in "## {PAGES}". '
                f'"{row[0]}" hides which page nobody has thought about.'
            )
        words = " ".join(row[1:]).lower()
        if left := [name for name in groups if name.lower() not in words]:
            yield (
                f'{DESIGN}: for the page "{row[0]}", say what happens with: '
                f"{'; '.join(left)}. The groups are in {SITUATIONS}."
            )


def _records(folder: Path, design: str) -> Iterator[str]:
    """Each decision record is complete, and the design mentions it."""
    paths = sorted((folder / RECORDS).glob("**/*.*"))
    numbers = []
    for path in paths:
        name = path.relative_to(folder).as_posix()
        found = RECORD_NAME.fullmatch(path.name)
        if found is None:
            yield f"{name} must be called like {RECORDS}/1-keep-files-in-s3.md."
            continue
        numbers.append(int(found[1]))
        yield from _record(name, _text(path))
        if name not in design:
            yield f"{DESIGN} must mention {name}."
    if sorted(numbers) != list(range(1, len(numbers) + 1)):
        yield f"Number the files in {RECORDS}/ from 1, without a gap."
    for line in _listed(design, NEW):
        if not any(path.relative_to(folder).as_posix() in line for path in paths):
            yield (
                f'{DESIGN}: "{_short(line)}" is new, so it needs a decision record. '
                f"Name its file in this line, such as ({RECORDS}/1-short-name.md)."
            )


def _record(name: str, text: str) -> Iterator[str]:
    for heading in RECORD_PARTS:
        if not part(text, heading):
            yield f'{name} needs "## {heading}".'
    options = [row for row in _rows(text, RECORD_PARTS[2]) if len(row) == 4]
    if len(options) < FEWEST_OPTIONS:
        yield (
            f"{name}: compare at least {FEWEST_OPTIONS} other options in a table with "
            "the columns Option, Cost a month, Risk and Why not."
        )
    results = part(text, RECORD_PARTS[3]) or ""
    for kind in ("Good", "Bad"):
        if results and not re.search(rf"^- {kind}: \S", results, re.MULTILINE):
            yield f'{name}: "## Consequences" needs a line "- {kind}: ...".'


def _cost(folder: Path) -> Iterator[str]:
    """Every amount uses a price from the list, and everything adds up."""
    prices = _prices(folder / PRICES)
    text = _text(folder / COST)
    rows = [row for row in _rows(text, "Cost") if len(row) == 4]
    totals = [row for row in rows if row[0].lower() == "total"]
    if len(totals) != 1 or rows[-1:] != totals:
        yield f'{COST}: the table under "## Cost" needs 4 columns, and "Total" last.'
        return
    sums = [0.0, 0.0, 0.0]
    for name, *cells in rows[:-1]:
        price = prices.get(name)
        if price is None:
            yield (
                f'{COST}: "{name}" isn\'t in {PRICES}. Copy the name exactly, or put '
                f'it under "## {NO_PRICE}".'
            )
            continue
        for position, cell in enumerate(cells):
            found = AMOUNT.fullmatch(cell)
            if found is None:
                yield f'{COST}: "{cell}" for {name} must look like: 730 = 15.33'
                continue
            quantity, amount = map(_value, found.groups())
            sums[position] += amount
            if abs(quantity * price - amount) > max(0.01, quantity * price / 200):
                yield (
                    f"{COST}: {name}, {ESTIMATES[position]}: {found[1]} times "
                    f"{price:g} is {quantity * price:.2f}, not {found[2]}."
                )
    written = [_value(cell) for cell in totals[0][1:]]
    for name, right, total in zip(ESTIMATES, sums, written, strict=True):
        if abs(right - total) > 0.05:
            yield f"{COST}: the {name} total is {right:.2f}, not {total:.2f}."
    if written != sorted(written):
        yield f"{COST}: low can't be more than expected, or expected more than high."


def _notes(folder: Path) -> Iterator[str]:
    """What the approver has to know at the gate."""
    cost = _text(folder / COST)
    low, expected, high = map(_value, _rows(cost, "Cost")[-1][1:])
    if high:
        yield (
            f"This costs US${expected:,.2f} more a month, or between US${low:,.2f} and "
            f"US${high:,.2f}."
        )
    for line in _listed(_text(folder / DESIGN), NEW):
        yield f"New in the stack: {line}"
    for line in _listed(cost, NO_PRICE):
        yield f"Without a price: {line}"
    limit = LIMIT.search(_text(folder / STANDARDS))
    if limit and expected > _value(limit[1]):
        yield (
            f"The expected cost of US${expected:,.2f} a month is above our limit of "
            f"US${limit[1]}."
        )


def _prices(path: Path) -> Mapping[str, float]:
    items: Mapping[str, Mapping[str, Any]] = yaml.safe_load(
        path.read_text(encoding="utf-8")
    )["items"]
    return {name: float(item["usd"]) for name, item in items.items()}


def _text(path: Path) -> str:
    return readable(path.read_text(encoding="utf-8")) if path.is_file() else ""


def _rows(text: str, heading: str) -> list[list[str]]:
    return list(table_rows(part(text, heading) or ""))


def _listed(text: str, heading: str) -> list[str]:
    """The lines of a list under this heading, or nothing if it says "None"."""
    return re.findall(r"^- (.+)$", part(text, heading) or "", re.MULTILINE)


def _short(line: str) -> str:
    return line if len(line) <= 60 else f"{line[:57]}..."


def _number(name: str) -> int:
    return int(name.split("-")[1])


def _value(text: str) -> float:
    """A number such as "1,460" or "30.66"."""
    try:
        return float(re.sub(r"US\$|\$|,", "", text).strip())
    except ValueError:
        return -1.0
