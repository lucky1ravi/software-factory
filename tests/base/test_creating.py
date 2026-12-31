"""A new product's own app: asked for by a person, made by the workflow."""

from __future__ import annotations

import json
import shutil
import textwrap
from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import RAVI, REPO, RUN, Bench, write_apps

from factory import cli, creating
from factory.config import load_apps, load_factory
from factory.errors import NotAllowedError

ASKED = (
    "# Home loan calculator\n\n### What do you want?\n\nA calculator\n\n"
    "### Which app is it about?\n\n_No response_\n"
)
NAMED = (
    ASKED + "\n### New app name\n\nTrial Sums\n"
    "\n### New app kind\n\nOne web page, no server\n"
)


def test_the_form_can_name_the_new_app() -> None:
    assert creating.in_request(ASKED) is None
    named = creating.in_request(NAMED.replace("\n", "\r\n"))
    assert named == creating.Wanted("Trial Sums", "page")


@pytest.mark.parametrize("words", ["page Trial Sums", "public page Trial Sums"])
def test_every_new_app_is_public(words: str) -> None:
    assert creating.typed(words) == creating.Wanted("Trial Sums", "page")


def test_a_private_app_is_refused_rather_than_made_public() -> None:
    with pytest.raises(NotAllowedError, match="Every new app is public"):
        creating.typed("  Private   page   Trial Sums ")
    asked = f"{NAMED}\n\n### {creating.VISIBILITY_QUESTION}\n\nprivate"
    assert creating.in_request(asked) is None
    assert "visibility=public" in creating.not_made("a/b", "public")
    assert "empty private repository" in creating.not_made("a/b")


def test_a_new_app_can_be_of_any_kind() -> None:
    assert creating.wanted("any", "Night Loader").kind == "any"


@pytest.mark.parametrize(
    ("kind", "name", "problem"),
    [("phone", "Loans", "kind"), ("page", "../up", "3 to 40"), ("", "", "kind")],
)
def test_a_wrong_wish_is_refused(kind: str, name: str, problem: str) -> None:
    with pytest.raises(NotAllowedError, match=problem):
        creating.wanted(kind, name)


class Factory:
    """The first job of the workflow, with its files in one folder."""

    def __init__(self, bench: Bench, folder: Path) -> None:
        self.bench, self.folder = bench, folder
        self.home = bench.home
        shutil.copytree(
            REPO / "starters/page",
            self.home / "starters/page",
            ignore=shutil.ignore_patterns("node_modules", "dist", "reports"),
        )
        write_apps(self.home)
        # In the form that the real file has, which a new entry is added to.
        listed = self.home / ".factory" / "apps.yaml"
        apps = json.loads(listed.read_text(encoding="utf-8"))["apps"]
        body = textwrap.indent(yaml.safe_dump(apps, sort_keys=False), "  ")
        listed.write_text(f"apps:\n{body}", encoding="utf-8")

    def run(self, *words: str) -> dict[str, str]:
        """One `factory` command, and what it told the workflow."""
        outputs = self.folder / "outputs"
        outputs.unlink(missing_ok=True)
        settings = self.home / ".factory"
        places = ["--home", self.home, "--settings", settings]
        places += ["--records", self.bench.records.root]
        told = ["--message", self.folder / "message.md", "--outputs", outputs]
        assert cli.main([*map(str, places), *words, *map(str, told)]) == 0
        if not outputs.exists():
            return {}
        lines = outputs.read_text().splitlines()
        return dict(line.split("=", 1) for line in lines)

    def comment(self, body: str, by: str = RAVI) -> dict[str, str]:
        """A person writes on the run's issue."""
        user = {"login": by, "type": "User"}
        event: dict[str, Any] = {
            "issue": {"number": 42},
            "comment": {"body": body, "user": user},
        }
        (self.folder / "event.json").write_text(json.dumps(event))
        shutil.rmtree(self.folder / "new-app", ignore_errors=True)
        shutil.rmtree(self.folder / "step", ignore_errors=True)
        words = ["event", "issue_comment", str(self.folder / "event.json")]
        words += ["--out", str(self.folder / "step"), "--owner", "lucky1ravi"]
        return self.run(*words, "--new-app", str(self.folder / "new-app"))

    def created(self, made: str = "success", saved: str = "success") -> dict[str, str]:
        """What the workflow says after it tried to make the repository."""
        words = ["created", RUN, "Trial Sums", "lucky1ravi/trial-sums"]
        return self.run(*words, "--made", made, "--saved", saved)

    def message(self) -> str:
        return (self.folder / "message.md").read_text(encoding="utf-8")


def to_gate_2(bench: Bench, request: str) -> None:
    """A new product's run, up to the approval of its design."""
    bench.play({}, type="new_product", app=None)
    bench.engine.start(RUN, request, RAVI, "a test")
    bench.go()
    bench.approve("gate-1")
    assert bench.go().waiting.what == "gate-2"  # type: ignore[union-attr]


def waits_for_code(bench: Bench) -> Factory:
    to_gate_2(bench, ASKED)
    bench.approve("gate-2")
    bench.plan()
    state = bench.state()
    assert state.waiting and state.waiting.kind == "code" and state.app is None
    folder = bench.home.with_name("jobs")
    folder.mkdir()
    return Factory(bench, folder)


def test_a_person_has_the_app_made_and_the_run_goes_on(bench: Bench) -> None:
    factory = waits_for_code(bench)
    told = factory.comment("/new-app page Trial Sums")
    assert told["create"] == "lucky1ravi/trial-sums"
    assert told["create_name"] == "Trial Sums"
    assert told["has_step"] == "false"
    files = factory.folder / "new-app"
    assert "<title>Trial Sums</title>" in (files / "frontend/index.html").read_text(
        encoding="utf-8"
    )
    assert 'product        = "trial-sums"' in (
        files / "infra/example.tfvars"
    ).read_text(encoding="utf-8")
    home = factory.home
    apps = load_apps(load_factory(home), home / ".factory" / "apps.yaml")
    app = next(app for app in apps if app.name == "Trial Sums")
    assert (app.repo, app.about) == (told["create"], "Home loan calculator")
    assert app.code and app.code.java is None

    after = factory.created()
    assert after == {"wake": RUN}
    state = bench.state()
    assert (state.app, state.status) == ("Trial Sums", "ready")
    assert "is ready" in factory.message()


def test_the_new_app_looks_like_the_approved_prototype(bench: Bench) -> None:
    factory = waits_for_code(bench)
    parts = bench.records.folder(RUN) / "prototype/parts"
    parts.mkdir(parents=True, exist_ok=True)
    (parts / "9-start.js").write_text(
        'kit.app({ name: "Sums", mark: kit.icon("coin", 19), colour: "#0f766e" });'
    )
    factory.comment("/new-app page Trial Sums")
    css = factory.folder / "new-app/frontend/src/index.css"
    assert "--color-brand: #0f766e;" in css.read_text(encoding="utf-8")


def test_approving_the_design_makes_the_app_that_the_form_named(bench: Bench) -> None:
    to_gate_2(bench, NAMED)
    folder = bench.home.with_name("jobs")
    folder.mkdir()
    factory = Factory(bench, folder)
    told = factory.comment("/approve gate-2")
    assert told["create"] == "lucky1ravi/trial-sums"
    assert "You don't have to do anything" in factory.message()


def test_without_a_name_the_approval_only_waits(bench: Bench) -> None:
    to_gate_2(bench, ASKED)
    folder = bench.home.with_name("jobs")
    folder.mkdir()
    factory = Factory(bench, folder)
    told = factory.comment("/approve gate-2")
    assert "create" not in told
    assert "/new-app" in factory.message()


def test_only_an_approver_can_have_an_app_made(bench: Bench) -> None:
    factory = waits_for_code(bench)
    told = factory.comment("/new-app page Trial Sums", by="somebody")
    assert "create" not in told
    assert "Only lucky1ravi" in factory.message()


@pytest.mark.parametrize(
    ("made", "saved", "says"),
    [
        ("failure", "skipped", "APPS_TOKEN"),
        ("success", "failure", "refused the change"),
    ],
)
def test_when_it_fails_the_run_keeps_waiting_and_can_try_again(
    bench: Bench, made: str, saved: str, says: str
) -> None:
    factory = waits_for_code(bench)
    factory.comment("/new-app page Trial Sums")
    before = bench.state().waiting
    bench.clock.forward(minutes=5)
    assert factory.created(made, saved) == {}
    assert says in factory.message()
    state = bench.state()
    assert state.app is None and state.waiting and before
    # A later moment, so the app on screen lets the same press through again.
    assert state.waiting.since > before.since
    # The screen can say why, beside the button that tries again.
    assert says in state.waiting.note


def test_a_taken_name_is_explained(bench: Bench) -> None:
    factory = waits_for_code(bench)
    told = factory.comment("/new-app page PropertyOS")
    assert "create" not in told
    assert "already" in factory.message()


@pytest.mark.parametrize(
    ("words", "client", "visibility"),
    [
        ("/new-app page Trial Sums", False, "public"),
        # A client's work stays private.
        ("/new-app public page Trial Sums", True, "private"),
    ],
)
def test_who_can_see_the_new_repository(
    bench: Bench, words: str, client: bool, visibility: str
) -> None:
    factory = waits_for_code(bench)
    state = bench.state()
    state.client_work = client
    bench.records.save(state)
    told = factory.comment(words)
    assert told["create_visibility"] == visibility
    assert f"the {visibility} repository" in factory.message()
