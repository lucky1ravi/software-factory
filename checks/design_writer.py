"""Fixed checks on the four design documents."""

from __future__ import annotations

from collections.abc import Iterator

from factory import additions, papers
from factory.checks import CheckInput, Finding
from factory.documents import table_rows

# A list with more points than this helps nobody. The rest comes back next time.
MOST_POINTS = 60
DECISIONS = "Decisions needed"


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Design Writer hands over."""
    if given.answer["status"] != "done":
        return []
    found = papers.problems(given.files)
    serious = [one.text for one in found if one.serious]
    serious += additions.without_a_milestone(given.files)
    thin = [one.text for one in found if not one.serious]
    if serious or (thin and not given.failed_before):
        points = [*serious, *thin]
        fixes = [Finding("fix", text) for text in points[:MOST_POINTS]]
        if len(points) > MOST_POINTS:
            more = f"There are {len(points) - MOST_POINTS} more points like these."
            fixes.append(Finding("fix", more))
        return fixes
    # It had its chance to go deeper. A person hears about it, and the run goes on.
    left = [Finding("left", f"The design documents could say more. {t}") for t in thin]
    return [*left, *(Finding("note", text) for text in _to_decide(given))]


def _to_decide(given: CheckInput) -> Iterator[str]:
    """What a person has to look at before they approve the design."""
    for document in papers.standard():
        text = papers.read(given.files / document.file)
        for row in table_rows(papers.section(text, DECISIONS) or ""):
            if len(row) >= 4:
                yield f"To decide: {row[1]} We suggest: {row[3]}"
    for row in table_rows(papers.read(given.files / papers.ADDED)):
        if len(row) >= 3:
            yield f"Added to the design: {row[1]}. {row[2]}"
