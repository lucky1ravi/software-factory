"""Fixed checks on a product plan: every part is there, and the order can be built."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import yaml

from factory.checks import CheckInput, Finding
from factory.documents import part

PLAN, MODULES = "15-product-plan.md", "15-modules.yaml"
# The plan approved before, and what was built since. The program gives both.
APPROVED, EARLIER_WORK = "product-plan.md", "earlier-work.md"
CHANGED = "Changed since the last plan"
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
    return [Finding("fix", text) for text in _problems(given.files)]


def score(right: Mapping[str, Any], answer: Mapping[str, Any]) -> dict[str, bool]:
    """A case is right when the planner did what was asked: plan, or ask."""
    return {"status": answer.get("status") == right.get("status", "done")}


def _problems(folder: Path) -> Iterator[str]:
    plan = folder / PLAN
    text = plan.read_text(encoding="utf-8") if plan.is_file() else ""
    for name in PARTS:
        if not part(text, name):
            yield f'{PLAN} needs text under "## {name}".'
    try:
        data = yaml.safe_load((folder / MODULES).read_text(encoding="utf-8"))
        modules = {one["id"]: one for one in data["modules"]}
    except (OSError, yaml.YAMLError, KeyError, TypeError) as error:
        yield f"{MODULES} can't be read: {error}"
        return
    if not modules or len(modules) != len(data["modules"]):
        yield f"{MODULES} needs at least one module, and each id once."
    yield from _built(folder, text, modules)
    for name, module in modules.items():
        yield from _module(name, module, modules)
        if not re.search(rf"\b{re.escape(str(name))}\b", part(text, "Scope") or ""):
            yield f'{PLAN} says nothing about {name} under "## Scope".'
    if modules and not any(one.get("release") == 1 for one in modules.values()):
        yield "No module is in release 1."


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


def _module(name: str, module: Module, all_of: Mapping[str, Module]) -> Iterator[str]:
    release = module.get("release")
    if not str(module.get("name", "")).strip():
        yield f"{name} has no name."
    if not isinstance(release, int) or release < 1:
        yield f"{name} needs a release, such as 1."
        return
    if module.get("size") not in ("S", "M"):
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
        elif (all_of[needed].get("release") or 0) > release:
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
