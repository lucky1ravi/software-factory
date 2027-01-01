"""Fixed checks on a product plan: every part is there, and the order can be built.

A plan whose run has the list of what every product has also settles that list: every
point that counts gets one home. `factory.standard` reads how.

A plan that cuts written requirements into milestones gives every requirement one home
too, and adds or drops none.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import yaml

from factory.checks import CheckInput, Finding
from factory.documents import PRD, part, requirements
from factory.milestones import CUT_SIZE
from factory.notes import ASSUMPTION
from factory.standard import (
    IN_A_RUN,
    Standard,
    assumed,
    homes,
    plan_problems,
    read_standard,
)

PLAN, MODULES = "15-product-plan.md", "15-modules.yaml"
# The plan approved before, and what was built since. The program gives both.
APPROVED, EARLIER_WORK = "product-plan.md", "earlier-work.md"
CHANGED = "Changed since the last plan"
# In a cut of written requirements: the part that lists the milestones, and the reason
# for a number of milestones that the product's size doesn't give.
CUT_PART, OUTSIDE = "Milestones", "why_this_many"
# The heading of a finished module's work begins with its title, which has its number.
BUILT = re.compile(r"^## .*?\b(M\d+):", re.MULTILINE)
PARTS = (
    "Goal",
    "Who uses it",
    "Releases",
    "Scope",
    "Terms",
    "Data",
    "Roles and rights",
    "Decisions",
    "Left out",
    "Open questions",
)
# A request shorter than this can't say who needs what, and why.
SHORTEST_REQUEST = 40
# What a person reads before a module is started.
SCOPE = ("in", "out", "done_when")
Module = Mapping[str, Any]


def check(given: CheckInput) -> list[Finding]:
    """Find problems in what the Product Planner hands over."""
    if given.answer["status"] != "done":
        return []
    problems = [Finding("fix", text) for text in _problems(given.files)]
    return problems or _notes(given.files)


def score(right: Mapping[str, Any], answer: Mapping[str, Any]) -> dict[str, bool]:
    """A case is right when the planner did what was asked: plan, or ask."""
    return {"status": answer.get("status") == right.get("status", "done")}


def _list(folder: Path) -> Standard | None:
    """What every product has, if this run got the list. A plan from before has none."""
    path = folder / IN_A_RUN
    written = folder / PRD
    # Written requirements settle the list themselves. Where they didn't, a cut adds
    # nothing from it: the requirements are what the person agreed to.
    if written.is_file() and not part(written.read_text("utf-8"), "Standard"):
        return None
    standard = read_standard(path) if path.is_file() else None
    return standard if standard and standard.points else None


def _notes(folder: Path) -> list[Finding]:
    """What the plan takes for granted, for a person to read before they approve."""
    notes: list[str] = []
    standard, plan = _list(folder), folder / PLAN
    if standard is not None and plan.is_file():
        notes += assumed(standard, plan.read_text(encoding="utf-8"))
    try:
        data = yaml.safe_load((folder / MODULES).read_text(encoding="utf-8"))
        why = str(data.get(OUTSIDE) or "").strip()
        count = len(data["modules"])
    except (OSError, yaml.YAMLError, KeyError, TypeError, AttributeError):
        why, count = "", 0
    least, most = _bounds(folder)
    if why and not least <= count <= most:
        notes.append(
            f"The plan has {count} milestones, where a product of this size gets "
            f"{least} to {most}: {why}"
        )
    return [Finding("note", f"{ASSUMPTION}{line}") for line in notes]


def _problems(folder: Path) -> Iterator[str]:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8") if plan.is_file() else ""
    standard = _list(folder)
    # A cut of written requirements has milestones, and each one is a release.
    cut = (folder / PRD).is_file()
    for name in PARTS:
        wanted = CUT_PART if cut and name == "Releases" else name
        if not part(text, wanted):
            yield f'{PLAN} needs text under "## {wanted}".'
    try:
        data = yaml.safe_load((folder / MODULES).read_text(encoding="utf-8"))
        modules = {one["id"]: one for one in data["modules"]}
    except (OSError, yaml.YAMLError, KeyError, TypeError) as error:
        yield f"{MODULES} can't be read: {error}"
        return
    # A look at an app that exists can find that it lacks nothing. Then the plan's
    # table gives no point to a module, and there is no module to plan.
    given = homes(text) if standard else None
    complete = bool(given) and not any((given or {}).values())
    if not (modules or complete) or len(modules) != len(data["modules"]):
        yield f"{MODULES} needs at least one module, and each id once."
    yield from _built(folder, text, modules)
    for name, module in modules.items():
        yield from _module(name, module, modules, cut)
        if not re.search(rf"\b{re.escape(str(name))}\b", part(text, "Scope") or ""):
            yield f'{PLAN} says nothing about {name} under "## Scope".'
    first = any(one.get("release") == 1 for one in modules.values())
    if modules and not cut and not first:
        yield "No module is in release 1."
    if standard:
        yield from plan_problems(standard, text, modules, folder, PLAN, MODULES)
    if (folder / PRD).is_file():
        written = requirements((folder / PRD).read_text(encoding="utf-8"))
        yield from _homes([one.name for one in written], modules)
        yield from _count(folder, data, len(modules))
        if modules and not any(not one.get("depends_on") for one in modules.values()):
            yield "Every module depends on another one, so none can be built first."


def _count(folder: Path, data: Mapping[str, Any], count: int) -> Iterator[str]:
    """The size of the product says how many milestones it gets."""
    least, most = _bounds(folder)
    if least <= count <= most or str(data.get(OUTSIDE) or "").strip():
        return
    yield (
        f"A product of this size is cut into {least} to {most} milestones, and "
        f"this plan has {count}. A milestone is a part that is released, and not "
        "a feature: join or split, so that each is a whole piece of work for "
        f'somebody. If this product really needs {count}, say why under "{OUTSIDE}" '
        f"at the top of {MODULES}. The person reads that reason."
    )


def _bounds(folder: Path) -> tuple[int, int]:
    """The least and the most milestones, if the program said how many."""
    try:
        size = yaml.safe_load((folder / CUT_SIZE).read_text(encoding="utf-8"))
        return int(size["least"]), int(size["most"])
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValueError):
        return 1, 10_000


def _homes(written: Sequence[str], modules: Mapping[str, Module]) -> Iterator[str]:
    """Every written requirement is built by exactly one milestone."""
    homes: dict[str, list[str]] = {}
    for name, module in modules.items():
        listed = module.get("requirements")
        if not isinstance(listed, list) or not listed:
            yield f'{name} needs a list under "requirements", such as [REQ-1].'
            continue
        for one in dict.fromkeys(str(item) for item in listed):
            homes.setdefault(one, []).append(str(name))
    unknown = [one for one in homes if one not in written]
    if unknown:
        yield (
            f"{MODULES} names requirements that {PRD} doesn't have: "
            f"{_some(unknown)}. Add none and rename none."
        )
    missing = [one for one in written if one not in homes]
    if missing:
        yield (
            f"No module builds {_some(missing)}. Every requirement of {PRD} "
            "belongs to one module."
        )
    twice = [f"{one} ({' and '.join(at)})" for one, at in homes.items() if len(at) > 1]
    if twice:
        yield (
            f"More than one module builds {_some(twice)}. Give each requirement to "
            "the first module that needs it, and let the others depend on that one."
        )


def _some(names: Sequence[str], most: int = 12) -> str:
    """A list that stays readable when it is long."""
    more = len(names) - most
    return ", ".join(names[:most]) + (f" and {more} more" if more > 0 else "")


def _built(folder: Path, plan: str, modules: Mapping[str, Module]) -> Iterator[str]:
    """A plan that is looked at again keeps what is built, and says what changed."""
    earlier = folder / EARLIER_WORK
    if not earlier.is_file() or not (folder / APPROVED).is_file():
        return
    if not part(plan, CHANGED):
        yield f'{PLAN} needs text under "## {CHANGED}".'
    for name in sorted(set(BUILT.findall(earlier.read_text(encoding="utf-8")))):
        if name not in modules:
            yield f"{name} is built already. Keep it in {MODULES} with its number."


def _module(
    name: str, module: Module, all_of: Mapping[str, Module], cut: bool = False
) -> Iterator[str]:
    # A milestone of a cut is its own release, and it may be a large piece of work.
    release = 1 if cut else module.get("release")
    if not str(module.get("name", "")).strip():
        yield f"{name} has no name."
    if not isinstance(release, int) or release < 1:
        yield f"{name} needs a release, such as 1."
        return
    if cut and module.get("size") not in ("S", "M", "L"):
        yield f"{name} must have size S, M or L."
    if not cut and module.get("size") not in ("S", "M"):
        yield f"{name} must have size S or M. Split a bigger one."
    if len(str(module.get("request", "")).strip()) < SHORTEST_REQUEST:
        yield f"{name} needs a request that can be understood on its own."
    for key in SCOPE:
        lines = module.get(key)
        if not isinstance(lines, list) or not any(str(one).strip() for one in lines):
            yield f'{name} needs a list under "{key}".'
    for needed in module.get("depends_on") or []:
        if needed not in all_of:
            yield f"{name} depends on {needed}, which isn't a module."
        elif not cut and (all_of[needed].get("release") or 0) > release:
            yield f"{name} depends on {needed}, which comes in a later release."
    if _circle(name, all_of):
        yield f"{name} depends on itself through other modules."


def _circle(start: str, all_of: Mapping[str, Module]) -> bool:
    seen: set[str] = set()
    ahead = list(all_of[start].get("depends_on") or [])
    while ahead:
        name = ahead.pop()
        if name == start:
            return True
        if name in all_of and name not in seen:
            seen.add(name)
            ahead += all_of[name].get("depends_on") or []
    return False
