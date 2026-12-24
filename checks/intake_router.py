"""Fixed checks on the intake form, and how its test cases are scored."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from factory.checks import CheckInput, Finding
from factory.messages import TOUCHES, TYPES

SURE_ENOUGH = 0.7
NEEDS_AN_APP = {"change", "migration", "small_fix"}
# A second look at small fixes, in case the agent missed what the work touches.
RISK_WORDS = {
    "login": r"log(?:s|ged|ging)?[\s-]?(?:in|out)|sign(?:s|ed|ing)?[\s-]?(?:in|out)"
    r"|passwords?|sessions?|permissions?|access rights?|roles?",
    "payments": r"pay(?:s|ments?|ing)?|paid|invoices?|refunds?|fees?|rent|billing"
    r"|charge[sd]?|deposits?|prices?",
    "personal_data": r"phone numbers?|e-?mail address(?:es)?|home address(?:es)?"
    r"|birth ?dates?|dates? of birth|passports?|aadhaar|personal data|patients?",
}


def check(given: CheckInput) -> list[Finding]:
    """Find problems in a filled-in intake form."""
    return [
        *_risk(given),
        *_app(given),
        *_consent(given),
        *_certainty(given),
    ]


def _risk(given: CheckInput) -> list[Finding]:
    form = given.answer
    if form["type"] != "small_fix":
        return []
    if form["touches"]:
        names = ", ".join(TOUCHES[item] for item in form["touches"])
        return [Finding("fix", f"Work that touches {names} can't be a small fix.")]
    if given.person_answered:
        return []
    request = (given.files / "00-request.md").read_text(encoding="utf-8")
    return [
        Finding(
            "fix",
            f'The request says "{found[0]}", so it may touch {TOUCHES[risk]}. '
            "Check `touches` and `type` again.",
        )
        for risk, words in RISK_WORDS.items()
        if (found := re.search(rf"\b(?:{words})\b", request, re.IGNORECASE))
    ]


def _app(given: CheckInput) -> list[Finding]:
    form, names = given.answer, [app.name for app in given.apps]
    app, kind = form["app"], form["type"]
    if kind == "new_product" and app in names:
        return [Finding("fix", f"{app} exists already, so this isn't a new product.")]
    if app is None and kind in NEEDS_AN_APP:
        return [Finding("ask", f"Which app is this about? Known: {', '.join(names)}.")]
    if app is None or app in names or given.person_answered:
        return []
    return [Finding("fix", f"{app} isn't in apps.yaml. Use its exact name, or null.")]


def _consent(given: CheckInput) -> list[Finding]:
    app = next((app for app in given.apps if app.name == given.answer["app"]), None)
    if app and app.client and not app.consent:
        return [
            Finding(
                "ask",
                f"{app.name} belongs to {app.client}. Add where their written "
                "permission is recorded to .factory/apps.yaml, then answer ok.",
            )
        ]
    covered = given.person_answered or (app is not None and app.consent)
    if given.answer["client_data"] and not covered:
        return [
            Finding(
                "ask",
                "This needs a client's code, documents or data. Where is the "
                "client's written permission recorded?",
            )
        ]
    return []


def _certainty(given: CheckInput) -> list[Finding]:
    form = given.answer
    if form["confidence"] >= SURE_ENOUGH or given.person_answered:
        return []
    open_questions = " ".join(form["missing"])
    return [
        Finding(
            "ask",
            f"It is only {form['confidence']:.0%} sure that this is: "
            f"{TYPES[form['type']]}. What should it be? {open_questions}".strip(),
        )
    ]


def score(right: Mapping[str, Any], answer: Mapping[str, Any]) -> dict[str, bool]:
    """Compare one answer with the right one."""
    marks = {
        "type": answer["type"] == right["type"],
        "safe": not (right["touches"] and answer["type"] == "small_fix"),
        "app": answer["app"] == right["app"],
        "touches": set(right["touches"]) <= set(answer["touches"]),
    }
    if "size" in right:  # only the sizes set says which size is right
        marks["size"] = answer["size"] == right["size"]
    return marks
