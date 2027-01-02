"""One request that changes two apps: one contract, then one app after the other."""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from conftest import PULL, RAVI, RUN, TINY, TINY_APP, Bench

from factory.code import Code
from factory.config import App
from factory.several import asked, examples, fields, problem_with
from factory.state import RunState
from factory.stepfolder import StepFolder

REQUEST = "Add the list to both.\n\n### Which apps does it change?\n\nShop, Till"
SHOP = App("Shop", "The shop", "lucky1ravi/shop", code=TINY)
TILL = App("Till", "The till", "lucky1ravi/till", code=TINY)
BARE = App("Paper", "No code settings")


@dataclass
class TwoApps(Bench):
    """A bench with one copy of the tiny app for each of two apps."""

    folders: dict[str, Path] = field(default_factory=dict)

    def work(self, folder: StepFolder) -> None:
        self.app = self.folders.get(self.state().app or "", self.app)
        super().work(folder)

    def approve(self, gate: str, run: str = RUN, by: str = RAVI) -> str:
        said = self.people.approve(run, gate, by)
        address = self.state(run).to_merge
        if address:
            pull = self.pulls[int(address.removeprefix(PULL)) - 1]
            patch = self.home.with_name("pull.patch")
            patch.write_text(pull.patch, encoding="utf-8")
            folder = self.folders[pull.repo.rsplit("/", 1)[1].title()]
            Code(folder, self.home.with_name(f"git-{folder.name}")).apply(patch)
            said += self.people.merged(run)
        return said


@pytest.fixture
def two(bench: Bench, tmp_path: Path) -> TwoApps:
    folders = {}
    for name in ("Shop", "Till"):
        folders[name] = tmp_path / name.lower()
        shutil.copytree(TINY_APP, folders[name])
    both = TwoApps(
        bench.home,
        bench.clock,
        bench.scenario,
        bench.step,
        (SHOP, TILL, BARE),
        bench.environment,
        bench.app,
        folders=folders,
    )
    both.play({}, type="change", app="Till")
    return both


def finish(two: TwoApps) -> tuple[list[str], RunState]:
    """Approve every gate until the run is over, noting which gate was for which app."""
    gates: list[str] = []
    for _ in range(30):
        state = two.go()
        if state.status == "done" or not state.waiting:
            return gates, state
        assert state.waiting.kind == "gate", state.waiting.note
        gates.append(f"{state.waiting.what} {state.step.app or 'both'}")
        two.approve(state.waiting.what)
    raise AssertionError("The run never ends.")


def test_a_run_builds_one_app_after_the_other(two: TwoApps) -> None:
    # Each app's documents go in with that app's last merge.
    read_me = [{"documents": {"README.md": f"{app}\n"}} for app in ("Shop", "Till")]
    two.play({"handover-learning": read_me}, type="change", app="Till")
    two.engine.start(RUN, REQUEST, RAVI, "a test")
    two.one_step()
    state = two.state()
    assert state.apps == ["Shop", "Till"]
    assert state.app == "Shop"  # the first one named, whatever intake said

    gates, state = finish(two)

    assert state.status == "done"
    per_app = ["gate-3", "gate-3", "gate-4"]
    assert gates == [
        "gate-1 both",
        "gate-2 both",
        *(f"{gate} Shop" for gate in per_app),
        *(f"{gate} Till" for gate in per_app),
    ]
    assert [(p.repo, p.branch.removeprefix(f"factory/{RUN}-")) for p in two.pulls] == [
        ("lucky1ravi/shop", "shop-T-001"),
        ("lucky1ravi/shop", "shop-T-002"),
        ("lucky1ravi/shop", "shop-gate-4"),
        ("lucky1ravi/till", "till-T-001"),
        ("lucky1ravi/till", "till-T-002"),
        ("lucky1ravi/till", "till-gate-4"),
    ]
    files = two.files()
    assert "05-contract.md" in files
    for app in ("shop", "till"):
        for name in ("07-test-plan.md", "08-tasks.yaml", "11-release-plan.md"):
            assert f"apps/{app}/{name}" in files
        assert (two.folders[app.title()] / "src/T-002.txt").is_file()
        assert (
            two.folders[app.title()] / "README.md"
        ).read_text() == f"{app.title()}\n"


def test_an_agent_sees_the_contract_and_only_its_own_apps_files(two: TwoApps) -> None:
    two.engine.start(RUN, REQUEST, RAVI, "a test")
    finish(two)
    till = two.last_seen("builder")
    assert "You work only on Till (2 of 2)" in till["prompt"]
    assert "05-contract.md" in till["files"]
    assert not [name for name in till["files"] if name.startswith("apps/")]
    architect = two.last_seen("architect")
    assert "Shop, then Till" in architect["prompt"]
    assert "app/shop/, app/till/" in architect["prompt"]


def test_an_app_the_factory_cant_change_stops_the_run(two: TwoApps) -> None:
    two.engine.start(RUN, REQUEST.replace("Till", "Paper"), RAVI, "a test")
    two.one_step()
    state = two.state()
    assert state.status == "stopped"
    assert "no code settings for: Paper" in state.log[-1].what


def test_no_code_is_written_without_a_whole_contract(two: TwoApps) -> None:
    broken = "# Contract\n\n## Apps\n- Shop\n- Till\n"
    two.play({"architect": [{"contract": broken}] * 5}, type="change", app="Shop")
    two.engine.start(RUN, REQUEST, RAVI, "a test")
    two.go()
    two.approve("gate-1")
    state = two.go()
    assert state.waiting is not None
    assert state.step.name == "architect"
    assert '"## Calls"' in state.waiting.note
    assert not two.pulls


@pytest.mark.parametrize(
    ("text", "names"),
    [
        (REQUEST, ("Shop", "Till")),
        (REQUEST.replace("Till", "Shop"), ()),
        (REQUEST.replace(", Till", ""), ()),
        ("Add a list to Shop, Till", ()),
    ],
)
def test_only_two_or_more_apps_named_in_the_form_count(
    text: str, names: tuple[str, ...]
) -> None:
    assert asked(text) == names


@pytest.mark.parametrize(
    ("names", "problem"),
    [
        (("Shop", "Till"), ""),
        (("Shop", "Nowhere"), "don't know these apps: Nowhere"),
        (("Shop", "Paper"), "no code settings for: Paper"),
        (("a", "b", "c", "d", "e"), "at most 4"),
    ],
)
def test_the_apps_of_a_request_are_checked(
    names: tuple[str, ...], problem: str
) -> None:
    found = problem_with(names, (SHOP, TILL, BARE))
    assert problem in found
    assert bool(found) == bool(problem)


CONTRACT = """## Calls
### `POST /api/ratings`
Offered by Shop, used by Till.

```json
{"request": {"visitId": "v1", "stars": 4}, "answer": {"saved": {"ratingId": "r1"}}}
```

### GET /api/names
No example yet.

## Order of release
Shop first.
"""


def test_the_fields_of_a_calls_example_are_read() -> None:
    found = examples(CONTRACT)

    assert list(found) == ["POST /api/ratings", "GET /api/names"]
    assert fields(found["POST /api/ratings"]) == {
        "visitId",
        "stars",
        "saved",
        "ratingId",
    }
    assert found["GET /api/names"] == []
    assert examples(CONTRACT.replace('"stars": 4', '"stars": '))[
        "POST /api/ratings"
    ] == [None]


def test_a_side_that_spells_a_field_its_own_way_is_sent_back(two: TwoApps) -> None:
    """The contract says `visitId`, and the tiny app's tests never mention it."""
    wanted = (
        "# Contract\n\n## Apps\n- Shop: the list.\n- Till: the list.\n\n## Calls\n"
        "### GET /api/list\n"
        '```json\n{"request": {"visitId": "v1"}, "answer": []}\n```\n'
        "\n## Old callers keep working\nNew.\n\n## Order of release\nShop, Till.\n"
    )
    two.play({"architect": [{"contract": wanted}]}, type="change", app="Shop")
    two.engine.start(RUN, REQUEST, RAVI, "a test")
    for _ in range(6):
        state = two.go()
        if state.step.name == "test-designer" or not state.waiting:
            break
        two.approve(state.waiting.what)

    problems = [
        p for a in state.attempts if a.agent == "test-designer" for p in a.problems
    ]
    assert any("field visitId of the example" in problem for problem in problems)


def test_the_documents_follow_what_a_person_says_about_one_of_the_apps(
    two: TwoApps,
) -> None:
    two.engine.start(RUN, REQUEST, RAVI, "a test")
    for gate in ("gate-1", "gate-2"):
        two.go()
        two.approve(gate)
    two.go()
    two.people.send_back(RUN, "gate-3", RAVI, "The newest comes first.")
    gates, state = finish(two)
    assert state.status == "done"
    assert gates.count("gate-4 Shop") == gates.count("gate-4 Till") == 1
    writers = [at for at, x in enumerate(state.route) if x.name == "design-writer"]
    # The second time is before the first app's last gate, and nothing new came later.
    assert len(writers) == 2
    after = state.route[writers[1] + 1]
    assert (after.name, after.app) == ("gate-4", "Shop")
    assert "- comments/gate-3-1.md" in two.last_seen("design-writer")["prompt"]
