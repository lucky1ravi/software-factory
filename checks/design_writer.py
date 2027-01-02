"""Fixed checks on the four design documents."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping

from factory import additions, decisions, papers, product
from factory.checks import CheckInput, Finding
from factory.decisions import CHAPTER, Decision, Said
from factory.documents import table_rows
from factory.notes import ADDED, UNDECIDED

# A list with more points than this helps nobody. The rest comes back next time.
MOST_POINTS = 60
HOW_DECIDED = (
    'Its cell under "State" says "Decided on", the day of the answer, ", in the answer '
    'to our question:", and then what was decided'
)
# The gate names this many changed chapters of a document, and counts the rest.
MOST_CHAPTERS = 4


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Design Writer hands over."""
    if given.answer["status"] != "done":
        return []
    found = papers.problems(given.files)
    serious = [one.text for one in found if one.serious]
    serious += additions.without_a_milestone(given.files)
    thin = [one.text for one in found if not one.serious]
    # What was thin before this step has had its chance. After a person's answer, only
    # what the change made thin goes back.
    known = (
        {one.text for one in papers.problems(given.earlier)} if given.earlier else ()
    )
    new = [text for text in thin if text not in known]
    if serious or (new and not given.failed_before):
        points = [*serious, *new]
        fixes = [Finding("fix", text) for text in points[:MOST_POINTS]]
        if len(points) > MOST_POINTS:
            more = f"There are {len(points) - MOST_POINTS} more points like these."
            fixes.append(Finding("fix", more))
        return fixes
    said = decisions.said(papers.read(given.files / decisions.ANSWERS))
    if unheard := list(_not_as_said(given, said)):
        return [Finding("fix", text) for text in unheard]
    # It had its chance to go deeper. A person hears about it, and the run goes on.
    left = [Finding("left", f"The design documents could say more. {t}") for t in thin]
    return [
        *left,
        *_to_decide(given, said),
        *(
            Finding("note", text)
            for text in (*_read_as(given, said), *_changed(given), *_added(given))
        ),
    ]


def _changed(given: CheckInput) -> Iterator[str]:
    """Which chapters differ from the documents that a person had at a gate before."""
    if given.earlier is None or not given.passed_before:
        return
    found = []
    for document in papers.standard():
        old = papers.chapters(papers.read(given.earlier / document.file))
        new = papers.chapters(papers.read(given.files / document.file))
        titles = [title for title in {**old, **new} if old.get(title) != new.get(title)]
        if old and titles:
            named = ", ".join(f'"{title}"' for title in titles[:MOST_CHAPTERS])
            if more := len(titles[MOST_CHAPTERS:]):
                named += f" and {more} more chapter{'s' * (more > 1)}"
            found.append(f"{document.title}: {named}.")
    if found:
        yield f"Changed in the design documents: {' '.join(found)}"


def _not_as_said(given: CheckInput, said: Mapping[str, Said]) -> Iterator[str]:
    """Where the documents don't follow what a person said to a decision.

    Only what a program could read in the answer counts here. The rest is the
    writer's reading, and whatever it leaves open is shown to the person again.
    """
    still_open = {one.number for one in decisions.open_in(given.files)}
    decided = decisions.decided_in(given.files)
    # What a person leaves open here can still be settled by their words later on.
    just_asked = decisions.asked(given.asked)
    for number, one in said.items():
        gone = number not in still_open and number not in decided
        if one.kind == "suggested" and (number in still_open or gone):
            yield (
                f"Decision {number}: a person decided it as you suggested. "
                f'{HOW_DECIDED}, in every table under "{CHAPTER}" that lists it.'
            )
        elif one.kind == "open" and (gone or number in just_asked & set(decided)):
            yield (
                f"Decision {number}: a person left it open. Its row stays in every "
                f'table under "{CHAPTER}" that lists it, with "Open" under "State".'
            )
        elif one.kind == "own" and gone:
            yield (
                f'Decision {number}: a person answered "{one.words}", and no table '
                f'under "{CHAPTER}" lists it any more. Its row stays. If the answer '
                f"settles it: {HOW_DECIDED}."
            )
    for number, state in decided.items():
        if re.search(r"\bby\b", state.partition(":")[0]):
            yield (
                f'Decision {number}: "{state}" names who decided it, and nobody told '
                f"you that. {HOW_DECIDED}."
            )
    for number in sorted(still_open & set(decided)):
        if number not in said or said[number].kind != "suggested":
            yield (
                f"Decision {number} is decided in one document and open in another. "
                'It has the same "State" in every table that lists it.'
            )


def _read_as(given: CheckInput, said: Mapping[str, Said]) -> Iterator[str]:
    """What the writer made of a person's own words, so that they can put it right."""
    before = decisions.decided_in(given.earlier) if given.earlier else {}
    for number, state in decisions.decided_in(given.files).items():
        taken = number in said and said[number].kind == "suggested"
        if not taken and state != before.get(number):
            yield f"Written down as your decision {number}: {state}"


def _to_decide(given: CheckInput, said: Mapping[str, Said]) -> Iterator[Finding]:
    """Each open decision: a question the first time, and then a point that stays."""
    asked = decisions.asked(given.asked) | set(said)
    if given.earlier:
        # A milestone asks for what is new. The rest was asked for the whole product.
        asked |= product.known_decisions(given.earlier)
    for one in decisions.open_in(given.files):
        if one.number in asked:
            yield Finding("left", _still_open(one, said.get(one.number)))
        else:
            yield Finding("ask", decisions.question(one))


def _still_open(one: Decision, said: Said | None) -> str:
    text = f"{UNDECIDED}{one.number}): {one.decision}"
    if one.suggestion.strip():
        text += f" Until then the design follows the suggestion: {one.suggestion}"
    if said and said.kind == "own":
        # Their answer asks for another design, or the writer couldn't build on it.
        text += f' You answered: "{said.words}".'
    return text


def _added(given: CheckInput) -> Iterator[str]:
    """What the documents promise beyond the design, for the person who approves."""
    titles = {document.title for document in papers.standard()}
    # What other milestones build was shown when the product's design was approved.
    mine = additions.promised(given.files)
    for row in table_rows(papers.read(given.files / papers.ADDED)):
        if len(row) >= 3 and row[0] in mine:
            named = row[4].partition(",")[0].strip() if len(row) > 4 else ""
            where = named if named in titles else "Several documents"
            yield f"{ADDED}{where}): {row[1]}. {row[2]}"
