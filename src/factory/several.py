"""One request for several apps: a shared contract first, then one app at a time.

The requirements, the design and the contract are one piece of work for all the apps,
and a person approves them together. Then each app gets its own tests, tasks, code,
release plan and documents, in the order in which the person named the apps. All of it
is in the run's folder, one folder for each app.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import replace
from typing import Any

from factory.config import App
from factory.documents import part, readable
from factory.routes import RouteStep, folder_of

# The question in the request form. Its answer names the apps, in the order of work.
QUESTION = "Which apps does it change?"
# The one agreement that every app is built to. The Architect writes it.
CONTRACT = "05-contract.md"
CONTRACT_PARTS = ("Apps", "Calls", "Old callers keep working", "Order of release")
MOST_APPS = 4
# Steps before this one are done once for all apps. It and the rest repeat for each.
FIRST_PER_APP = "test-designer"
# The documents are part of each app's last merge, so that no app is left without them.
HANDOVER, LAST_GATE = "handover-learning", "gate-4"

CALL = re.compile(r"^### +(\S.*?)\s*$", re.MULTILINE)
_EXAMPLE = re.compile(
    r"^[ \t]*```json[ \t]*\n(.*?)^[ \t]*```", re.MULTILINE | re.DOTALL
)
# The two halves of an example. Their own names aren't fields of the call.
_HALVES = ("request", "answer")
_ANSWER = re.compile(rf"^### {re.escape(QUESTION)}\n\n(.+)$", re.MULTILINE)


def asked(request: str) -> tuple[str, ...]:
    """The apps that a request names, in the person's order. Empty for one app."""
    found = _ANSWER.findall(request.replace("\r\n", "\n"))
    names = [name.strip() for name in found[-1].split(",")] if found else []
    unique = tuple(dict.fromkeys(name for name in names if name))
    return unique if len(unique) > 1 else ()


def problem_with(names: Sequence[str], apps: Sequence[App]) -> str:
    """Why these apps can't be changed in one run, or nothing."""
    known = {app.name: app for app in apps}
    if len(names) > MOST_APPS:
        return f"One run changes at most {MOST_APPS} apps."
    unknown = [name for name in names if name not in known]
    if unknown:
        return f"The settings don't know these apps: {', '.join(unknown)}."
    bare = [name for name in names if not (known[name].code and known[name].repo)]
    if bare:
        return f"The factory has no code settings for: {', '.join(bare)}."
    if len({folder_of(name) for name in names}) < len(names):
        return "Two of these apps have names that are too alike."
    return ""


def route(steps: Sequence[RouteStep], apps: Sequence[str]) -> list[RouteStep]:
    """The route of a run for several apps: shared steps, then the rest for each."""
    start = next(
        (i for i, step in enumerate(steps) if step.name == FIRST_PER_APP), len(steps)
    )
    shared, own = list(steps[:start]), list(steps[start:])
    handover = [step for step in own if step.name == HANDOVER]
    gate = next((i for i, step in enumerate(own) if step.name == LAST_GATE), None)
    if handover and gate is not None:
        own = [step for step in own if step.name != HANDOVER]
        own[gate:gate] = handover
    return shared + [_for_app(step, app) for app in apps for step in own]


def _for_app(step: RouteStep, app: str) -> RouteStep:
    return replace(step, app=app, steps=tuple(_for_app(s, app) for s in step.steps))


def joined_guides(apps: Sequence[App]) -> dict[str, str]:
    """What the shared steps know about the apps: each guide, app by app."""
    found: dict[str, list[str]] = {}
    for app in apps:
        for name, text in app.guides.items():
            found.setdefault(name, []).append(f"# App: {app.name}\n\n{text.strip()}\n")
    return {name: "\n".join(texts) for name, texts in found.items()}


def link_name(app: str) -> str:
    """The name apps know each other by: letters and digits, as a setting allows."""
    return re.sub(r"[^a-z0-9]", "", app.lower())


def calls(contract: str) -> tuple[str, ...]:
    """The names of the calls that a contract lists."""
    section = part(readable(contract), "Calls") or ""
    return tuple(name.strip("`") for name in CALL.findall(section))


def examples(contract: str) -> dict[str, list[Any]]:
    """Each call's name, and what its ```json blocks hold. A broken block is None."""
    section = part(contract, "Calls") or ""
    pieces = CALL.split(section)[1:]
    return {
        readable(name).strip(): [_read(text) for text in _EXAMPLE.findall(body)]
        for name, body in zip(pieces[::2], pieces[1::2], strict=True)
    }


def fields(found: Sequence[Any]) -> set[str]:
    """The names of the fields in a call's examples: what both sides must agree on."""
    names: set[str] = set()
    for value in found:
        if isinstance(value, Mapping) and set(value) & set(_HALVES):
            for half, inner in value.items():
                names.update(_keys(inner) if half in _HALVES else {half})
        else:
            names.update(_keys(value))
    return names


def _keys(value: Any) -> Iterator[str]:
    if isinstance(value, Mapping):
        for name, inner in value.items():
            yield str(name)
            yield from _keys(inner)
    elif isinstance(value, list):
        for inner in value:
            yield from _keys(inner)


def _read(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError:
        return None


def instructions(agent: str, apps: Sequence[str], app: str | None) -> list[str]:
    """What an agent has to know on top of its own instructions, for several apps."""
    if len(apps) < 2:
        return []
    listed = ", then ".join(apps)
    lines = [f"This request changes {len(apps)} apps together: {listed}."]
    names = ", ".join(f"{name} is `{link_name(name)}`" for name in apps)
    if agent in ("architect", "builder"):
        lines.append(
            f"In code and settings, one app knows another by this name: {names}."
        )
    if app is None:
        return lines + (_ARCHITECT if agent == "architect" else [_SHARED_REST])
    number = apps.index(app) + 1
    lines.append(
        f"They are built one at a time. You work only on {app} ({number} of "
        f"{len(apps)}). The folder app/ and the files about the code are {app}'s."
    )
    lines.append(
        f"{CONTRACT} is the approved agreement between the apps. Build and judge "
        f"{app}'s side of it exactly. If it can't be kept, don't change it: ask."
    )
    lines.append(
        "Requirements that another app meets are not part of this step. "
        "07-test-plan.md lists them under Not tested, with the app that meets them."
    )
    return lines + _PER_APP.get(agent, [])


_SHARED_REST = (
    "code-map.md has one part for each app. Say for each requirement and each part of "
    "your work which app it belongs to."
)
_ARCHITECT = [
    "code-map.md has one part for each app.",
    f"Besides your other files, write {CONTRACT}: the one agreement that every app is "
    "built to. Each app is built on its own, by someone who sees only this agreement "
    "about the others. Use exactly these headings:",
    "## Apps - one line for each app: what it offers to the others and what it uses.",
    "## Calls - one `### name` for each call, message or shared table that crosses "
    "from one app to another, such as `### POST /api/visits/{id}/rating`. Under it: "
    "who offers it, who uses it, who may call it, the request, the answer, the "
    "errors, and one example with real values in a ```json block, with the keys "
    "`request` and `answer`. Both apps are tested against that block.",
    "An HTTP call to an app that has `/api/apps/` (see its guide) goes under that "
    "path, with the sign-in that the app already has for it: a secret key, one for "
    "each calling app. Never design another one.",
    "Under each HTTP call, write the two lines `Offered by: <app>` and `Used by: "
    "<apps>`, with the apps' names as written above. A program reads them.",
    "## Old callers keep working - why each app still works while the others are old. "
    "The apps are released one at a time.",
    "## Order of release - the apps in the order named above, and why that is safe.",
]
_PER_APP = {
    "test-designer": [
        f"For every call in {CONTRACT} that this app offers or uses, write at least "
        "one test with the contract's own examples. Where this app uses a call of "
        "another app, stand in for that app in the test.",
        "Add `## Contract` to 07-test-plan.md: a table with the columns Call and Test, "
        "one row for every call of the contract. Call is the call's name as written "
        "there. Test is the name of a test that checks this app's side, or "
        "`Not this app`.",
        "Use each call's ```json example as it is written: your tests use every "
        "field name in it, spelled the same. The other app is tested against the "
        "same example, so this is what makes the two fit together.",
    ],
    "task-planner": ["Plan only the work in this app."],
    "release-engineer": [
        "Plan the release of this app only, and follow `Order of release` in "
        f"{CONTRACT}."
    ],
}
