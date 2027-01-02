"""One set of documents for a product that is built in milestones.

The run that wrote the requirements of the whole product, its prototype and the
design of what all milestones share ends there. What it wrote becomes the product's
documents, kept beside its approved plan. A milestone's run is given them when it
starts: it builds on them and writes nothing a second time. When it is finished,
what it changed goes back into the product's documents. So there is one requirements
document, one prototype and one design, however many milestones there are.

Two milestones can be built at the same time. Requirements go back one by one, by
their numbers. A file goes back whole if no other milestone changed it meanwhile.
If one did, the product keeps that one, and this milestone's file is kept beside it
for the next run to join.
"""

from __future__ import annotations

import hashlib
import re
import shutil
from collections.abc import Iterator
from pathlib import Path

import yaml

from factory import creating, decisions, design_set, documents, milestones, papers
from factory.records import Records
from factory.state import RunState

# Where a milestone's run finds what it doesn't write itself.
GIVEN = "product"
PRD = "02-prd.md"
# Which milestone the run builds, and with which requirements.
MILESTONE = f"{GIVEN}/milestone.md"
# What the run was handed, so that the program sees what it changed.
TAKEN = f"{GIVEN}/taken.yaml"
# What two milestones changed at the same time, for the next run to join.
TO_JOIN = "to-join.md"
# What a milestone goes on with, in place: it adds to these and starts none anew.
GOES_ON = (
    "prototype/**/*",
    "04-prototype-notes.md",
    "05-*.md",
    "adr/*.md",
    "06-threat-model.md",
    "documents/*.md",
    "documents/pictures/*.png",
)
# What finished milestones left to later ones, kept with the product's documents.
LEFT = "left.yaml"
# What the documents ask a person to decide, as it was when the run got them.
ASKED = f"{GIVEN}/decisions.yaml"
ADDITIONS = "05-additions.md"
# What the documents promised when the run got them, to see which lines it adds.
BEFORE = f"{GIVEN}/before/{ADDITIONS}"
# A milestone's requirements document says here what it changed for the product.
CHANGED = "Changed for the product"
LISTED = "Requirements of this milestone"
OTHERS = "The other milestones, which this run doesn't build"
_BLOCK = re.compile(r"^### (REQ-\d+): .*?(?=^### REQ-\d+: |^## |\Z)", re.M | re.S)
_ASKED = re.compile(r"^- (REQ-\d+)\b", re.MULTILINE)


def store(records: Records, app: str) -> Path:
    """Where the product's documents are kept, beside its approved plan."""
    return records.memory(app).with_suffix("")


def ended(records: Records, state: RunState, folder: Path) -> list[str]:
    """A run is finished: keep what it wrote for the product. Says what it did."""
    text = folder / "00-request.md"
    wanted = creating.in_request(text.read_text("utf-8")) if text.is_file() else None
    app = state.app or (wanted.name if wanted else None)
    if not app:
        return []
    if milestones.only_planned(state, folder):
        keep(records, app, folder)
        _keep_versions(records, app, state, "", folder)
        return [f"its documents are now the documents of {app}"]
    mine = milestones.module_of(state, folder)
    if mine and (store(records, app) / PRD).is_file():
        said = give_back(records, app, mine[1], folder)
        _keep_versions(records, app, state, mine[1], folder)
        return said
    return []


def number(folder: Path) -> str:
    """The milestone that this run builds, such as M2. Empty if it isn't one."""
    about = folder / MILESTONE
    return milestones.number_in(about.read_text("utf-8")) if about.is_file() else ""


def _keep_versions(
    records: Records, app: str, state: RunState, mine: str, folder: Path
) -> None:
    """The versions of the product's documents go on with what this run did to them."""
    if not (folder / papers.files()[0]).is_file():
        return
    kept = store(records, app) / design_set.VERSIONS
    before = kept.read_text("utf-8") if kept.is_file() else ""
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(design_set.versions_after(state, mine, before), encoding="utf-8")


def keep(records: Records, app: str, folder: Path) -> None:
    """The product's run ended: what it wrote is what the product has."""
    kept = store(records, app)
    for path in (folder / PRD, *_files(folder)):
        if path.is_file():
            _copy(path, kept / path.relative_to(folder))


def give(records: Records, app: str, number: str, folder: Path) -> bool:
    """Hand a milestone's run the product's documents. False if there are none.

    A file that the run hasn't changed since it got it is brought up to date, so a
    run that waited for another milestone goes on with what that one left.
    """
    kept = store(records, app)
    if not (kept / PRD).is_file():
        return False
    whole = (kept / PRD).read_text("utf-8")
    (folder / GIVEN).mkdir(parents=True, exist_ok=True)
    (folder / GIVEN / PRD).write_text(whole, encoding="utf-8")
    (folder / MILESTONE).write_text(
        _about(records, app, number, whole), encoding="utf-8"
    )
    waiting = kept / TO_JOIN
    if waiting.is_file():
        _copy(waiting, folder / GIVEN / TO_JOIN)
    taken = _taken(folder)
    for path in _files(kept):
        name = path.relative_to(kept).as_posix()
        mine = folder / name
        if not mine.is_file() or _sha(mine) == taken.get(name):
            _copy(path, mine)
            taken[name] = _sha(path)
    (folder / TAKEN).write_text(yaml.safe_dump(taken), encoding="utf-8")
    if (kept / ADDITIONS).is_file():
        _copy(kept / ADDITIONS, folder / BEFORE)
    if (kept / design_set.VERSIONS).is_file():
        _copy(kept / design_set.VERSIONS, folder / design_set.VERSIONS)
    (folder / ASKED).write_text(
        yaml.safe_dump(sorted(decisions.numbers_in(kept))), encoding="utf-8"
    )
    return True


def give_back(records: Records, app: str, number: str, folder: Path) -> list[str]:
    """Put what a finished milestone changed into the product's documents."""
    kept = store(records, app)
    said: list[str] = []
    own = folder / PRD
    if own.is_file():
        old = (kept / PRD).read_text("utf-8")
        new = joined(old, own.read_text("utf-8"))
        if new != old:
            (kept / PRD).write_text(new, encoding="utf-8")
            said.append(f"the requirements of {app} now have what {number} changed")
            _own(milestones.kept(records, app), number, _names(new) - _names(old))
        said += _leave(kept / LEFT, number, own.read_text("utf-8"))
    taken = _taken(folder)
    joined_now = _joined(kept, folder)
    if joined_now:
        said.append(f"{number} joined {len(joined_now)} files that two had changed")
    both: list[str] = []
    for path in _files(folder):
        name = path.relative_to(folder).as_posix()
        if name in joined_now:
            continue
        now, before = _sha(path), taken.get(name)
        theirs = kept / name
        if now == before or (theirs.is_file() and _sha(theirs) == now):
            continue
        if not theirs.is_file() or _sha(theirs) == before:
            _copy(path, theirs)
            said.append(f"{name} of {app} is as {number} left it")
            continue
        # Another milestone changed it meanwhile. Nothing is lost, and nothing is
        # joined by a program that can't read it.
        beside = theirs.with_name(f"{theirs.stem}.{number}{theirs.suffix}")
        _copy(path, beside)
        both.append(f"- `{name}`: as {number} left it, it is `{beside.name}`.")
    if both:
        waiting = kept / TO_JOIN
        head = (
            "# To join\n\nTwo milestones changed these at the same time. The "
            "product has one of the two. Join the other into it, then say so.\n"
        )
        text = waiting.read_text("utf-8") if waiting.is_file() else head
        waiting.write_text(text + "\n" + "\n".join(both) + "\n", encoding="utf-8")
        said.append(f"{len(both)} files were changed by two milestones, see {TO_JOIN}")
    return said


def _names(prd: str) -> set[str]:
    return {one.name for one in documents.requirements(prd)}


def _own(plan: Path, mine: str, new: set[str]) -> None:
    """Put a milestone's new requirements on its list in the product's plan.

    A person approved them at its Gate 1. Without this they'd belong to no milestone.
    """
    if not new or not plan.is_file():
        return
    listed = yaml.safe_load(plan.read_text("utf-8"))
    for one in listed["modules"]:
        if str(one["id"]).upper() == mine:
            had = one.get("requirements") or []
            one["requirements"] = [*had, *sorted(new - set(had))]
    text = yaml.safe_dump(listed, sort_keys=False, allow_unicode=True)
    plan.write_text(text, encoding="utf-8")


def _leave(path: Path, mine: str, prd: str) -> list[str]:
    """Hand on what this milestone could not build yet to the one that will."""
    left = [
        {"to": later, "from": mine, "what": f"{one.name}: {what}"}
        for one in documents.requirements(prd)
        for what, later in one.not_yet
    ]
    if not left:
        return []
    before = yaml.safe_load(path.read_text("utf-8")) if path.is_file() else []
    path.write_text(
        yaml.safe_dump(
            [*before, *(one for one in left if one not in before)],
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return [f"{mine} left {len(left)} things to later milestones"]


_BESIDE = re.compile(r"^- `([^`]+)`: as \S+ left it, it is `([^`]+)`\.$", re.MULTILINE)


def _joined(kept: Path, folder: Path) -> set[str]:
    """Clear what this run was told to join, and did: it changed the product's file.

    The other milestone's file beside it is then no longer needed. Gives the names of
    the files beside, which never go back into the product.
    """
    told = folder / GIVEN / TO_JOIN
    if not told.is_file():
        return set()
    taken, beside, done = _taken(folder), set(), []
    for name, other in _BESIDE.findall(told.read_text("utf-8")):
        at = (Path(name).parent / other).as_posix()
        beside.add(at)
        mine = folder / name
        if mine.is_file() and _sha(mine) != taken.get(name):
            done.append(f"- `{name}`: as")
            (kept / at).unlink(missing_ok=True)
    waiting = kept / TO_JOIN
    if done and waiting.is_file():
        lines = waiting.read_text("utf-8").split("\n")
        left = [line for line in lines if not line.startswith(tuple(done))]
        if any(line.startswith("- `") for line in left):
            waiting.write_text("\n".join(left), encoding="utf-8")
        else:
            waiting.unlink()
    return beside


def joined(whole: str, part: str) -> str:
    """The product's requirements with a milestone's requirements put in.

    A requirement with a known number takes the place of the old one. A new one
    comes after the last. What the milestone leaves to a later one is no matter of the
    product: there it is asked for as before.
    """
    mine = {
        found[1]: documents.NOT_YET.sub("", found[0]).rstrip() + "\n\n"
        for found in _BLOCK.finditer(part)
    }
    if not mine:
        return whole
    last = 0

    def put(found: re.Match[str]) -> str:
        return mine.pop(found[1], found[0])

    text = _BLOCK.sub(put, whole)
    for found in _BLOCK.finditer(text):
        last = found.end()
    if mine and last:
        text = text[:last] + "".join(mine.values()) + text[last:]
    return text


def whole(folder: Path) -> str:
    """The requirements of the whole product, as this run knows them.

    The prototype and the design show the whole product, so they are compared with
    this. In a run that is no milestone, it is the run's own document.
    """
    own, given = papers.read(folder / PRD), papers.read(folder / GIVEN / PRD)
    return joined(given, own) if given and number(folder) else own


def asked(folder: Path) -> list[str]:
    """The requirements that this milestone's run writes. Empty if it isn't one."""
    about = folder / MILESTONE
    if not about.is_file():
        return []
    text = about.read_text("utf-8").split(f"## {LISTED}", 1)[-1].split("\n## ", 1)[0]
    return _ASKED.findall(text)


def others(folder: Path) -> list[str]:
    """The milestones that this run doesn't build."""
    about = papers.read(folder / MILESTONE).split(f"## {OTHERS}", 1)
    return re.findall(r"^- (M\d+):", about[1], re.MULTILINE) if len(about) > 1 else []


def _about(records: Records, app: str, number: str, whole: str) -> str:
    """Which milestone this run builds, in words for the agents."""
    titles = {
        found[1]: found[0].split("\n", 1)[0][4:] for found in _BLOCK.finditer(whole)
    }
    try:
        listed = yaml.safe_load(milestones.kept(records, app).read_text("utf-8"))
        modules = {str(one["id"]).upper(): one for one in listed["modules"]}
    except (OSError, yaml.YAMLError, KeyError, TypeError):
        modules = {}
    mine = modules.get(number, {})
    lines = [
        f"# This run builds milestone {number} of {app}",
        "",
        f"{app} is built in {len(modules) or 'several'} milestones. Its requirements, "
        "its prototype and the design of what all milestones share are approved. "
        f"They are the product's documents: `{GIVEN}/{PRD}` has all requirements, and "
        "the prototype, the design and the documents about it are in this run's folder "
        "for you to go on with. "
        "This run builds one milestone. It adds to these documents what it learns, "
        "and writes none of them a second time.",
        "",
        f"## {LISTED}",
        "",
    ]
    lines += [f"- {titles.get(one, one)}" for one in mine.get("requirements") or []]
    needs = [str(one) for one in mine.get("depends_on") or []]
    lines += ["", "## It builds on", ""]
    lines += [f"- {one}: {modules.get(one, {}).get('name', '')}" for one in needs]
    if not needs:
        lines.append("Nothing. It is the first.")
    if done := mine.get("done_when"):
        lines += ["", "## Done when", "", *(f"- {one}" for one in done)]
    path = store(records, app) / LEFT
    left = yaml.safe_load(path.read_text("utf-8")) if path.is_file() else []
    if waits := [
        f"- {one['what']} (from {one['from']})" for one in left if one["to"] == number
    ]:
        lines += ["", "## Left to this milestone by the ones before", "", *waits]
    others = [
        f"- {name}: {one.get('name', '')} "
        f"({', '.join(str(r) for r in one.get('requirements') or [])})"
        for name, one in modules.items()
        if name != number
    ]
    if others:
        lines += ["", f"## {OTHERS}", ""]
        lines += others
    return "\n".join(lines) + "\n"


def _files(folder: Path) -> Iterator[Path]:
    for pattern in GOES_ON:
        for path in sorted(folder.glob(pattern)):
            if path.is_file() and not path.is_symlink():
                yield path


def _taken(folder: Path) -> dict[str, str]:
    try:
        found = yaml.safe_load((folder / TAKEN).read_text("utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return dict(found) if isinstance(found, dict) else {}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _copy(path: Path, to: Path) -> None:
    to.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, to)


def nothing_new(_state: RunState, folder: Path, gate: str) -> str:
    """Why a milestone's gate needs no person: nothing is there that they haven't
    approved. Empty if they have to look.

    The person approved the product's requirements, its prototype and its design.
    A milestone asks again only for what it adds or changes.
    """
    if not (folder / MILESTONE).is_file():
        return ""
    taken = _taken(folder)
    if gate == milestones.APPROVED_AT:
        own = folder / PRD
        changed = _part(own, CHANGED)
        if not _says_nothing(changed):
            return ""
        screens = [
            p for p in _files(folder) if p.relative_to(folder).parts[0] == "prototype"
        ]
        if any(taken.get(p.relative_to(folder).as_posix()) != _sha(p) for p in screens):
            return ""
        return "the requirements and the prototype are as you approved them"
    if gate == milestones.DESIGNED_AT:
        try:
            form = yaml.safe_load((folder / "01-intake.yaml").read_text("utf-8"))
            touches = list(form.get("touches") or [])
        except (OSError, yaml.YAMLError, AttributeError):
            return ""
        # Sign-in, payments and personal data always go to the person.
        if touches or not _says_nothing(
            _part(folder / "05-architecture.md", "Changes")
        ):
            return ""
        if decisions.numbers_in(folder) - known_decisions(folder):
            return ""
        return "the design only adds to the one that you approved"
    return ""


def known_decisions(folder: Path) -> set[str]:
    """The numbers of the decisions that the product's documents had before this run."""
    return set(yaml.safe_load(papers.read(folder / ASKED)) or [])


def _part(path: Path, name: str) -> str | None:
    if not path.is_file():
        return None
    found = re.search(
        rf"^## {re.escape(name)}[ \t]*\n(.*?)(?=^## |\Z)",
        path.read_text("utf-8"),
        re.M | re.S,
    )
    return found[1].strip() if found else None


def _says_nothing(text: str | None) -> bool:
    return text is not None and text.casefold().startswith(
        ("nothing.", "nothing changed")
    )
