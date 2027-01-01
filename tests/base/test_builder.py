"""Agent 9: the checks on a change to an app, and the ways back to it."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
import stand_in_claude as stand_in
from conftest import RAVI, REPO, RUN, TINY, Bench

from factory import cli, known_apps
from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.code import TestResult, TestRun
from factory.config import App, load_factory
from factory.errors import ConfigError
from factory.written_tests import score_written

FACTORY = load_factory(REPO)
AGENT_9, VERIFIER = "builder", "verifier"
LOG = "09-build-log.md"
GOOD = TestResult("list: req_1_a_shows_the_list", "passed")
HIDDEN = "more: req_1_a_shows_another_list"
SOURCE = "diff --git a/src/list.txt b/src/list.txt\n@@ -1 +1,2 @@\n menu\n+list\n"
FACTS = CodeFacts({"src/list.txt": SOURCE}, (TestRun(0, (GOOD,), "the log"),))


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A complete log, and the plan with the tasks."""
    (tmp_path / LOG).write_text(stand_in.BUILD_LOG)
    (tmp_path / "08-tasks.yaml").write_text(stand_in.TASKS)
    return tmp_path


def found(folder: Path, code: CodeFacts | None, **given: Any) -> list[Finding]:
    """What the checks say about this change."""
    checks = load_checks(FACTORY, AGENT_9)
    assert checks is not None
    answer = given.pop("answer", {"status": "done"})
    return checks.check(CheckInput(answer, folder, (), False, code=code, **given))


def failing(*names: str, **facts: Any) -> CodeFacts:
    """The same change, but these tests fail."""
    tests = tuple(TestResult(name, "failed", f"{name[:4]}!") for name in names)
    return replace(FACTS, runs=(TestRun(1, tests, "the log"),), **facts)


def test_a_change_with_green_tests_passes(folder: Path) -> None:
    assert found(folder, FACTS) == []
    assert found(folder, None, answer={"status": "needs_answer"}) == []


def test_every_part_of_the_log_is_needed(folder: Path) -> None:
    text = (folder / LOG).read_text()
    (folder / LOG).write_text(text.replace("## Risk\nLow.", "## Risk"))
    assert found(folder, FACTS) == [
        Finding("fix", f'{LOG} needs text under "## Risk".')
    ]
    (folder / LOG).unlink()
    assert len(found(folder, FACTS)) == 6


def test_no_change_and_no_tests_are_not_done(folder: Path) -> None:
    nothing = replace(FACTS, changed={})
    assert found(folder, nothing) == [Finding("fix", "Nothing in app/ has changed.")]
    broken = replace(FACTS, runs=(TestRun(1, (), "it doesn't compile"),))
    assert "it doesn't compile" in found(folder, broken)[0].text


def test_a_failed_test_comes_back_with_its_message(folder: Path) -> None:
    (one,) = found(folder, failing("list: req_1_a_shows"))
    assert (one.kind, one.text) == ("fix", "list: req_1_a_shows fails: list!")
    many = found(folder, failing(*(f"list: {n}" for n in range(12))))
    assert len(many) == 11
    assert many[-1].text == "2 more tests fail."


def test_a_hidden_test_stays_hidden(folder: Path) -> None:
    (one,) = found(folder, failing(HIDDEN, hidden=frozenset({HIDDEN})))
    assert one.text == "A hidden test for REQ-1.a fails."


def test_code_must_not_lose_its_tests(folder: Path) -> None:
    before = TestRun(0, (GOOD,), "", coverage=0.80)
    for coverage, problems in ((0.79, 0), (0.77, 1), (None, 0)):
        after = TestRun(0, (GOOD,), "", coverage=coverage)
        assert len(found(folder, replace(FACTS, runs=(after,), before=before))) == (
            problems
        )


def test_a_person_hears_about_files_outside_the_task(folder: Path) -> None:
    changed = {"src/T-001.txt": SOURCE, "infra/main.tf": SOURCE}
    notes = found(folder, replace(FACTS, changed=changed), task="T-001")
    assert notes == [
        Finding(
            "note",
            "infra/main.tf has changed, but it isn't in the plan for this task.",
        )
    ]
    assert found(folder, replace(FACTS, changed=changed)) == []


def test_a_person_hears_about_weaker_tests_and_big_changes(folder: Path) -> None:
    old = "diff --git a/tests/menu.test b/tests/menu.test\n@@ -1 +1 @@\n-a\n+b\n"
    facts = replace(
        FACTS,
        changed={"tests/menu.test": old, "tests/new.test": SOURCE},
        parts=TINY.parts,
    )
    (note,) = found(folder, facts, task="T-001")
    assert "tests/menu.test is an old test, and 1 of its lines" in note.text
    big = SOURCE + "+more\n" * 400
    (note,) = found(folder, replace(FACTS, changed={"src/list.txt": big}))
    assert note.text == "This is a big change, with 401 lines."


def test_a_person_hears_what_the_builder_left_alone(folder: Path) -> None:
    assert found(folder, FACTS) == []
    log = (folder / LOG).read_text()
    (folder / LOG).write_text(log.replace("noticed\nNothing", "noticed\nNothing else"))
    assert found(folder, FACTS) == []
    seen = "A double click can delete a task."
    (folder / LOG).write_text(log.replace("noticed\nNothing", f"noticed\n{seen}"))
    (note,) = found(folder, FACTS)
    assert note == Finding(
        "left", f"The Builder noticed this and left it as it is: {seen}"
    )
    (folder / LOG).write_text(
        log.replace("noticed\nNothing", "noticed\n" + "ab " * 300)
    )
    assert len(found(folder, FACTS)[0].text) < 460


def test_a_person_hears_that_nobody_clicked_through_a_screen(folder: Path) -> None:
    screen = {"web/src/List.tsx": SOURCE}
    (left,) = found(folder, replace(FACTS, changed=screen))
    assert left.kind == "left"
    assert "clicked through the changed screens" in left.text
    # A test that draws a screen is not a screen that a person sees.
    tests = replace(FACTS, changed=screen, parts={"unit_tests": ("web/**",)})
    assert found(folder, tests) == []


def test_a_walk_that_this_change_wrote_and_that_worked_counts(folder: Path) -> None:
    screen = {"web/src/List.tsx": SOURCE}
    both = replace(FACTS, changed={**screen, "e2e/walks.mjs": SOURCE})
    ran = ("Add to the list",)

    assert found(folder, both, walked=ran) == []
    # An old walk may not reach the new screen, and a walk that never ran shows nothing.
    assert [
        one.kind for one in found(folder, replace(FACTS, changed=screen), walked=ran)
    ]
    assert [one.kind for one in found(folder, both)] == ["left"]


def screen(*lines: str, name: str = "src/kit/List.tsx") -> CodeFacts:
    patch = "@@ -1 +1,2 @@\n menu\n" + "".join(f"+{line}\n" for line in lines)
    return replace(FACTS, changed={name: patch})


def test_what_the_prototype_does_not_show_is_said(folder: Path) -> None:
    facts = screen("<Head />")
    assert {finding.kind for finding in found(folder, facts)} == {"left"}
    (folder / "prototype" / "parts").mkdir(parents=True)
    (folder / "prototype" / "parts" / "2-pages.js").write_text("// The list\n")
    first = found(folder, facts)[0]
    assert first.kind == "fix"
    assert 'needs text under "## Not as in the prototype"' in first.text
    assert not any(f.kind == "fix" for f in found(folder, FACTS))
    log = (folder / LOG).read_text()
    (folder / LOG).write_text(f"{log}\n## Not as in the prototype\nNothing.\n")
    assert {finding.kind for finding in found(folder, facts)} == {"left"}
    said = "The email about a new list."
    (folder / LOG).write_text(f"{log}\n## Not as in the prototype\n- {said}\n")
    note = Finding("note", f"Not as in the prototype: - {said}")
    assert note in found(folder, facts)


@pytest.mark.parametrize(
    ("facts", "problem"),
    [
        (screen("if (confirm('Sure?')) remove();"), "opens a box of the browser"),
        (screen("window.alert('Saved')"), "opens a box of the browser"),
        (screen(".k-btn {}", name="frontend/src/kit/kit.css"), "products share it"),
        (screen("if (globalThis.confirm(text)) go();"), "opens a box of the browser"),
        (
            screen("if (confirm(`Delete ${n}?`)) go();", name="src/useDelete.ts"),
            "opens a box of the browser",
        ),
        (screen("dialog.confirm(row); onConfirm(row);"), None),
        # Functions of the app's own that are only called like the browser's.
        (screen("const confirm = async () => {", "<Do onClick={confirm()} />"), None),
        (screen("const { ask, confirm } = useAsk();", "confirm('Sure?');"), None),
        (screen("  confirm(id: string) {", name="src/bookings.ts"), None),
        (screen("<Confirm title='Sure?' />"), None),
    ],
)
def test_screens_are_made_with_the_apps_parts(
    folder: Path, facts: CodeFacts, problem: str | None
) -> None:
    fixes = [one.text for one in found(folder, facts) if one.kind == "fix"]
    assert len(fixes) == (problem is not None)
    assert problem is None or problem in fixes[0]


def test_red_tests_send_the_builder_back_until_they_are_green(bench: Bench) -> None:
    bench.play({AGENT_9: [{"words": "empty"}, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    first, _ = (a for a in state.attempts if a.agent == AGENT_9)
    assert "list: req_1_a_shows_the_list fails: list is missing" in first.problems
    assert "A hidden test for REQ-1.a fails." in first.problems
    seen = bench.last_seen(AGENT_9)
    assert "A hidden test for REQ-1.a fails." in seen["prompt"]
    # Its own change from the last try is still there.
    assert "app/src/all.txt" in seen["files"]


def test_what_the_verifier_finds_goes_back_to_the_builder(bench: Bench) -> None:
    issue = {"where": "REQ-1.b", "what": "It says nothing"}
    note = {"note": {"verdict": "fix", "issues": [issue]}}
    bench.play({VERIFIER: [note]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    assert [a.agent for a in state.attempts][-4:] == [AGENT_9, VERIFIER] * 2
    seen = bench.last_seen(AGENT_9)
    assert "It says nothing" in seen["prompt"]
    assert {LOG, "09-test-results.md", "app/src/all.txt"} <= set(seen["files"])


def test_a_comment_at_gate_3_goes_to_the_builder(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    bench.people.send_back(RUN, "gate-3", RAVI, "Use the other word")
    state = bench.go()
    assert state.step.name == "gate-3"
    assert "comments/gate-3-1.md" in bench.last_seen(AGENT_9)["files"]
    assert len(bench.pulls) == 2
    assert bench.pulls[0].branch == bench.pulls[1].branch


def test_a_question_about_a_test_reaches_a_person(bench: Bench) -> None:
    question = {"question": "Is the test right?", "suggested": "No, change it"}
    asks = {"status": "needs_answer", "summary": "x", "questions": [question]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}]}, type="small_fix")
    bench.start()
    waiting = bench.go().waiting
    assert waiting is not None
    assert (waiting.kind, waiting.what) == ("answer", AGENT_9)


def test_a_question_about_a_hidden_test_goes_back_to_the_builder(bench: Bench) -> None:
    question = {
        "question": "The hidden tests fail. May I build the next task's screen now?",
        "suggested": "Yes",
    }
    asks = {"status": "needs_answer", "summary": "x", "questions": [question]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    assert "isn't a reason to ask" in bench.last_seen(AGENT_9)["prompt"]


@pytest.mark.parametrize(
    ("question", "reaches_a_person"),
    [
        ("May I update the old test in heldout/BookingHeldOutTest.java?", False),
        ("Can I edit the tests in acceptance/SignInAcceptanceTest.java?", False),
        ("May I update the test in frontend/src/App.test.tsx?", True),
        ("The test in acceptance/ListTest.java fails. Is the list sorted?", True),
    ],
)
def test_nobody_is_asked_to_unlock_a_test(
    bench: Bench, question: str, reaches_a_person: bool
) -> None:
    one = {"question": question, "suggested": "Yes"}
    asks = {"status": "needs_answer", "summary": "x", "questions": [one]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert (state.waiting is not None and state.waiting.kind == "answer") is (
        reaches_a_person
    )


def test_the_answer_reaches_the_builder(bench: Bench) -> None:
    """Without it the Builder asks the same question again."""
    question = {"question": "Who changes the server?", "suggested": "A person does"}
    asks = {"status": "needs_answer", "summary": "x", "questions": [question]}
    bench.play({AGENT_9: [{"answer": asks, "writes": False}, {}]}, type="small_fix")
    bench.start()
    bench.go()
    bench.people.answer(RUN, RAVI, "ok")
    assert bench.go().step.name == "gate-3"
    seen = bench.last_seen(AGENT_9)
    assert "00-answers.md" in seen["files"]
    assert "don't ask about it again" in seen["prompt"]


def test_the_rules_for_the_code_reach_the_builder(bench: Bench) -> None:
    rules = bench.home / "rules.md"
    rules.write_text("# Rules\n")
    bench.apps = (replace(bench.apps[0], rules=(rules,)), *bench.apps[1:])
    bench.reload()
    bench.play({}, type="small_fix")
    bench.start()
    bench.go()
    assert "coding-rules.md" in bench.last_seen(AGENT_9)["files"]


@pytest.mark.parametrize("name", ["cases"])
def test_the_bugs_for_agent_9_come_with_their_tests(name: str) -> None:
    for case in load_cases(FACTORY, AGENT_9, name).cases:
        assert case.bug
        assert {"07-test-plan.md", "07-acceptance.patch"} <= case.files.keys()
        assert {"00-request.md", "coding-rules.md"} <= case.files.keys()


def database_change(sql: str, new: bool = True) -> CodeFacts:
    name = "backend/src/main/resources/db/migration/V4__more.sql"
    mode = "new file mode 100644\n" if new else ""
    added = "".join(f"+{line}\n" for line in sql.split("\n"))
    patch = f"diff --git a/{name} b/{name}\n{mode}--- /dev/null\n+++ b/{name}\n"
    return CodeFacts(
        {name: f"{patch}@@ -0,0 +1 @@\n{added}"}, (TestRun(0, (GOOD,), "log"),)
    )


def test_a_database_change_that_exists_is_never_changed(folder: Path) -> None:
    said = found(folder, database_change("SELECT 1;", new=False))
    assert [f.text for f in said if f.kind == "fix"] == [
        "backend/src/main/resources/db/migration/V4__more.sql is a database change "
        "that exists already. It may have run on a server with real data, so put it "
        "back and add a new one."
    ]


@pytest.mark.parametrize(
    ("sql", "words"),
    [
        ("ALTER TABLE users DROP COLUMN name;", "DROP COLUMN"),
        ("drop table history;\nTRUNCATE users;", "drop table, TRUNCATE"),
        ("UPDATE users SET name = 'x';", "UPDATE users SET"),
        ("ALTER TABLE a ALTER COLUMN b TYPE int;", "ALTER COLUMN b TYPE"),
        ("DELETE\n  FROM users;", "DELETE FROM"),
        ("ALTER TABLE users RENAME TO people;", "RENAME TO"),
    ],
)
def test_a_person_hears_when_data_is_at_risk(
    folder: Path, sql: str, words: str
) -> None:
    notes = [f.text for f in found(folder, database_change(sql))]
    assert any(f"already there ({words})" in note for note in notes), notes


@pytest.mark.parametrize(
    "sql",
    [
        "CREATE TABLE a (id int);\nGRANT SELECT, UPDATE ON a TO app;",
        "-- DROP TABLE users;\n/* TRUNCATE a */ SELECT 1;",
        "CREATE TRIGGER t BEFORE UPDATE OR DELETE ON history EXECUTE FUNCTION f();",
    ],
)
def test_a_harmless_database_change_needs_no_word(folder: Path, sql: str) -> None:
    said = found(folder, database_change(sql))
    assert not [f.text for f in said if "already there" in f.text]


def test_many_files_outside_the_plan_are_one_line(folder: Path) -> None:
    changed = {f"src/extra-{number}.txt": SOURCE for number in range(7)}
    changed["src/T-001.txt"] = SOURCE
    (note,) = found(folder, replace(FACTS, changed=changed), task="T-001")
    assert note.text.startswith("7 files have changed that the plan didn't name: ")
    assert note.text.endswith("src/extra-4.txt and 2 more.")


def test_first_steps_are_not_listed_once_a_task_is_built(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    state = bench.go()
    planned = state.attempts[0]
    planned.notes = ["Before the first task: add a setting.", "Something else."]
    bench.records.save(state)
    bench.people.send_back(RUN, "gate-3", RAVI, "builder: check again")
    assert bench.go().attempts[0].notes == ["Something else."]


def test_a_case_can_begin_with_an_app_right_after_its_starter(tmp_path: Path) -> None:
    """The agent gets what a real run has. What judges it stays out of its files."""
    wanted = load_cases(FACTORY, AGENT_9, "screens")
    cases, apps, shop = cli.open_new_app(REPO, wanted, (), tmp_path / "out")
    case = cases.cases[0]
    assert [judge.is_file() for judge in case.judges] == [True]
    assert len(case.right["known"]) == 17
    assert (cases.app, apps[-1].name) == ("Club things", "Club things")
    assert "Club things is new" in case.files["code-map.md"]
    assert {"coding-rules.md", "07-acceptance.patch"} <= set(case.files)
    given = "\n".join(case.files.values())
    assert not [point for point in case.right["known"] if point in given]
    shop.copy(None, tmp_path / "app")
    page = (tmp_path / "app" / "frontend" / "index.html").read_text(encoding="utf-8")
    assert "<title>Club things</title>" in page
    with pytest.raises(ConfigError, match="no starter named boat"):
        cli.open_new_app(REPO, replace(wanted, starter="boat"), (), tmp_path)


def test_a_case_with_a_server_is_judged_on_both_sides(tmp_path: Path) -> None:
    wanted = load_cases(FACTORY, AGENT_9, "screens-web")
    cases, _, shop = cli.open_new_app(REPO, wanted, (), tmp_path / "out")
    [case] = cases.cases
    points = case.right["known"]
    assert cases.app == "Stockroom" and len(points) == len(set(points)) == 31
    assert "ofTwoAtTheSameMomentOneGetsTheItem" in points
    assert "saves once after a double click" in points
    # As in a real run, the app looks like the prototype before the agent starts.
    shop.copy(None, tmp_path / "app")
    look = (tmp_path / "app/frontend/src/index.css").read_text(encoding="utf-8")
    assert "--color-brand: #0f766e;" in look
    given = "\n".join(case.files.values())
    assert not [point for point in points if point in given]
    form = (REPO / "starters/web/FACTORY.yaml").read_text(encoding="utf-8")
    locked = (
        "backend/src/test/java/com/wissen/product/acceptance/**",
        "frontend/src/acceptance/**",
    )
    assert all(name in form for name in locked)
    assert [known_apps._place_of(judge, locked) for judge in case.judges] == [
        "backend/src/test/java/com/wissen/product/acceptance/JudgeEquipmentTest.java",
        "frontend/src/acceptance/judge-equipment.test.tsx",
    ]


SERVER = "ofTwoAtTheSameMomentOneGetsTheItem"
SCREEN = "saves once after a double click"


@pytest.mark.parametrize(
    ("passed", "failed", "skipped", "code", "missing"),
    [
        ([SERVER, SCREEN], [], [], 0, []),
        # The server's tests don't compile, and those of the screens pass.
        ([SCREEN], [], [], 1, [SERVER]),
        ([SCREEN], [], [SERVER], 0, [SERVER]),
        ([SERVER], [SCREEN], [], 1, [SCREEN]),
        ([SERVER, SCREEN], [], [], 1, [""]),
        ([], [], [], 1, [""]),
    ],
)
def test_a_hidden_test_that_never_ran_is_no_point(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    passed: list[str],
    failed: list[str],
    skipped: list[str],
    code: int,
    missing: list[str],
) -> None:
    tests = (
        *(TestResult(f"judge: {name}", "passed") for name in passed),
        *(TestResult(f"judge: {name}", "failed", "no such item") for name in failed),
        *(TestResult(f"judge: {name}", "skipped") for name in skipped),
    )
    run = TestRun(code, tests, "[ERROR] cannot find symbol")
    order = SimpleNamespace(test="", locked=())
    monkeypatch.setattr(known_apps, "code_order", lambda *_: order)
    monkeypatch.setattr(known_apps, "set_up", lambda *_: None)
    monkeypatch.setattr(known_apps, "run_tests", lambda *_: run)
    (tmp_path / "app").mkdir()
    workshop = known_apps.NewApp(cast(App, None), tmp_path / "app")
    why = workshop.failed(FACTORY.agents[AGENT_9], [], tmp_path, [SERVER, SCREEN])
    assert [name.removeprefix("judge: ") for name in why] == missing
    said = "no such item" if failed else "cannot find symbol"
    assert all(said in text for text in why.values())


@pytest.mark.parametrize(
    ("failed", "found"),
    [({}, 17), ({"judge: asks before it deletes, and": "no"}, 17), ({"": "broken"}, 0)],
)
def test_each_hidden_test_of_a_new_app_is_a_point(
    failed: dict[str, str], found: int
) -> None:
    cases = load_cases(FACTORY, AGENT_9, "screens")
    entry = {
        "status": "done",
        "usd": 1.0,
        "attempts": [1],
        "files": {},
        "verdict": None,
        "grade": None,
        "proof": None,
        "failed": failed,
        "open": [],
        "note": "",
    }
    [score] = score_written(cases, {"club-things": entry}).cases
    assert score.known - len(score.missing) == found
    point = cases.cases[0].right["known"][0]
    entry["failed"] = {f"src/judge.test.tsx: {point}": "expected 1 to be 2"}
    report = score_written(cases, {"club-things": entry})
    assert report.cases[0].missing == (point,)
    assert "expected 1 to be 2" in report.text()


def test_the_log_says_where_each_promise_is_built(folder: Path) -> None:
    plan = stand_in.TASKS.replace(
        "checks: [REQ-1.a]", "checks: [REQ-1.a]\n    additions: [B4]"
    )
    (folder / "08-tasks.yaml").write_text(plan)

    def lost(task: str) -> list[str]:
        everything = found(folder, FACTS, task=task)
        return [one.text for one in everything if one.kind == "fix"]

    assert lost("T-002") == []
    (missing,) = lost("T-001")
    assert "needs a line for B4" in missing
    table = (
        "## Added by the design documents\n| No | Where it is | What shows it |\n"
        "| --- | --- | --- |\n| B4 | src/list.txt | list: limit |\n\n## Risk"
    )
    log = (folder / LOG).read_text()
    (folder / LOG).write_text(log.replace("## Risk", table))
    assert lost("T-001") == []
