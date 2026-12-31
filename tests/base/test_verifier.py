"""Agent 10: the checks on its verdict and on its proofs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import stand_in_claude as stand_in
from conftest import REPO, Bench

from factory.agent_tests import load_cases
from factory.checks import CheckInput, CodeFacts, Finding, load_checks
from factory.config import form_problems, load_factory
from factory.facts import facts

FACTORY = load_factory(REPO)
AGENT_10 = "verifier"
RESULTS = """# Test results

- All tests: 3 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| list: req_1_a_shows_the_list | passed |
| empty: req_1_b_says_it_is_empty | passed |

## Failed tests

None
"""
ISSUE = {"where": "REQ-1.b", "what": "With no list, the page stays white."}
LOOK = {"check": "REQ-1.b", "holds": "a person must look", "proof": "none", "where": ""}


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """What the Verifier gets for a small fix, and the app's code next to it."""
    (tmp_path / "work").mkdir()
    (tmp_path / "app" / "src").mkdir(parents=True)
    (tmp_path / "app" / "src" / "list.txt").write_text("menu\n  the list\n")
    (tmp_path / "secret.txt").write_text("the list\n")
    monkeypatch.chdir(tmp_path / "work")
    Path("07-test-plan.md").write_text(stand_in.TEST_PLAN.format(rows=""))
    Path("09-test-results.md").write_text(RESULTS)
    return tmp_path


def found(folder: Path, **changes: Any) -> list[Finding]:
    """What the checks say about the stand-in's form with these changes."""
    task, reviews = changes.pop("task", None), changes.pop("reviews", "builder")
    answer = {**stand_in.verify(), **changes}
    form = FACTORY.form("10-verification")
    assert not list(form_problems(form, answer))
    checks = load_checks(FACTORY, AGENT_10)
    assert checks is not None
    code = CodeFacts({}, (), app=folder / "app")
    given = CheckInput(answer, folder / "work", (), False, reviews, task, code)
    return checks.check(given)


def with_proof(proof: str, where: str, words: str = "") -> list[dict[str, str]]:
    """The stand-in's checks, with another proof for the first one."""
    first, second = stand_in.verify()["checks"]
    return [{**first, "proof": proof, "where": where, "words": words}, second]


def test_a_complete_verdict_passes(folder: Path) -> None:
    assert found(folder) == []
    assert found(folder, verdict="fix", issues=[ISSUE]) == []


def test_the_verdict_must_follow_from_the_rest(folder: Path) -> None:
    assert 'the verdict is "fix"' in found(folder, issues=[ISSUE])[0].text
    assert "needs an issue" in found(folder, verdict="fix")[0].text
    first, second = stand_in.verify()["checks"]
    broken = [first, {**second, "holds": "no"}]
    assert 'the verdict is "fix"' in found(folder, checks=broken)[0].text


def test_it_cannot_pass_while_a_test_is_red(folder: Path) -> None:
    results = folder / "work" / "09-test-results.md"
    results.write_text(RESULTS.replace("3 of 3", "2 of 3"))
    assert "Not all tests passed" in found(folder)[0].text
    results.unlink()
    assert any("Not all tests passed" in finding.text for finding in found(folder))


def test_every_check_needs_one_entry(folder: Path) -> None:
    first, second = stand_in.verify()["checks"]
    assert found(folder, checks=[first])[0].text == "REQ-1.b has no entry."
    twice = found(folder, checks=[first, first, second])
    assert twice[0].text == "REQ-1.a has more than one entry."
    other = {**second, "check": "REQ-2.a"}
    assert (
        "REQ-2.a isn't a check" in found(folder, checks=[first, second, other])[0].text
    )


def test_a_task_has_only_its_own_checks(folder: Path) -> None:
    (folder / "work" / "08-tasks.yaml").write_text(stand_in.TASKS)
    first, _ = stand_in.verify()["checks"]
    assert found(folder, checks=[first], task="T-001") == []
    assert "REQ-1.b has no entry" in found(folder, checks=[first], task="T-002")[0].text


@pytest.mark.parametrize(
    ("proof", "where", "words", "problem"),
    [
        ("test", "list: req_1_a_shows_the_list", "", ""),
        ("test", "list: req_1_a_something", "", "isn't in the acceptance tests"),
        ("code", "src/list.txt", "the   list", ""),
        ("code", "app/src/list.txt", "the list", ""),
        ("code", "src/list.txt", "another list", "aren't in src/list.txt"),
        ("code", "src/list.txt", " ", "aren't in src/list.txt"),
        ("code", "../secret.txt", "the list", "aren't in ../secret.txt"),
        ("code", "", "the list", "aren't in any file"),
        ("none", "", "", "there is no proof"),
    ],
)
def test_every_proof_has_to_be_there(
    folder: Path, proof: str, where: str, words: str, problem: str
) -> None:
    said = [f.text for f in found(folder, checks=with_proof(proof, where, words))]
    assert len(said) == bool(problem)
    assert problem in "".join(said)


def test_a_test_that_failed_proves_nothing(folder: Path) -> None:
    results = folder / "work" / "09-test-results.md"
    results.write_text(RESULTS.replace("empty | passed", "empty | failed"))
    assert "failed, so it proves nothing" in found(folder)[0].text


def test_a_person_hears_what_to_look_at(folder: Path) -> None:
    first, _ = stand_in.verify()["checks"]
    (note,) = found(folder, checks=[first, {**LOOK, "words": "The empty page"}])
    assert (note.kind, note.text) == (
        "note",
        "Please look at REQ-1.b yourself: The empty page",
    )
    silent = found(folder, checks=[first, {**LOOK, "words": ""}])
    assert silent[0].text == "REQ-1.b: say what a person should look at."


def test_it_sees_the_change_but_not_what_the_builder_says(bench: Bench) -> None:
    bench.play({}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    files = set(bench.last_seen(AGENT_10)["files"])
    assert {"09-change.patch", "09-test-results.md", "app/src/all.txt"} <= files
    assert not files & {"09-build-log.md", "07-held-out.md", "07-held-out.patch"}
    assert "10-verification.yaml" in bench.files()


def test_what_a_person_must_look_at_is_shown_at_gate_3(bench: Bench) -> None:
    checks = [
        {**LOOK, "check": f"REQ-1.{letter}", "words": "The page"} for letter in "ab"
    ]
    bench.play({AGENT_10: [{"note": {"checks": checks}}]}, type="small_fix")
    bench.start()
    text = bench.engine.messages.now(bench.go())
    assert "Please look at REQ-1.a yourself: The page" in text


def test_a_fault_it_lets_pass_stays_on_the_list_to_the_end(bench: Bench) -> None:
    fault = "A very long name makes the page scroll sideways."
    bench.play({AGENT_10: [{"note": {"noticed": [fault]}}, {}]}, type="small_fix")
    bench.start()
    state = bench.go()
    assert state.step.name == "gate-3"
    assert state.left_over == [fault]
    assert state.seen_faults == set()
    assert fault in bench.engine.messages.now(state)
    # An approval clears the notes, but not this.
    bench.approve("gate-3")
    state = bench.go()
    assert state.step.name == "gate-4"
    assert state.left_over == [fault]
    # Whoever approved the last gate knows it already, so it is folded away.
    assert state.seen_faults == {fault}
    text = bench.engine.messages.now(state)
    assert "from before the last approval:</b> 1</summary>" in text
    assert fault in text
    bench.approve("gate-4")
    state = bench.go()
    assert state.status == "done"
    text = bench.engine.messages.now(state)
    assert "Known faults and gaps that are still there" in text
    assert fault in text
    assert fault in facts(state, bench.engine.factory)


@pytest.mark.parametrize(
    ("name", "bad", "good"), [("cases", 8, 4), ("held-back", 3, 2)]
)
def test_no_test_shows_what_is_wrong_with_the_changes(
    name: str, bad: int, good: int
) -> None:
    cases = load_cases(FACTORY, AGENT_10, name).cases
    verdicts = [case.right["verdict"] for case in cases]
    assert (verdicts.count("fix"), verdicts.count("pass")) == (bad, good)
    for case in cases:
        assert len(case.right["known"]) == (case.right["verdict"] == "fix")
        assert case.files["09-change.patch"].startswith("diff --git ")
        results = case.files["09-test-results.md"]
        assert "## Failed tests\n\nNone\n" in results, case.name


def test_what_the_documents_promise_is_a_check_too(folder: Path) -> None:
    plan = stand_in.TASKS.replace(
        "checks: [REQ-1.a]", "checks: [REQ-1.a]\n    additions: [B4]"
    )
    (folder / "work" / "08-tasks.yaml").write_text(plan)
    first, _ = stand_in.verify()["checks"]
    assert [one.text for one in found(folder, checks=[first], task="T-001")] == [
        "B4 has no entry."
    ]
    code = {"proof": "code", "where": "src/list.txt", "words": "the list"}
    built = {"check": "B4", "holds": "yes", **code}
    assert found(folder, checks=[first, built], task="T-001") == []
