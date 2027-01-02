"""Fixed checks on the brief and on the requirements document (PRD)."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Collection, Iterable, Iterator
from pathlib import Path

import yaml

from factory import creating, product
from factory.checks import CheckInput, Finding
from factory.documents import (
    ACCEPTS,
    ANSWERS,
    ATTACHED,
    PRD,
    REQUEST,
    SPOKEN,
    WRITTEN,
    Requirement,
    assumptions,
    is_linked_page,
    own_words,
    part,
    questions_named,
    quotes,
    readable,
    requirements,
    said,
    table_rows,
    targets,
    was_replaced,
)
from factory.notes import ASSUMPTION, TARGET
from factory.standard import (
    IN_A_RUN,
    KIND,
    POINTS,
    Standard,
    assumed,
    brief_problems,
    built_in,
    prd_problems,
    read_standard,
    share_of,
)

BRIEF = "02-brief.md"
SOURCES, INTAKE = "00-sources.md", "01-intake.yaml"
# The approved plan of the whole product says things about size too.
PLAN = "product-plan.md"
BRIEF_WORDS = 600
# What must be settled for every new product, and the brief's list of it.
TOPICS = (
    "Users",
    "Busiest hour",
    "Growth",
    "Speed",
    "Downtime",
    "Personal data",
    "Kept for",
    "Laws",
    "Devices and browsers",
)
WITH_A_NUMBER = TOPICS[:5]
SETTLED = "Size and rules"
# These grow with the questions, and there may be as many as are needed.
NOT_COUNTED = ("Questions", SETTLED, "Decisions", KIND, POINTS)
NOT_NEEDED = re.compile(r"(?:doesn['\u2019]t|does not) apply\W+\w+", re.IGNORECASE)
PRD_PARTS = ("Goal", "Users", "Requirements", "Out of scope", "Later")
SCREEN = re.compile(r"^- Screen: (?:yes|no)\b", re.MULTILINE)
# The request of a planned module lists what a person tries at the end.
DONE_WHEN = re.compile(r"^Done when:\s*$", re.MULTILINE)
GIVEN_WHEN_THEN = re.compile(r"Given\b.+\bwhen\b.+\bthen\b.+", re.IGNORECASE)
# These words mean something else to every reader, unless a number says how much.
VAGUE = re.compile(
    r"\b(?:fast(?:er)?|quick(?:ly)?|slow(?:ly)?(?! (?:connection|network|internet))"
    r"|(?<!as )soon|shortly|eas(?:y|ily)|simpl[ey]|user-friendly|intuitive(?:ly)?"
    r"|seamless(?:ly)?|robust|scalable|efficient(?:ly)?|appropriate(?:ly)?"
    r"|reasonable|several|(?<!how )(?<!as )many|etc|and so on|if necessary|as needed"
    r"|in real time)\b",
    re.IGNORECASE,
)


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Product Analyst hands over."""
    apps = _apps(given)
    match given.answer["status"]:
        case "needs_answer":
            questions = len(given.answer.get("questions") or [])
            return _fixes(
                [
                    *_brief(given.files, questions),
                    *_topics(given.files, questions),
                    *_asked(given.files, questions, apps),
                ]
            )
        case "done":
            problems = _fixes(
                [
                    *_brief(given.files, 0),
                    *_prd(given.files, apps),
                    *_targets(given.files),
                    *_settled(given.files, apps),
                    *_every_source(given.files),
                ]
            )
            return problems or _notes(given.files, apps)
    return []


def _apps(given: CheckInput) -> tuple[str, ...]:
    """The names that the title of a module's request can begin with.

    The apps that the factory knows, and the new one that this request asks for.
    """
    request = given.files / REQUEST
    text = request.read_text(encoding="utf-8") if request.is_file() else ""
    wanted = creating.in_request(text)
    names = [app.name for app in given.apps]
    return (*names, *([wanted.name] if wanted else []))


def _fixes(problems: Iterable[str]) -> list[Finding]:
    return [Finding("fix", problem) for problem in problems]


def _every_source(folder: Path) -> Iterator[str]:
    """Nothing that came with the request may get lost without a word."""
    listed = folder / SOURCES
    if not listed.is_file() or not (folder / PRD).is_file():
        return
    numbers = re.findall(
        r"^- (S\d+):", listed.read_text(encoding="utf-8"), re.MULTILINE
    )
    text = (folder / PRD).read_text(encoding="utf-8")
    for number in numbers:
        if not re.search(rf"\b{number}\b", text):
            yield (
                f"{PRD} doesn't mention [{number}] from {SOURCES}. Build on it, or "
                'list it under "Out of scope" and say why.'
            )


def _notes(folder: Path, apps: Collection[str] = ()) -> list[Finding]:
    """The targets, and everything that nobody said, for a person to check."""
    prd = (folder / PRD).read_text(encoding="utf-8")
    goals = [
        f"{TARGET}{row.topic}: {row.target} (measured: {row.measured})"
        + (" Assumed: nobody said this." if row.assumed else "")
        for row in targets(prd)
    ]
    standard = _list(folder, apps)
    about_the_list = assumed(standard, prd) if standard else []
    open_rules = [f"{ASSUMPTION}{line}" for line in assumptions(prd) + about_the_list]
    open_rules += [
        f"{ASSUMPTION}{item.name}, {item.title}: {rule}"
        for item in requirements(prd)
        for rule in item.suggested
    ]
    return [Finding("note", text) for text in goals + open_rules]


def _is_new(folder: Path) -> bool:
    """Whether this run makes a new product."""
    path = folder / INTAKE
    if _approved(folder):
        # A milestone goes on with a product whose kind and topics are settled.
        return False
    form = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else None
    return isinstance(form, dict) and form.get("type") == "new_product"


def _approved(folder: Path) -> dict[str, str]:
    """The requirements of the whole product with their titles, if this run builds
    one milestone of it. A person approved them already."""
    whole = folder / product.GIVEN / PRD
    if not (folder / product.MILESTONE).is_file() or not whole.is_file():
        return {}
    return {one.name: one.title for one in requirements(whole.read_text("utf-8"))}


def _milestone(folder: Path, text: str, found: list[Requirement]) -> Iterator[str]:
    """A milestone writes its own requirements, with the product's numbers, and says
    what it changed."""
    approved = _approved(folder)
    if not approved:
        return
    mine = {one.name: one.title for one in found}
    for name in product.asked(folder):
        if name not in mine:
            yield (
                f"{name} is a requirement of this milestone, and {PRD} doesn't have "
                f"it. Copy it from {product.GIVEN}/{PRD} with its number and title."
            )
        elif name in approved and mine[name] != approved[name]:
            yield (
                f'{name} is called "{approved[name]}" in the product, not '
                f'"{mine[name]}". Keep the number and the title.'
            )
    theirs = set(approved) - set(product.asked(folder))
    for name in sorted(theirs & set(mine), key=lambda one: int(one[4:])):
        yield f"{name} belongs to another milestone. Leave it out of {PRD}."
    changed = part(text, product.CHANGED)
    if changed is None or not changed.strip():
        yield (
            f'{PRD} needs a part "## {product.CHANGED}": each requirement that is new '
            'or means something else for the person, or "Nothing."'
        )
        return
    for name in sorted(set(mine) - set(approved)):
        if name not in changed:
            yield f'{name} is new. List it under "## {product.CHANGED}".'
    yield from _kept(folder, found, changed)


def _kept(folder: Path, found: list[Requirement], changed: str) -> Iterator[str]:
    """What a person approved stays word for word, or they hear that it doesn't."""
    given = readable((folder / product.GIVEN / PRD).read_text("utf-8"))
    before = {one.name: one.body for one in requirements(given)}
    known = {one.upper() for one in product.others(folder)}
    for item in found:
        mine = " ".join(item.body.split())
        approved = before.get(item.name, "").split("\n")
        lines = (" ".join(line.split()) for line in approved)
        gone = [line for line in lines if line not in mine]
        proof = [line for line in gone if line.startswith(("- Source:", "- Standard:"))]
        for line in proof:
            yield (
                f'{item.name}: keep this line as it is approved: "{line}". It may name '
                "a file that only the product's own run had."
            )
        listed = re.search(rf"\b{item.name}\b", changed)
        other = [line for line in gone if line not in proof]
        if other and not listed:
            yield (
                f"{item.name}: your version doesn't have these approved words: "
                f'"{other[0]}". Keep each approved line word for word, and add lines '
                "of your own. If it has to say something else, list it under "
                f'"## {product.CHANGED}".'
            )
        for what, later in item.not_yet:
            if later not in known:
                yield f"{item.name}: {later} isn't another milestone of this product."
            if not listed:
                yield (
                    f'{item.name} leaves something to {later}: "{what}". List it under '
                    f'"## {product.CHANGED}", so that the person knows.'
                )


def _list(folder: Path, apps: Collection[str] = ()) -> Standard | None:
    """What every product has, as this run got it at its start.

    Only a new product settles the whole list. An existing app gets nothing by itself.
    A module of a planned product settles the share that the approved plan gives to
    it, whether its app exists or not, and nothing if the plan gives it none.
    """
    if _approved(folder):
        # The product's requirements settled the list. A milestone adds nothing to it.
        return None
    path, share = folder / IN_A_RUN, share_of(folder, apps)
    wanted = _is_new(folder) if share is None else bool(share)
    return read_standard(path) if path.is_file() and wanted else None


def _asked(folder: Path, questions: int, apps: Collection[str] = ()) -> Iterator[str]:
    """For a new product, the person decides its kind and what hangs on it."""
    standard, path = _list(folder, apps), folder / BRIEF
    # Later questions are about the answers. What they leave open shows in the end.
    if standard is None or not path.is_file() or (folder / ANSWERS).is_file():
        return
    text = path.read_text(encoding="utf-8")
    share = share_of(folder, apps)
    yield from brief_problems(standard, text, questions, folder, BRIEF, share)


def _settled(folder: Path, apps: Collection[str] = ()) -> Iterator[str]:
    """For a new product, no point of the list is passed over without a word."""
    standard, path = _list(folder, apps), folder / PRD
    if standard is not None and path.is_file():
        text = path.read_text(encoding="utf-8")
        yield from prd_problems(standard, text, folder, share_of(folder, apps))


def _topics(folder: Path, questions: int) -> Iterator[str]:
    """For a new product, every topic is asked, or was said already."""
    # Later questions are about the answers, and the topics were settled before.
    if not _is_new(folder) or (folder / ANSWERS).is_file():
        return
    path = folder / BRIEF
    text = readable(path.read_text(encoding="utf-8")) if path.is_file() else ""
    rows = [row for row in table_rows(part(text, SETTLED) or "") if len(row) == 2]
    yield from _names([row[0] for row in rows], BRIEF, SETTLED)
    for topic, where in rows:
        if named := questions_named(where):
            for number in named:
                if not 1 <= number <= questions:
                    what = f"{BRIEF}: {topic} names question {number}"
                    yield f"{what}, which isn't there."
        else:
            other = 'or "Question 3". If both settle a part, use two rows'
            yield from _quoted(f"{BRIEF}: {topic}", where, folder, other)


def _names(found: list[str], document: str, heading: str) -> Iterator[str]:
    """Every topic is in the table, under its own name."""
    for topic in TOPICS:
        if topic not in found:
            yield f'{document} needs a row for "{topic}" under "## {heading}".'
    for topic in found:
        if topic not in TOPICS:
            yield f'{document}: "{topic}" isn\'t one of: {", ".join(TOPICS)}.'


def _quoted(what: str, where: str, folder: Path, other: str) -> Iterator[str]:
    """The person really said this. A suggestion that they accepted isn't enough."""
    found = quotes("Source", f"- Source: {where}")
    if not found:
        yield f'{what} needs a source like: 00-request.md, "exact words", {other}.'
        return
    name, words = found[0]
    path = folder / name
    attached = ATTACHED.fullmatch(name)
    known = SPOKEN.fullmatch(name) or attached or name == PLAN
    if not known or not path.is_file() or is_linked_page(path):
        yield f"{what}: {name} isn't a file in which the person says this."
        return
    if attached and path.suffix not in WRITTEN:
        return
    text = path.read_text(encoding="utf-8")
    if name == ANSWERS:
        if not said(words, own_words(text)) or ACCEPTS.fullmatch(words.strip(" .")):
            yield (
                f"{what}: \"{words}\" isn't in the person's own answer. If your "
                f"suggestion counts, write {other}."
            )
    elif not said(words, text):
        yield f'{what}: "{words}" isn\'t in {name}. Copy the words exactly.'


def _targets(folder: Path) -> Iterator[str]:
    """For a new product, every topic has a target, and nothing is assumed silently."""
    path = folder / PRD
    if not _is_new(folder) or not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    rows = targets(text)
    if len(rows) != len(list(table_rows(part(readable(text), "Targets") or ""))):
        yield f'{PRD}: every row under "## Targets" needs exactly four cells.'
    yield from _names([row.topic for row in rows], PRD, "Targets")
    if not part(text, "Assumptions"):
        yield f'{PRD} needs text under "## Assumptions", such as "None".'
    listed = assumptions(text)
    for row in rows:
        what = f'{PRD}: the target "{row.topic}"'
        if not row.target or not row.measured:
            yield f"{what} needs a target, and how it is measured."
        needed = not NOT_NEEDED.match(row.target)
        if needed and not re.search(r"\d", row.target):
            vague = VAGUE.search(row.target)
            if row.topic in WITH_A_NUMBER or vague:
                yield (
                    f"{what} needs a number in digits, or: Doesn't apply, and the "
                    "reason."
                )
        if not row.assumed:
            yield from _quoted(what, row.source, folder, 'or "Assumed"')
            continue
        if not (folder / ANSWERS).is_file():
            yield f"{what} is assumed, but you never asked. Ask before you assume."
        if not any(line.startswith(f"{row.topic}:") for line in listed):
            yield f'{what} is assumed, so "## Assumptions" needs "- {row.topic}: ...".'


def _brief(folder: Path, questions: int) -> Iterator[str]:
    path = folder / BRIEF
    if not path.is_file():
        yield f"{BRIEF} is missing."
        return
    text = path.read_text(encoding="utf-8")
    counted = text
    for name in NOT_COUNTED:
        counted = counted.replace(part(text, name) or "", "")
    words = len(counted.split())
    if words > BRIEF_WORDS:
        yield (
            f"{BRIEF} has {words} words. It must fit on one page: {BRIEF_WORDS}. "
            f"These parts don't count: {', '.join(NOT_COUNTED)}."
        )
    if part(text, "Goal") is None:
        yield f'{BRIEF} has no "## Goal".'
    written = len(re.findall(r"^\d+\. ", part(text, "Questions") or "", re.MULTILINE))
    if not questions:
        if written:
            yield f"Your step is done, so {BRIEF} can't have open questions."
        if (folder / ANSWERS).is_file() and not part(text, "Decisions"):
            yield f'{BRIEF} needs the answers under "## Decisions".'
    elif written != questions:
        yield (
            f"{BRIEF} lists {written} questions, and your form lists {questions}. "
            "Both must have the same ones."
        )


def _prd(folder: Path, apps: Collection[str] = ()) -> Iterator[str]:
    path = folder / PRD
    if not path.is_file():
        yield f"{PRD} is missing."
        return
    text = readable(path.read_text(encoding="utf-8"))
    for name in PRD_PARTS:
        if not part(text, name):
            yield f'{PRD} needs text under "## {name}".'
    request = folder / "00-request.md"
    asked = request.read_text(encoding="utf-8") if request.is_file() else ""
    if DONE_WHEN.search(asked) and not part(text, "Done when"):
        yield f'{PRD} needs the request\'s "Done when" lines under "## Done when".'
    found = requirements(text)
    for name, count in Counter(item.name for item in found).items():
        if count > 1:
            yield f"{name} is used {count} times. Every requirement needs its own ID."
    standard = _list(folder, apps)
    # What every product has needs no person who asked for it.
    own = built_in(standard, text) if standard else set()
    approved = _approved(folder)
    yield from _milestone(folder, text, found)
    for item in found:
        # What a person approved for the product needs no source a second time.
        yield from _requirement(item, folder, item.name in own, item.name in approved)


def _requirement(
    item: Requirement, folder: Path, built_in: bool, approved: bool = False
) -> Iterator[str]:
    if not approved:
        yield from _sources(item, folder, built_in)
    if not SCREEN.search(item.body):
        yield f'{item.name} needs a line "- Screen: yes" or "- Screen: no".'
    if len(item.checks) < 2:
        yield f"{item.name} needs at least two checks, such as {item.name}.a."
    for owner, letter, text in item.checks:
        if owner != item.name:
            yield f"{owner}.{letter} stands under {item.name}."
        if not GIVEN_WHEN_THEN.search(text):
            yield f"{owner}.{letter} must say: Given ..., when ..., then ..."
    for line in _wording(item):
        vague = VAGUE.search(line)
        # The digits in an ID, such as REQ-2.b, don't say how much.
        if vague and not re.search(r"\d", re.sub(r"REQ-\d+", "", line)):
            yield f'{item.name} says "{vague[0]}". Say how much, with a number.'


def _wording(item: Requirement) -> Iterator[str]:
    """The requirement and its checks. What a person said may stay vague."""
    for line in item.body.splitlines():
        marks = ("- Source:", "- Screen:", "- Standard:")
        if line.strip() and not line.startswith(marks):
            yield line


def _sources(item: Requirement, folder: Path, built_in: bool) -> Iterator[str]:
    if not item.sources and not built_in:
        yield f'{item.name} needs a line like: - Source: 00-request.md, "exact words"'
    for name, words in item.sources:
        attached = ATTACHED.fullmatch(name)
        if not (attached or SPOKEN.fullmatch(name)) or not (folder / name).is_file():
            yield f"{item.name}: {name} isn't a file that a requirement can come from."
            continue
        if attached and (folder / name).suffix not in WRITTEN:
            # A picture or a PDF. The Spec Critic reads it and judges what it says.
            continue
        if is_linked_page(folder / name):
            yield (
                f"{item.name}: {name} is a linked page, not the person's wish. Ask "
                "about it, or put the idea under Later."
            )
            continue
        text = (folder / name).read_text(encoding="utf-8")
        if not said(words, text):
            yield f'{item.name}: "{words}" isn\'t in {name}. Copy the words exactly.'
        elif name == ANSWERS and was_replaced(words, text):
            yield (
                f'{item.name}: "{words}" is from your own suggestion, but the person '
                "answered that question in their own words. Take it out. Only if the "
                "team can't build without this rule, write it as: - Suggested: ..."
            )
