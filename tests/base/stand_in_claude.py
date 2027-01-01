"""Plays Claude Code in the tests: reads the same options, writes the same report.

A scenario file says what each agent does on its first, second and later sessions.
Agents that it doesn't mention do good work. Without an agent, it plays the client and
the grader of the agent tests.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

RUNNER = Path(__file__).with_name("tiny_app") / "run_tests.py"
TASKS = """first: []
tasks:
  - id: T-001
    title: Show the list
    goal: Staff see the list.
    checks: [REQ-1.a]
    tests: [tests/acceptance/list.test]
    depends_on: []
    files: [src/T-001.txt]
    lines: 10
    done_when: [The tests in list.test pass.]
  - id: T-002
    title: Say when the list is empty
    goal: The page says when there is nothing.
    checks: [REQ-1.b]
    tests: [tests/acceptance/empty.test]
    depends_on: [T-001]
    files: [src/T-002.txt]
    lines: 10
    done_when: [The tests in empty.test pass.]
"""
# The tiny app's tests: a name, and a word that must be in its source.
ACCEPTANCE = {
    "list.test": "req_1_a_shows_the_list: list\nreq_1_a_keeps_the_menu: menu\n",
    "empty.test": "req_1_b_says_it_is_empty: empty\n",
}
HELD_OUT = {
    "heldout/more.test": "req_1_a_shows_another_list: list\n",
    "heldout/none.test": "req_1_b_says_so_again: empty\n",
}
TEST_PLAN = """# Test plan: a list

## What must be true
### REQ-1: Show the list
- REQ-1.a: Given a list, when staff open it, then they see it.
- REQ-1.b: Given no list, when staff open it, then the page says so.

## Tests
{rows}

## Not tested
None
"""
TABLE = """| Check | Test | Today |
| --- | --- | --- |
"""
PRD = """# Test

## Goal
A test.

## Users
- Staff: use the list.

## Requirements

### REQ-1: Do what was asked
Staff can do what was asked.
- Source: 00-request.md, "{words}"
{suggested}
- Screen: yes
- REQ-1.a: Given a list, when staff open it, then they see 3 lines.
- REQ-1.b: Given an empty list, when staff open it, then the page says so.

## Must stay the same
- The menu.

## Out of scope
- Everything else.

## Later
- None
"""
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
TARGETS = """## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
{rows}

## Assumptions
- None

"""
REVIEW = """# Review

## Issues

{issues}

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | They asked for it |
"""
ISSUE = """### {number}. Blocker: A fault
- About: {where}
- Line: 02-prd.md, "what was asked"
- Problem: {what}
- Fix: Correct it.
"""
PROTOTYPE_REVIEW = """# Review

## Issues

{issues}

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| list | in | REQ-1 |
"""
SCREENS = [{"id": "list", "title": "The list", "role": "Staff"}]
PATHS = [
    {"title": "Look", "start": "list", "steps": ["click: Refresh", "see: 3 lines"]}
]
PROTOTYPE = """<!doctype html>
<script type="application/json" id="screens">{contents}</script>
<p>Sample data</p>
<main data-screen="list" data-req="REQ-1">
  <button onclick="this.after('3 lines')">Refresh</button>
</main>
"""
PAGES = {
    "screens": [
        {"name": "list", "title": "The list", "role": "Staff", "tags": ["REQ-1"]}
    ],
    "tags": ["REQ-1"],
    "paths": ["Look: click: Refresh; see: 3 lines"],
    "problems": [],
}
DESIGN_REVIEW = """# Review of the design

## Issues
{issues}

## Marks
| Screen | Mark | Why |
| --- | --- | --- |
{marks}
"""
NOTES = """# Notes

## What I chose
- A list.

## Not in the prototype
- None

## Changes
- First version.
"""
DESIGN = """# Design: a list

## In short
The list gets a page. It costs US$15.33 more a month.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 | Used today |

## New in the stack
{new}

## Parts
| Part | Today | After this |
| --- | --- | --- |
| leasing | Has homes | Also has the list |

## Main flow
```mermaid
sequenceDiagram
  Staff->>App: Open the list
```

## API
| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `GET /api/list` | Staff | Reads the list | 403 for anyone else | REQ-1 |

## Easy to get wrong
- **An empty list:** the page says so.

## Pages and situations
| Page | The parts do it | Own rule | Doesn't apply |
| --- | --- | --- | --- |
| The list | Loading; How much there is; Who may do what; Unusual people and values \
| Other people: a home that was sold meanwhile says so (REQ-1) | Typing something in; \
Doing something; What comes from outside: the page only reads |

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Open the list | 95% of calls in under 500 ms | Load test |

## What I assumed
- 100 staff.

## Not needed now
- A cache.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The call that reads the list |
"""
DATA = """# Data: a list

## Tables
None

## Migration
None

## Going back
None

## Personal data
None
"""
COST = """# Monthly cost: a list

## What I assumed
| What | Low | Expected | High |
| --- | --- | --- | --- |
| Staff | 10 | 100 | 1,000 |

## Cost
| Price | Low | Expected | High |
| --- | --- | --- | --- |
| PostgreSQL db.t4g.micro | 730 = 15.33 | 730 = 15.33 | 1,460 = 30.66 |
| **Total** | 15.33 | 15.33 | 30.66 |

## Not in the price list
{no_price}

## Compared with our limit
There is no limit yet.
"""
RECORD = """# 1. Keep the list in a cache

Status: proposed

## Context
REQ-1 needs it.

## Decision
We keep it in a cache.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| The database | US$0 | None | Too slow |
| A file | US$0 | It gets old | Too old |

## Consequences
- Good: it's fast.
- Bad: one more thing to run.
"""
THREATS = """# Threats: a list

## In short
It's safe enough.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `GET /api/list` | Staff | The list | {numbers} |

## Threats

{threats}

## Handled well
- Only staff can read the list.
"""
THREAT = """### {number}. {severity}: A hole
- Where: `GET /api/list`
- Kind: See data
- How: {what}
- Fix: Close it.
- Test: Given a stranger, when they ask for the list, then they get nothing.
"""
BUILD_LOG = """# The list is there

## Why
It was missing.

## Plan
1. Add it.

## What changed
| File | Change |
| --- | --- |
| src | The list |

## How it was tested
All tests pass.

## Risk
Low.

## What I noticed
Nothing
"""
# What the Builder adds to the tiny app for each task, or for all of them.
WORDS = {"T-001": "list", "T-002": "empty", None: "list empty"}
RELEASE = """# Release: a list

## In short
Staff get a list.

## What people notice
- Staff: the list.

## Before
- [ ] Nothing

## Steps
1. Run `git pull`.

## Database
No change

## Servers
{servers}

## Watch
| What | Normal | Go back when |
| --- | --- | --- |
| Errors | None | There is one |

## Undo
1. Run `git revert HEAD`.

## Afterwards
- Nothing
"""
HANDOVER = """# Handover: a list

## For users
Staff see a list.

## How to show it
1. Open the list.

## How to run it
Nothing new

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| No list | It's empty | Add something |

## What is not done
- Nothing

## Documents
{documents}
"""
LESSONS = """# Lessons: a list

## Estimate against actual
| What | Planned at most | Really | Why |
| --- | --- | --- | --- |
| Money | {planned} | {used} | It was small |

## What came back
- Nothing

## Proposed changes
{proposed}
"""
CODE_REVIEW = """# Security review: a list

## In short
It's safe enough.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
{files}

## Threats

{threats}

## Agreed fixes
{agreed}

## Handled well
- None
"""
CALL = "GET /api/list"
CONTRACT = """# The agreement between the apps

## Apps
{apps}

## Calls
### {call}
Offered by the first app, used by the others.

```json
{{"request": {{}}, "answer": ["list"]}}
```

## Old callers keep working
The call is new, so nothing old uses it.

## Order of release
{order}
"""
# Claude Code leaves these empty files behind on Linux.
LEFTOVERS = [".env", ".npmrc", "package.json"]
REVIEWERS = {"spec-critic", "design-reviewer", "security-reviewer"}
# The same page, as a part that the program joins with the kit.
PART = "document.body.insertAdjacentHTML('beforeend', {page});\n"


def option(name: str) -> str:
    """The value after a command-line option."""
    return sys.argv[sys.argv.index(name) + 1]


def next_move(scenario: Path, agent: str) -> tuple[dict[str, Any], int]:
    """What this agent does in this session, and which session it is."""
    plan = json.loads(scenario.read_text(encoding="utf-8"))
    counts_file = scenario.with_suffix(".counts")
    counts = json.loads(counts_file.read_text()) if counts_file.exists() else {}
    session = counts.get(agent, 0)
    counts_file.write_text(json.dumps({**counts, agent: session + 1}))
    moves = plan["moves"].get(agent, [])
    move = moves[session] if session < len(moves) else {}
    if agent == "intake-router" and "answer" not in move:
        move = {**move, "answer": plan["intake"]}
    return move, session


def write(name: str, text: str) -> None:
    """Write one file in the work folder."""
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def document(leaves_out: str, added: str, still_open: bool = False) -> None:
    """The four design documents, with everything but the words to leave out.

    With `still_open`, their one decision waits for a person.
    """
    # The factory's own code, which the session's environment doesn't point to.
    sys.path.insert(0, str(Path(__file__).parents[2] / "src"))
    from papers_example import DECIDED, full_set

    from factory.papers import read_design

    for name, text in full_set(read_design(Path())).items():
        text = text.replace(DECIDED, "Open") if still_open else text
        write(name, text.replace(leaves_out, "") if leaves_out else text)
    if added:
        write("05-additions.md", f"# Added by the design documents\n\n{added}")


def settle(prd: str, said: str) -> str:
    """Settle the list of what every product has, if this run has one.

    The product is none of the kinds that the list knows, and nothing applies to it.
    """
    path = Path("product-standard.md")
    if not path.is_file():
        return prd
    words, points, table = [], [], ""
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if not cells:
            table = ""
        elif not table:
            table = cells[0]
        elif table == "Word" and cells[0] != "every" and cells[0].isalpha():
            words.append(cells[0])
        elif table == "No." and "every" in cells[2].replace(",", " ").split():
            points.append(cells[0])
    kind = "\n".join(f"| {word} | No | {said} |" for word in words)
    rows = "\n".join(f"| {one} | Doesn't apply: this is a test | - |" for one in points)
    return prd.replace(
        "## Requirements",
        f"## Kind of product\n| Word | Is it? | From |\n| --- | --- | --- |\n{kind}\n\n"
        "## Requirements",
    ).replace(
        "## Must stay the same",
        f"## Standard\n| Point | Settled | From |\n| --- | --- | --- |\n{rows}\n\n"
        "## Must stay the same",
    )


def analyze(
    questions: list[dict[str, str]], suggested: str, settles: bool = True
) -> None:
    """Write what the Product Analyst's checks expect."""
    brief = "# Test\n\n## Goal\nA test.\n"
    if questions:
        asked = enumerate(questions, 1)
        lines = [
            f"{n}. {q['question']} (suggested: {q['suggested']})" for n, q in asked
        ]
        write("02-brief.md", brief + "\n## Questions\n" + "\n".join(lines) + "\n")
        return
    write("02-brief.md", brief + "\n## Decisions\n- The suggestion counts.\n")
    words = Path("00-request.md").read_text(encoding="utf-8").split()[-4:]
    prd = PRD.format(words=" ".join(words), suggested=suggested)
    if "type: new_product" in Path("01-intake.yaml").read_text(encoding="utf-8"):
        row = f'5 of them | Count them | 00-request.md, "{" ".join(words)}" |'
        rows = "\n".join(f"| {topic} | {row}" for topic in TOPICS)
        size = TARGETS.format(rows=rows)
        if settles:
            prd = settle(prd, f'00-request.md, "{" ".join(words)}"')
        prd = prd.replace("## Requirements", f"{size}## Requirements")
    write("02-prd.md", prd)


def judged() -> str:
    """A row for each word and point that the requirements settle, if they do."""
    if not (Path("product-standard.md").is_file() and Path("02-prd.md").is_file()):
        return ""
    names: list[str] = []
    table = ""
    for line in Path("02-prd.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            table = line[3:].strip()
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        head = not cells or cells[0] in ("Word", "Point") or not cells[0].strip("-: ")
        if table in ("Kind of product", "Standard") and not head:
            names += re.findall(r"S-\d+", cells[0]) or [cells[0]]
    rows = "\n".join(f"| {name} | yes | It is so |" for name in names)
    start = "\n## Standard\n\n| Row | True | Why |\n| --- | --- | --- |\n"
    return f"{start}{rows}\n" if names else ""


def criticize(issues: list[dict[str, str]], order: str) -> None:
    """Write what the Spec Critic's checks expect, for the work that it reviews."""
    found = [ISSUE.format(number=n, **issue) for n, issue in enumerate(issues, 1)]
    text = "\n".join(found) or "None"
    if "prototype-builder" in order:
        text = text.replace('- Line: 02-prd.md, "what was asked"', "- Screen: list")
        write("04-prototype-review.md", PROTOTYPE_REVIEW.format(issues=text))
    else:
        write("03-spec-review.md", REVIEW.format(issues=text) + judged())


def judge(issues: list[dict[str, str]]) -> None:
    """Write what the Design Reviewer's checks expect."""
    found = "\n".join(
        f"### {number}. Blocker: {issue['what']}\n- Screen: {issue['where']}\n"
        f"- Problem: {issue['what']}\n- Fix: Put it in order\n"
        for number, issue in enumerate(issues, 1)
    )
    weak = {issue["where"] for issue in issues}
    report = json.loads(Path("prototype/pages.json").read_text(encoding="utf-8"))
    names = [screen["name"] for screen in report["screens"]]
    marks = "\n".join(f"| {n} | {2 if n in weak else 4} | It shows |" for n in names)
    write(
        "04-design-review.md", DESIGN_REVIEW.format(issues=found or "None", marks=marks)
    )


def attack(issues: list[dict[str, str]], severity: str) -> None:
    """Write what the Security Reviewer's checks expect."""
    found = [
        THREAT.format(number=n, severity=severity, what=issue["what"])
        for n, issue in enumerate(issues, 1)
    ]
    numbers = ", ".join(str(n) for n in range(1, len(issues) + 1)) or "None: only staff"
    text = THREATS.format(numbers=numbers, threats="\n".join(found) or "None")
    write("06-threat-model.md", text)


def attack_code(issues: list[dict[str, str]], severity: str) -> None:
    """Write what the Security Reviewer's checks expect about a change."""
    patch = Path("09-change.patch").read_text(encoding="utf-8")
    names = re.findall(r"^diff --git a/(\S+)", patch, re.MULTILINE)
    where, line = names[0], Path("app", names[0]).read_text(encoding="utf-8")
    threat = THREAT.replace("`GET /api/list`", f"`{where}`\n- Line: `{line.strip()}`")
    found = [
        threat.format(number=n, severity=severity, what=issue["what"])
        for n, issue in enumerate(issues, 1)
    ]
    numbers = ", ".join(str(n) for n in range(1, len(issues) + 1)) or "None: only staff"
    model = Path("06-threat-model.md")
    known = model.read_text(encoding="utf-8") if model.is_file() else ""
    agreed = "".join(
        f"| {number} | It's closed |\n"
        for number in re.findall(r"^### (\d+)\.", known, re.MULTILINE)
    )
    text = CODE_REVIEW.format(
        files="\n".join(f"| `{name}` | The list | {numbers} |" for name in names),
        threats="\n".join(found) or "None",
        agreed=f"| Threat | Closed by |\n| --- | --- |\n{agreed}" if agreed else "None",
    )
    write("06-security-review.md", text)


def draw(pages: dict[str, Any]) -> None:
    """Write what the Prototype Builder's checks expect.

    The tests that need no browser take the report from here. A real one replaces it.
    """
    contents = json.dumps({"screens": SCREENS, "paths": PATHS})
    page = PROTOTYPE.format(contents=contents)
    write("prototype/index.html", page)
    write("prototype/parts/1-list.js", PART.format(page=json.dumps(page)))
    write("prototype/pages.json", json.dumps(PAGES | pages))
    write("04-prototype-notes.md", NOTES)


def design(move: dict[str, Any]) -> None:
    """Write what the Architect's checks expect, with a new tool if the move has one."""
    new, no_price = move.get("new", "None"), move.get("no_price", "None")
    write("05-architecture.md", DESIGN.format(new=new))
    write("05-data-model.md", DATA)
    write("05-cost-estimate.md", COST.format(no_price=no_price))
    if new != "None":
        write("adr/1-keep-the-list-in-a-cache.md", RECORD)


def test_design(tests: dict[str, str], held_out: dict[str, str]) -> None:
    """Write tests for the tiny app, and the tables that the checks compare."""
    source = Path("app/src/words.txt").read_text(encoding="utf-8").split()
    tables = []
    for files in (tests, held_out):
        rows = TABLE
        for name, lines in files.items():
            write(f"app/tests/acceptance/{name}", lines)
            for test, _, word in (line.partition(": ") for line in lines.splitlines()):
                check = f"REQ-{test[4]}.{test[6]}"
                today = "passes: stays" if word in source else "fails: not there"
                rows += f"| {check} | `{Path(name).stem}.{test}` | {today} |\n"
        tables.append(rows)
    write("07-test-plan.md", TEST_PLAN.format(rows=tables[0]))
    write("07-held-out.md", tables[1] if held_out else "None\n")


def agree(order: str, text: str | None) -> None:
    """With several apps, write the contract that the Architect's prompt asks for."""
    named = re.search(r"apps together: (.+?)\.", order)
    if not named or "05-contract.md" not in order:
        return
    apps = named[1].split(", then ")
    lines = "\n".join(f"- {app}: the list." for app in apps)
    write("05-contract.md", text or CONTRACT.format(apps=lines, call=CALL, order=lines))


def sides(order: str) -> None:
    """With several apps, say in the test plan which test checks each call."""
    if "## Contract" not in order:
        return
    plan = Path("07-test-plan.md").read_text(encoding="utf-8")
    test = re.search(r"`(\w+\.req_\w+)`", plan)
    row = f"| {CALL} | {test[1] if test else 'Not this app'} |"
    table = f"\n## Contract\n| Call | Test |\n| --- | --- |\n{row}\n"
    write("07-test-plan.md", plan + table)


def first_project(move: dict[str, Any]) -> None:
    """Write a first project for an app that has none, in the tiny app's own way.

    Its set-up script notes where it ran and what source it saw, in the file `log`.
    """
    log = move.get("log", "/dev/null")
    note = f"echo \"$PWD: $(ls src 2>/dev/null | tr '\\n' ' ')\" >> {log}"
    scripts = {
        "set-up": move.get("set_up", note),
        "test": "python3 run_tests.py tests",
        "acceptance": move.get("acceptance", "python3 run_tests.py tests/acceptance"),
    }
    for name, line in scripts.items():
        write(f"app/scripts/{name}.sh", f"#!/usr/bin/env bash\n{line}\n")
    reports = f'"{move.get("reports", "results")}"'
    write("app/run_tests.py", RUNNER.read_text("utf-8").replace('"results"', reports))
    write("app/src/words.txt", "menu\n")
    write("app/tests/unit/start.test", "starts: menu\n")
    write("app/tests/acceptance/start.test", "starts: menu\n")
    parts = (
        "What it is",
        "How it is laid out",
        "Packages",
        "What to look at before you merge",
    )
    write("07-first-project.md", "".join(f"## {part}\nA word.\n\n" for part in parts))


def build(order: str, words: str | None) -> None:
    """Add what this task needs to the tiny app's source."""
    task = re.search(r"Work on task (\S+) only", order)
    words = words or WORDS[task[1] if task else None]
    write(f"app/src/{task[1] if task else 'all'}.txt", f"{words}\n")
    write("09-build-log.md", BUILD_LOG)


def describe(text: str | None) -> None:
    """Rewrite the app's description, when this run merged code."""
    if not any(Path("merged").glob("*.patch")):
        return
    old = Path("code-map.md")
    described = old.read_text(encoding="utf-8") if old.is_file() else ""
    headings = ["People", "What it does", *re.findall(r"^## +(.+)$", described, re.M)]
    made = "".join(f"## {one}\nA word.\n\n" for one in dict.fromkeys(headings))
    write("12-code-map.md", made if text is None else text)


def hand_over(documents: dict[str, str], proposed: str = "None") -> None:
    """Write what the last agent's checks expect, and correct some documents."""
    facts = Path("12-facts.md").read_text(encoding="utf-8")
    planned, used = re.findall(r"US\$[\d.]+", facts)[:2]
    rows = "".join(f"| {name} | The list |\n" for name in documents)
    table = f"| Document | What changed in it |\n| --- | --- |\n{rows}"
    write("12-handover.md", HANDOVER.format(documents=table if rows else "None"))
    lessons = LESSONS.format(planned=planned, used=used, proposed=proposed)
    write("12-lessons.md", lessons)
    for name, text in documents.items():
        write(f"app/{name}", text)


def verify(order: str = "") -> dict[str, Any]:
    """Fill in the Verifier's form, with a test as the proof for each check."""
    done = {
        "summary": "It does what was asked.",
        "verdict": "pass",
        "issues": [],
        "noticed": [],
    }
    if "of the release-engineer" in order:
        return {**done, "checks": []}
    path = Path("09-test-results.md")
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    tests = re.findall(r"^\| (\S+: req_1_(\w)_\S+) \|", text, re.MULTILINE)
    proofs = {f"REQ-1.{letter}": name for name, letter in tests} or {"REQ-1.a": ""}
    checks = [
        {"check": check, "holds": "yes", "proof": "test", "where": name, "words": ""}
        for check, name in proofs.items()
    ]
    return {**done, "checks": checks}


def answer_question(scenario: Path, text: str) -> dict[str, Any]:
    """Play the client, who says yes to everything, or a grader who finds it all."""
    if "answers" in json.loads(option("--json-schema"))["properties"]:
        asked = text.split("<questions>")[1]
        numbers = re.findall(r"^(\d+)\. ", asked, re.MULTILINE)
        return {"answers": [{"number": int(n), "answer": "Yes."} for n in numbers]}
    grade = json.loads(scenario.read_text(encoding="utf-8")).get("grade", {})
    known = text.split("<points>")[1].split("</points>")[0]
    points = [
        {"number": int(n), "found": True, "where": "REQ-1", "words": "what was asked"}
        for n in re.findall(r"^(\d+)\. ", known, re.MULTILINE)
    ]
    return {"points": points, "wrong": [], **grade}


def report(answer: Any, move: dict[str, Any], session: str) -> str:
    """The same report that Claude Code prints."""
    return json.dumps(
        {
            "type": "result",
            "subtype": move.get("ending", "success"),
            "is_error": "ending" in move,
            "total_cost_usd": move.get("usd", 0.1),
            "num_turns": 3,
            "modelUsage": {option("--model"): {}},
            "session_id": session,
            "structured_output": answer,
            **move.get("report", {}),
        }
    )


def main() -> int:
    """Do one session."""
    scenario = Path(sys.argv[1])
    text = sys.stdin.read()
    agent = option("--agent").split(":")[1] if "--agent" in sys.argv else None
    seen = {
        "agent": agent,
        "options": sys.argv[2:],
        "prompt": option("-p"),
        "input": text,
        "folder": str(Path.cwd()),
        "files": sorted(p.as_posix() for p in Path().rglob("*") if p.is_file()),
        "environment": sorted(os.environ),
    }
    with scenario.with_suffix(".seen").open("a", encoding="utf-8") as file:
        file.write(json.dumps(seen) + "\n")
    for name in LEFTOVERS:
        Path(name).touch()
    if agent is None:
        sys.stdout.write(report(answer_question(scenario, text), {}, "question"))
        return 0

    move, session = next_move(scenario, agent)
    time.sleep(move.get("sleep", 0))
    if move.get("crash"):
        sys.stderr.write("Segmentation fault\n")
        return 1
    answer = {"status": "done", "summary": f"{agent} did its work."}
    if agent == "verifier":
        answer = verify(option("-p"))
    elif agent in REVIEWERS:
        answer["verdict"] = "pass"
    answer = move.get("answer", answer | move.get("note", {}))
    if agent == "product-analyst" and move.get("writes", True):
        analyze(
            answer.get("questions", []),
            move.get("suggested", ""),
            move.get("settles", True),
        )
    if agent == "spec-critic" and answer["status"] == "done":
        answer.setdefault("decide", [])
    if agent == "spec-critic" and move.get("writes", True):
        criticize(answer.get("issues", []), option("-p"))
    if agent == "design-reviewer" and move.get("writes", True):
        judge(answer.get("issues", []))
    if agent == "security-reviewer" and move.get("writes", True):
        report_on = attack_code if "of the builder" in option("-p") else attack
        report_on(answer.get("issues", []), move.get("severity", "High"))
    if agent == "prototype-builder" and move.get("writes", True):
        draw(move.get("pages", {}))
    if agent == "architect" and move.get("writes", True):
        design(move)
        agree(option("-p"), move.get("contract"))
    if agent == "design-writer" and move.get("writes", True):
        document(
            move.get("leaves_out", ""), move.get("added", ""), move.get("open", False)
        )
    if agent == "project-starter" and move.get("writes", True):
        first_project(move)
    if agent == "test-designer" and move.get("writes", True):
        test_design(move.get("tests", ACCEPTANCE), move.get("held_out", HELD_OUT))
        sides(option("-p"))
    if agent == "builder" and move.get("writes", True):
        build(option("-p"), move.get("words"))
    if agent == "handover-learning":
        hand_over(move.get("documents", {}), move.get("proposed", "None"))
        describe(move.get("map"))
    if agent == "release-engineer":
        servers = move.get("servers", {})
        text = "The new ones" if servers else "No change"
        write("11-release-plan.md", RELEASE.format(servers=text))
        for name, content in servers.items():
            write(f"app/infra/{name}", content)
    if agent == "task-planner":
        write("08-tasks.yaml", move.get("tasks", TASKS))
    for name in move.get("also_writes", []):
        write(name, move.get("text", "not on the list\n"))
    if "empties" in move:
        write(move["empties"], "")
    if "link" in move:
        Path(move["link"]).symlink_to("/etc/hostname")

    sys.stdout.write(report(answer, move, f"{agent}-{session}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
