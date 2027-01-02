"""The factory app: what it shows, what it sends, and who may reach it."""

from __future__ import annotations

import io
import json
import re
import shutil
import threading
from datetime import UTC, datetime, timedelta
from email.message import Message
from pathlib import Path
from typing import Any, cast
from urllib.error import HTTPError
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient

from factory.commands import carry_out, read_command
from factory.config import load_apps, load_factory
from factory.desk import connect
from factory.records import Records
from factory.state import Attempt, Event, RunState
from factory.web.api import (
    GUARD_HEADER,
    STATIC,
    Session,
    copy_to_keep,
    create_app,
)
from factory.web.decide import Decision, DecisionError, command_line, stop_all_line
from factory.web.demo import BRANCH, VIEWER, FakeRemote, demo_service
from factory.web.known import settings
from factory.web.reading import ROOT, Reader, Run
from factory.web.remote import AppRun, GitHub, Remote, RemoteError, _why
from factory.web.service import FACTORY_LOGIN, Conflict, NotFound, Service
from factory.web.views import documents, task_names, title_of

HOME = Path(__file__).resolve().parents[2]
HOST = "127.0.0.1:8765"
NOW = datetime(2026, 12, 23, 12, 0, tzinfo=UTC)
SCOPE = "0012-let-customers-move-their-token-to-later"
TODO = "0018-a-to-do-list-for-the-team"
PAPER = "0019-print-the-token-on-paper"
LOAN = "0017-home-loan-calculator"
ASK = "0014-send-a-reminder-before-an-appointment"
FIX = "0015-wrong-waiting-time-after-a-break"
STOPPED = "0011-rating-stars-on-the-board"
DONE = "0009-people-on-hold-keep-their-place"


@pytest.fixture
def service() -> Service:
    return demo_service(settings(HOME), lambda: NOW)


@pytest.fixture
def remote(service: Service) -> FakeRemote:
    assert isinstance(service.remote, FakeRemote)
    service.remote.answers = False
    return service.remote


@pytest.fixture
def client(service: Service) -> TestClient:
    app = create_app(Session(service), frozenset({HOST}))
    return TestClient(app, base_url=f"http://{HOST}")


def seen(service: Service, run_id: str) -> str:
    return str(service.run(run_id)["detail"].seen)


def sent(remote: FakeRemote, issue: int) -> list[str]:
    return [c.body for c in remote.comments(issue) if c.by == VIEWER]


def post(client: TestClient, path: str, body: dict[str, Any]) -> Any:
    return client.post(path, json=body, headers={GUARD_HEADER: "1"})


def test_home_shows_first_what_waits_for_a_person(client: TestClient) -> None:
    home = client.get("/api/home").json()
    waits = [ASK, TODO, SCOPE, PAPER]
    assert [r["id"] for r in home["runs"][:4]] == waits
    assert [r["id"] for r in home["runs"] if r["needs_you"]] == waits
    assert [s["issue"] for s in home["starting"]] == [16]
    assert home["busy"] == [15, 17]
    assert home["me"]["login"] == VIEWER and home["me"]["approver"]
    assert list(home["me"]["gates"]) == [f"gate-{n}" for n in range(5)]
    assert home["today_usd"] > 0 and home["day_usd"] == 5000
    assert home["warn_at"] == 0.8
    by_month = sum(month["usd"] for month in home["months"])
    assert by_month == pytest.approx(home["spent_usd"])
    assert sum(home["counts"].values()) >= len(home["runs"])


def test_a_starter_names_the_products_made_from_it(client: TestClient) -> None:
    starters = {one["id"]: one for one in client.get("/api/starters").json()}
    assert "Bill Splitter" in starters["page"]["products"]
    assert "Bench Tracker" in starters["web"]["products"]
    assert starters["any"]["products"] is None


def test_runs_are_searched_sorted_and_given_in_pages(client: TestClient) -> None:
    every = client.get("/api/runs").json()
    assert every["total"] > 2 and every["page"] == 0
    first = client.get("/api/runs?size=2&sort=issue&down=false").json()
    second = client.get("/api/runs?size=2&sort=issue&down=false&page=1").json()
    issues = [r["issue"] for r in first["rows"] + second["rows"]]
    assert issues == sorted(r["issue"] for r in every["rows"])[:4]
    # A page past the end gives the last one.
    assert client.get("/api/runs?size=2&page=99").json()["rows"]
    found = client.get("/api/runs?q=rating+STARS").json()
    assert [r["id"] for r in found["rows"]] == [STOPPED]
    assert client.get("/api/runs?state=done").json()["rows"][0]["id"] == DONE
    assert client.get("/api/runs?product=nothing").json()["total"] == 0
    whole = client.get("/api/runs?size=2&page=1&every=true").json()
    assert len(whole["rows"]) == whole["total"] == every["total"]


def test_each_product_is_summed_up(client: TestClient) -> None:
    (product,) = client.get("/api/products").json()
    every = client.get("/api/runs?size=100").json()["rows"]
    assert product["name"] == "smart-queue"
    assert product["needsYou"] == 3 and product["next"]["id"] == PAPER
    assert product["spentUsd"] == pytest.approx(
        sum(r["spent_usd"] for r in every if r["app"] == "smart-queue"), abs=0.01
    )


def test_a_new_start_reads_from_this_computer(tmp_path: Path) -> None:
    asked: list[str] = []

    class Once:
        def blob(self, sha: str) -> bytes:
            asked.append(sha)
            return b"text"

    sha = "a" * 40
    for _ in range(2):
        reader = Reader(cast(Remote, Once()), "factory-runs", cache=tmp_path / "c")
        assert reader.blob(sha) == b"text"
    assert asked == [sha]


def test_a_gate_offers_to_approve_and_to_send_back(service: Service) -> None:
    detail = service.run(SCOPE)["detail"]
    assert detail.actions.approve == "gate-1"
    assert detail.actions.send_back_to[0].agent == "product-analyst"
    assert not detail.actions.answer and not detail.actions.resume
    titles = {d.name: d.title for d in detail.documents}
    assert titles["02-prd.md"] == "Requirements"
    assert "state.json" not in titles
    assert [s.state for s in detail.steps][:8] == ["done"] * 7 + ["waiting"]


@pytest.mark.parametrize(
    ("name", "title"),
    [
        ("02-prd.md", "Requirements"),
        ("07-held-out.md", "Held-back tests"),
        ("07-held-out.patch", "Held-back tests (code)"),
        ("tasks/T-002/10-verification.yaml", "T-002: Independent check"),
        ("tasks/T-002/09-change.patch", "T-002: Code change"),
        ("11-change.patch", "Code change for the release"),
        ("merged/T-001.patch", "T-001: Merged code"),
        ("adr/1-keep-reasons-apart.md", "Decision 1: Keep reasons apart"),
        ("lessons/product-analyst.md", "Lessons for the Product analyst"),
        ("prototype/pictures/phone-ask-late.png", "Phone: ask late"),
        ("prototype/pictures/overview-2.png", "Overview 2"),
        ("tasks/T-1/screens/today-s-rooms-phone.png", "T-1: Today's rooms: on a phone"),
        ("industry.md", "Industry duties"),
        ("workflow.yaml", "Steps, limits and gates"),
        ("07-put-off.yaml", "Held-back tests for a later task"),
        ("12-change.patch", "Change of the app's own documents"),
        ("comments/gate-1-1.md", "1. Sent back at Gate 1"),
        ("comments/again-2.md", "2. Advice for the agent"),
        ("comments/change-3.md", "3. Change of the request"),
        ("earlier-work.md", "What was built before"),
        ("runs/0186-a-bench/02-prd.md", "Request 186: Requirements"),
        ("runs/0186-a-bench/T-001.patch", "Request 186: T-001: Merged code"),
        ("documents/database-design.md", "Database design"),
        ("something-new.txt", "something-new.txt"),
    ],
)
def test_a_file_has_a_name_that_a_person_can_read(name: str, title: str) -> None:
    assert title_of(name) == title


def test_someone_else_may_only_look(service: Service, remote: FakeRemote) -> None:
    remote.login = "somebody-else"
    actions = service.run(SCOPE)["detail"].actions
    assert actions.approve is None and actions.send_back is None
    assert not actions.stop and not actions.limit
    with pytest.raises(DecisionError):
        service.stop_all("no")


@pytest.mark.parametrize(
    ("run_id", "expected"),
    [(ASK, "answer"), (STOPPED, "resume"), (FIX, "stop")],
)
def test_each_run_offers_what_fits(
    service: Service, run_id: str, expected: str
) -> None:
    assert getattr(service.run(run_id)["detail"].actions, expected)


def test_a_finished_run_offers_nothing(service: Service) -> None:
    actions = service.run(DONE)["detail"].actions
    assert actions.approve is None and not actions.stop and not actions.limit


def test_what_was_decided_goes_along_with_an_approval(
    service: Service, remote: FakeRemote
) -> None:
    text = "Who can join?\nAnyone."
    seen = service.run(SCOPE)["detail"].seen
    service.decide(SCOPE, Decision("approve", text, gate="gate-1"), seen)
    assert sent(remote, 12) == ["/approve gate-1 Who can join? Anyone."]


def test_approve_is_sent_once(service: Service, remote: FakeRemote) -> None:
    decision = Decision("approve", gate="gate-1")
    mark = seen(service, SCOPE)
    service.decide(SCOPE, decision, mark)
    with pytest.raises(Conflict, match="already"):
        service.decide(SCOPE, decision, mark)
    assert sent(remote, 12) == ["/approve gate-1"]


def test_what_the_factory_refused_can_be_sent_again(
    service: Service, remote: FakeRemote
) -> None:
    decision = Decision("approve", gate="gate-1")
    mark = seen(service, SCOPE)
    service.decide(SCOPE, decision, mark)
    remote.say(12, FACTORY_LOGIN, "There is no pull request yet.", NOW.isoformat())
    service.decide(SCOPE, decision, mark)
    assert sent(remote, 12) == ["/approve gate-1"] * 2
    with pytest.raises(Conflict, match="already"):
        service.decide(SCOPE, decision, mark)


def test_a_gate_approved_in_the_review_is_not_approved_again(
    service: Service, remote: FakeRemote
) -> None:
    mark = seen(service, SCOPE)
    service.decide(SCOPE, Decision("approve", "decided: x", gate="gate-1"), mark)
    with pytest.raises(Conflict, match="already"):
        service.decide(SCOPE, Decision("approve", gate="gate-1"), mark)
    assert sent(remote, 12) == ["/approve gate-1 decided: x"]


@pytest.mark.parametrize(
    ("note", "headline"),
    [
        ("1. How long?\n2. How? (suggested: Email)", "Has 2 questions for you"),
        ("1. How long?", "Has a question for you"),
        ("Tell me more about it.", "Has a question for you"),
    ],
)
def test_a_run_says_how_many_questions_it_has(
    service: Service, remote: FakeRemote, note: str, headline: str
) -> None:
    path = f"{ROOT}{ASK}/state.json"
    state = json.loads(remote.files[path])
    state["waiting"]["note"] = note
    remote.files[path] = json.dumps(state).encode()
    service.reader.snapshot(fresh=True)
    assert service.run(ASK)["detail"].summary.headline == headline


def test_a_gate_can_be_approved_again_after_its_merge_failed(
    service: Service, remote: FakeRemote
) -> None:
    first = Decision("approve", "decided: x", gate="gate-3")
    service.decide(PAPER, first, seen(service, PAPER))
    path = f"{ROOT}{PAPER}/state.json"
    state = json.loads(remote.files[path])
    later = (NOW + timedelta(minutes=1)).isoformat()
    state["waiting"] |= {"since": later, "note": "GitHub refused it."}
    remote.files[path] = json.dumps(state).encode()
    service.reader.snapshot(fresh=True)
    found = service.run(PAPER)["detail"]
    assert found.question == "GitHub refused it."
    assert found.summary.headline.startswith("The merge didn't work")
    service.decide(PAPER, Decision("approve", gate="gate-3"), found.seen)
    assert sent(remote, 19) == ["/approve gate-3 decided: x", "/approve gate-3"]


def test_a_later_gate_shows_what_is_new_there(service: Service) -> None:
    detail = service.run(PAPER)["detail"]
    # A person approved with the first two, in the design and in task 1.
    faults = detail.review.faults
    assert [one.new for one in faults] == [False, False, True, True]
    # Two agents reported the third one, and a person sees the words of both.
    assert [len(one.texts) for one in faults] == [1, 1, 2, 1]
    assert faults[2].also[0].startswith("If a service has a long name")
    assert detail.pull.endswith("/pull/42") and len(detail.pulls) == 2


def test_a_decision_on_an_old_picture_is_refused(
    service: Service, remote: FakeRemote
) -> None:
    mark = seen(service, SCOPE)
    path = f"{ROOT}{SCOPE}/state.json"
    remote.files[path] = remote.files[path].replace(b"02-prd.md-1", b"02-prd.md-9")
    with pytest.raises(Conflict, match="moved on"):
        service.decide(SCOPE, Decision("approve", gate="gate-1"), mark)
    assert sent(remote, 12) == []


def test_stopping_needs_no_fresh_picture(service: Service, remote: FakeRemote) -> None:
    service.decide(SCOPE, Decision("stop", "not needed"), "old")
    assert sent(remote, 12) == ["/stop not needed"]


def test_a_reason_never_stops_every_run() -> None:
    line = command_line(Decision("stop", "all of it is wrong"))
    assert line == "/stop Reason: all of it is wrong"


@pytest.mark.parametrize(
    "decision",
    [
        Decision("send-back", "", "gate-1"),
        Decision("approve", gate="gate-1 and more"),
        Decision("answer", "   "),
        Decision("resume", "two words"),
        Decision("limit", "lots"),
    ],
)
def test_what_is_missing_or_odd_is_not_sent(decision: Decision) -> None:
    with pytest.raises(DecisionError):
        command_line(decision)


def test_the_factory_accepts_every_command_of_the_app(
    service: Service, remote: FakeRemote, tmp_path: Path
) -> None:
    known = service.settings
    records = Records(tmp_path)
    for path, data in remote.files.items():
        target = tmp_path / path.removeprefix(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    people = connect(known.factory, known.workflow, known.apps, records).people

    def run(run_id: str, line: str) -> str:
        command = read_command(line)
        assert command is not None
        return carry_out(people, run_id, VIEWER, command)

    to = "product-analyst"
    back = Decision("send-back", "Say what a full queue does.\nTwice.", "gate-1", to)
    assert "Sent back to agent 2" in run(SCOPE, command_line(back))
    assert "Thanks" in run(ASK, command_line(Decision("answer", "1: 3 hours")))
    assert "US$60" in run(STOPPED, command_line(Decision("limit", "60")))
    assert "goes on" in run(STOPPED, command_line(Decision("resume")))
    run(STOPPED, command_line(Decision("stop", "all done")))
    assert records.stop_order() is None
    assert "Everything is stopped" in run(STOPPED, stop_all_line("tea"))
    assert "go on" in run(STOPPED, "/resume all")


def test_the_factory_accepts_an_approval(
    service: Service, remote: FakeRemote, tmp_path: Path
) -> None:
    known = service.settings
    for path, data in remote.files.items():
        target = tmp_path / path.removeprefix(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    records = Records(tmp_path)
    people = connect(known.factory, known.workflow, known.apps, records).people
    command = read_command(command_line(Decision("approve", gate="gate-1")))
    assert command is not None
    assert "approved Gate 1" in carry_out(people, SCOPE, VIEWER, command)


def test_only_files_of_the_run_can_be_read(service: Service) -> None:
    document = service.file(SCOPE, "02-prd.md")
    assert document["kind"] == "markdown"
    # A printed copy says which version it is, and who approved it.
    labels = [label for label, _ in document["control"]]
    assert labels[:3] == ["Document", "Version", "Status"]
    assert service.file(SCOPE, "prototype/index.html")["kind"] == "page"
    for name in ("../state.json", "nothing.md", "/etc/passwd"):
        with pytest.raises(NotFound):
            service.file(SCOPE, name)


def test_a_document_comes_with_its_drawings_as_pictures(service: Service) -> None:
    document = service.file(LOAN, "documents/architecture.md")
    assert "```mermaid" not in document["content"]
    said = "![The numbers a customer types never leave the phone](drawing-1 "
    assert said in document["content"]
    assert set(document["pictures"]) == {"drawing-1", "drawing-colours"}
    for picture in document["pictures"].values():
        assert picture.startswith("data:image/svg+xml;base64,")
    # A document without a drawing has no pictures, and its text is as it was written.
    plain = service.file(LOAN, "documents/database-design.md")
    assert plain["pictures"] == {}
    assert plain["content"].startswith("# Database design\n\n## The tables\n")


def test_all_design_documents_come_in_one_package(client: TestClient) -> None:
    answer = client.get(f"/api/runs/{LOAN}/design-documents")
    assert answer.headers["content-type"] == "application/zip"
    assert "Design%20documents.zip" in answer.headers["content-disposition"]
    with ZipFile(io.BytesIO(answer.content)) as package:
        names = package.namelist()
        assert [name.split(" - ")[1][:9] for name in names] == [
            "Solution ",
            "Architect",
            "Database ",
            "Data prot",
        ]
        one = package.read(names[0])
    # One alone is the same formal document, with a cover and a place to sign.
    path = f"/api/runs/{LOAN}/word?name=documents/solution-design.md"
    assert _words(client.get(path).content) == _words(one)
    assert "About this document" in _words(one)
    assert client.get(f"/api/runs/{PAPER}/design-documents").status_code == 404


def test_the_documents_stand_as_a_client_reads_them(client: TestClient) -> None:
    listed = client.get(f"/api/runs/{LOAN}").json()["detail"]["documents"]
    formal = [one["title"] for one in listed if one["group"] == "Design documents"]
    assert formal == [
        "Solution design",
        "Architecture",
        "Database design",
        "Data protection and security",
    ]


def _words(word: bytes) -> str:
    with ZipFile(io.BytesIO(word)) as file:
        return re.sub(r"<[^>]+>", " ", file.read("word/document.xml").decode())


def test_an_older_request_offers_to_write_them(
    client: TestClient, service: Service, remote: FakeRemote
) -> None:
    assert service.run(PAPER)["detail"].actions.documents
    assert not service.run(LOAN)["detail"].actions.documents
    assert not service.run(SCOPE)["detail"].actions.documents
    wanted = {"command": "documents", "seen": seen(service, PAPER)}
    assert post(client, f"/api/runs/{PAPER}/decision", wanted).status_code == 200
    assert sent(remote, 19)[-1].startswith("/documents")


def test_a_prototype_is_shut_off_from_the_app(client: TestClient) -> None:
    page = client.get(f"/preview/{SCOPE}", params={"name": "prototype/index.html"})
    rules = page.headers["content-security-policy"]
    assert rules.startswith("sandbox allow-scripts; default-src 'none';")
    assert "allow-same-origin" not in rules and "Token A-42" in page.text
    other = client.get(f"/preview/{SCOPE}", params={"name": "02-prd.md"})
    assert other.status_code == 404
    home = client.get("/api/home").headers["content-security-policy"]
    assert "script-src 'self';" in home


def test_a_request_is_opened_and_then_labelled(
    service: Service, remote: FakeRemote
) -> None:
    number = service.request("Export as CSV", "Managers want the list.", "", "May")
    issue = remote.issues("factory")[0]
    assert (issue.number, issue.labels) == (number, ("factory",))
    assert issue.body == (
        "### What do you want?\n\nManagers want the list.\n\n"
        "### Which app is it about?\n\n_No response_\n\n"
        "### When do you need it?\n\nMay"
    )
    with pytest.raises(DecisionError):
        service.request("Export", "More.", "no-such-app", "")


def test_alerts_and_tickets(service: Service, remote: FakeRemote) -> None:
    service.alerts("smart-queue", "- the board is blank")
    assert remote.started == [
        ("operate.yml", {"app": "smart-queue", "signals": "- the board is blank"})
    ]
    assert [t["issue"] for t in service.tickets()] == [13]
    service.work_on(13)
    assert service.tickets()[0]["taken"]
    with pytest.raises(NotFound):
        service.work_on(12)


def test_a_new_repository_has_no_runs(service: Service) -> None:
    service.reader.branch = f"not-{BRANCH}"
    assert service.home()["runs"] == []


def test_other_sites_cannot_use_the_app(client: TestClient) -> None:
    body = {"reason": ""}
    assert client.post("/api/stop-all", json=body).status_code == 403
    wrong_origin = {GUARD_HEADER: "1", "Origin": "https://evil.example"}
    answer = client.post("/api/stop-all", json=body, headers=wrong_origin)
    assert answer.status_code == 403
    other_name = client.get("/api/home", headers={"Host": "evil.example"})
    assert other_name.status_code == 403


def test_mistakes_come_back_as_plain_words(client: TestClient) -> None:
    missing = client.get("/api/runs/0099-none")
    assert (missing.status_code, missing.json()) == (
        404,
        {"error": "There is no such run."},
    )
    empty = post(client, "/api/requests", {"title": "", "want": ""})
    assert empty.status_code == 422
    moved = post(
        client,
        f"/api/runs/{SCOPE}/decision",
        {"command": "approve", "gate": "gate-1", "seen": "old"},
    )
    assert moved.status_code == 409


def test_without_a_token_only_setup_answers() -> None:
    app = create_app(Session(None), frozenset({HOST}))
    client = TestClient(app, base_url=f"http://{HOST}")
    assert client.get("/api/setup").json() == {
        "ready": False,
        "problem": "",
        "web": False,
    }
    assert client.get("/api/home").status_code == 401


def test_the_built_screens_are_complete() -> None:
    """The app must run without Node, so what the page asks for has to be there."""
    page = (STATIC / "index.html").read_text(encoding="utf-8")
    wanted = re.findall(r'(?:src|href)="/(assets/[^"]+)"', page)
    assert wanted
    assert all((STATIC / name).is_file() for name in wanted)


def test_waiting_lessons_come_first(client: TestClient) -> None:
    lessons = client.get("/api/lessons").json()
    assert [(x["id"], x["status"]) for x in lessons] == [
        ("L1", "waiting"),
        ("L2", "approved"),
        ("L3", "approved"),
    ]
    assert lessons[2]["test"] == "failed"
    assert "Product Analyst" in lessons[0]["agent_title"]


def test_approving_a_lesson_writes_on_its_runs_issue(
    service: Service, remote: FakeRemote
) -> None:
    service.decide_lesson("L1", True, "One clear rule.", True)
    assert sent(remote, 12) == ["/lesson approve L1 --all One clear rule."]
    with pytest.raises(Conflict):
        service.decide_lesson("L1", True, "One clear rule.", True)


def test_only_an_approver_decides_about_lessons(
    service: Service, remote: FakeRemote
) -> None:
    remote.login = "somebody-else"
    with pytest.raises(DecisionError):
        service.decide_lesson("L1", False, "", False)


def test_feedback_names_an_agent_that_worked(
    service: Service, remote: FakeRemote
) -> None:
    service.feedback(SCOPE, False, "product-analyst", "Too\nlong")
    assert sent(remote, 12) == ["/wrong product-analyst: Too long"]
    with pytest.raises(DecisionError):
        service.feedback(SCOPE, True, "builder", "Nice")


def test_files_are_fetched_together_and_each_once() -> None:
    both = threading.Barrier(2, timeout=5)
    asked: list[str] = []

    class Slow:
        def blob(self, sha: str) -> bytes:
            asked.append(sha)
            both.wait()  # Ends only if the two are under way at once.
            return sha.encode()

    reader = Reader(cast(Remote, Slow()), "factory-runs")
    reader.fetch(["a", "b", "a"])

    assert sorted(asked) == ["a", "b"]
    assert reader.blob("a") == b"a"


def test_github_saying_too_often_is_not_called_a_missing_right() -> None:
    said = json.dumps({"message": "API rate limit exceeded for user ID 1."})
    error = HTTPError("u", 403, "Forbidden", Message(), io.BytesIO(said.encode()))

    assert _why(error).startswith("GitHub's limit for this hour is used up.")


def test_a_monitor_can_ask_whether_the_app_is_up() -> None:
    hosts = frozenset({HOST})
    client = TestClient(create_app(Session(None), hosts), base_url=f"http://{HOST}")

    assert client.get("/api/health").json() == {"ok": True}


def test_an_approver_switches_a_known_mistake(
    client: TestClient, remote: FakeRemote
) -> None:
    listed = client.get("/api/known-mistakes").json()
    assert all(one["on"] for one in listed)

    assert post(client, "/api/known-mistakes/K1", {"on": False}).status_code == 200

    lines = [c.body for said in remote.said.values() for c in said]
    assert lines.count("/known off K1") == 1
    assert post(client, "/api/known-mistakes/K1", {"on": False}).status_code == 409
    assert post(client, "/api/known-mistakes/K1", {"on": True}).status_code == 409
    assert post(client, "/api/known-mistakes/K999", {"on": False}).status_code == 404


def test_the_screen_shows_what_is_switched_off(
    client: TestClient, remote: FakeRemote
) -> None:
    remote.files[ROOT + "known-off.json"] = b'{"K1": {"by": "a", "at": "b"}}'

    listed = {one["id"]: one for one in client.get("/api/known-mistakes").json()}

    assert not listed["K1"]["on"] and listed["K2"]["on"]


def finished(remote: FakeRemote, number: int, usd: float, hours: int) -> None:
    """Keep one finished run of medium size."""
    start = NOW.isoformat()
    end = (NOW + timedelta(hours=hours)).isoformat()
    attempt = Attempt(
        agent="builder",
        position=0,
        token="t",
        started_at=start,
        limit_usd=50,
        limit_seconds=1800,
        ended_at=(NOW + timedelta(minutes=10)).isoformat(),
        usd=usd,
        outcome="passed",
    )
    state = RunState(
        run_id=f"{number:04d}-done",
        started_by=VIEWER,
        started_at=start,
        source="",
        limit_usd=40,
        limit_hours=6,
        route=[],
        status="done",
        size="M",
        attempts=[attempt],
        log=[Event(end, VIEWER, "finished")],
    )
    remote.put(state, {})


def test_the_estimate_comes_from_finished_runs_only(
    client: TestClient, remote: FakeRemote
) -> None:
    remote.files.clear()
    finished(remote, 1, 2.0, 1)
    finished(remote, 2, 9.0, 5)
    two = {row["size"]: row for row in client.get("/api/estimate").json()}
    assert two["M"]["runs"] == 2 and two["M"]["past"] is None


def test_the_estimate_shows_the_middle_and_the_range(
    client: TestClient, remote: FakeRemote
) -> None:
    remote.files.clear()
    for number, (usd, hours) in enumerate([(2.0, 1), (9.0, 30), (4.0, 3)], 1):
        finished(remote, number, usd, hours)

    rows = {row["size"]: row for row in client.get("/api/estimate").json()}

    assert rows["M"]["past"] == {
        "usd": 4.0,
        "usd_low": 2.0,
        "usd_high": 9.0,
        "agent_minutes": 10,
        "hours": 3.0,
    }
    assert rows["S"] == {
        "size": "S",
        "runs": 0,
        "limit_usd": 150,
        "limit_hours": 24,
        "past": None,
    }


def test_the_screen_says_what_changed_since_the_last_decision() -> None:
    def tried(number: int, hour: int, files: dict[str, str]) -> Attempt:
        at = (NOW + timedelta(hours=hour)).isoformat()
        return Attempt(
            "product-analyst", number, "t", at, 3, 60, ended_at=at, files=files
        )

    state = RunState(
        run_id="0001-x",
        started_by=VIEWER,
        started_at=NOW.isoformat(),
        source="",
        limit_usd=5,
        limit_hours=1,
        route=[],
        status="waiting",
        attempts=[
            tried(0, 1, {"02-brief.md": "a", "02-prd.md": "b"}),
            tried(1, 3, {"02-brief.md": "c", "03-spec-review.md": "d"}),
        ],
    )
    run = Run(state, dict.fromkeys(state.files, "sha"), "x")

    first = {doc.name: doc.since for doc in documents(run)}
    decided = (NOW + timedelta(hours=2)).isoformat()
    state.log.append(Event(decided, VIEWER, "sent gate-1 back to product-analyst"))
    again = {doc.name: doc.since for doc in documents(run)}

    assert set(first.values()) == {""}
    assert again == {
        "02-brief.md": "changed",
        "02-prd.md": "same",
        "03-spec-review.md": "new",
    }


QUEUE = {
    "name": "Clinic Desk",
    "repo": "someone/clinic-desk",
    "about": "Bookings for a small clinic: 'today' and later",
    "today": "Patients book a time.\r\nStaff see the list.",
    "rules": ["python"],
    "personal_data": True,
}


def test_connecting_an_app_writes_it_on_a_branch_of_its_own(
    client: TestClient, remote: FakeRemote, tmp_path: Path
) -> None:
    answer = post(client, "/api/apps", QUEUE)

    assert answer.json()["url"].endswith("master...connect/clinic-desk")
    written = remote.branches["connect/clinic-desk"]
    shutil.copytree(HOME / ".factory", tmp_path / ".factory")
    for name, data in written.items():
        (tmp_path / name).write_bytes(data)
    apps = load_apps(load_factory(HOME), tmp_path / ".factory" / "apps.yaml")
    added = apps[-1]
    assert (added.name, added.repo, added.about) == (
        "Clinic Desk",
        "someone/clinic-desk",
        QUEUE["about"],
    )
    assert [rule.stem for rule in added.rules] == ["every-language", "python"]
    assert added.map is not None and "Staff see the list." in added.map.read_text()
    assert remote.branches["master"].keys() == {".factory/apps.yaml"}


def test_the_same_app_is_not_written_twice(client: TestClient) -> None:
    assert post(client, "/api/apps", QUEUE).status_code == 200

    again = post(client, "/api/apps", QUEUE)

    assert again.status_code == 409 and "connect/clinic-desk" in again.json()["error"]


@pytest.mark.parametrize(
    ("change", "why"),
    [
        ({"name": "Smart Queue"}, "already"),
        ({"repo": "lucky1ravi/property"}, "uses that repository"),
        ({"repo": "not a repository"}, "owner/name"),
        ({"name": "x/../y"}, "letters, numbers"),
        ({"today": "  "}, "does today"),
        ({"rules": ["cobol"]}, "no coding rules"),
        ({"health": "http://a.example"}, "https://"),
        ({"consent": "a mail"}, "Name the client"),
    ],
)
def test_a_wrong_app_is_not_written(
    client: TestClient, remote: FakeRemote, change: dict[str, Any], why: str
) -> None:
    answer = post(client, "/api/apps", {**QUEUE, **change})

    assert answer.status_code == 422 and why in answer.json()["error"]
    assert remote.uploaded == []


def test_a_clients_app_is_not_written_into_a_public_repository(
    client: TestClient, remote: FakeRemote
) -> None:
    remote.is_private = False

    answer = post(client, "/api/apps", {**QUEUE, "client": "Acme"})

    assert answer.status_code == 422 and "public" in answer.json()["error"]
    assert remote.uploaded == []
    assert client.get("/api/connect").json()["private"] is False


def test_only_an_approver_connects_an_app(
    client: TestClient, remote: FakeRemote
) -> None:
    remote.login = "somebody"

    assert post(client, "/api/apps", QUEUE).status_code == 422
    assert remote.uploaded == []


def test_a_command_typed_into_the_box_is_not_written_twice() -> None:
    assert command_line(Decision("answer", "/answer ok")) == "/answer ok"
    assert (
        command_line(Decision("answer", "/answer /answer 1: yes")) == "/answer 1: yes"
    )
    assert command_line(Decision("again", "/again")) == "/again"
    assert command_line(Decision("change", "/changes to the list")) == (
        "/change /changes to the list"
    )


def test_a_downloaded_prototype_keeps_its_own_rules(client: TestClient) -> None:
    found = client.get(
        f"/api/runs/{SCOPE}/prototype", params={"name": "prototype/index.html"}
    )
    assert found.headers["content-disposition"].startswith("attachment;")
    assert found.headers["content-security-policy"].startswith("sandbox")
    assert "default-src 'none'" in found.text
    other = client.get(f"/api/runs/{SCOPE}/prototype", params={"name": "02-prd.md"})
    assert other.status_code == 404


@pytest.mark.parametrize(
    "page",
    [
        "<!DOCTYPE html>\n<html><script>x()</script></html>",
        "\ufeff<!-- made by an agent -->\n<!doctype html><script>x()</script>",
        "<script>x()</script>",
        "<html><script>x()</script><head></head></html>",
    ],
)
def test_the_rules_come_before_anything_the_page_runs(page: str) -> None:
    copy = copy_to_keep(page)
    assert copy.index("Content-Security-Policy") < copy.index("<script>")
    assert copy.lstrip("\ufeff").lower().startswith(("<!doctype", "<!-- made"))


def test_sources_have_names_a_person_can_read() -> None:
    assert title_of("00-sources.md") == "What you attached"
    assert title_of("sources/S1.md") == "Source S1"


def test_a_request_can_name_the_new_app_it_wants(
    service: Service, remote: FakeRemote
) -> None:
    service.request("Loans", "A calculator.", "", "", new_app=("page", "Loan  Desk"))
    body = remote.issues("factory")[0].body
    assert body.endswith(
        "### New app name\n\nLoan Desk\n\n### New app kind\n\nOne web page, no server"
    )
    for wrong in (("page", "PropertyOS"), ("page", "x"), ("phone", "Desk")):
        with pytest.raises(DecisionError):
            service.request("Loans", "A calculator.", "", "", new_app=wrong)


def test_a_request_can_name_two_apps_in_the_order_of_work(
    service: Service, remote: FakeRemote
) -> None:
    apps = ["smart-queue", "Loan Calculator"]
    service.request("Rates", "Show the rate.", "", "", apps=apps)
    body = remote.issues("factory")[0].body
    assert "### Which app is it about?\n\nsmart-queue\n" in body
    assert body.endswith(
        "### Which apps does it change?\n\nsmart-queue, Loan Calculator"
    )
    for wrong, problem in (
        (["smart-queue"], "at least two"),
        (["smart-queue", "smart-queue"], "at least two"),
        (["smart-queue", "PropertyOS"], "no code settings for: PropertyOS"),
    ):
        with pytest.raises(DecisionError, match=problem):
            service.request("Rates", "Show the rate.", "", "", apps=wrong)


def test_a_run_for_two_apps_says_whose_each_thing_is() -> None:
    state = RunState(
        "0030-rates", "lucky1ravi", NOW.isoformat(), "a test", 40.0, 6.0, []
    )
    state.apps = ["smart-queue", "Loan Calculator"]
    names = (
        "02-prd.md",
        "05-contract.md",
        "apps/loan-calculator/07-test-plan.md",
    )
    run = Run(state, {name: name for name in names}, "Rates")
    titles = {one.name: one.title for one in documents(run)}
    assert titles["05-contract.md"] == "Contract between the apps"
    assert titles["apps/loan-calculator/07-test-plan.md"].startswith(
        "Loan Calculator: "
    )


@pytest.mark.parametrize(
    ("in_tasks", "release_check"), [(True, "Release"), (False, "Build")]
)
def test_documents_are_grouped_by_stage(in_tasks: bool, release_check: str) -> None:
    state = RunState(
        "0030-rates", "lucky1ravi", NOW.isoformat(), "a test", 40.0, 6.0, []
    )
    stages = {
        "00-request.md": "Scope",
        "00-answers.md": "Scope",
        "02-prd.md": "Scope",
        "sources/1.md": "Scope",
        "04-prototype-notes.md": "Design",
        "adr/1-one-container.md": "Design",
        "documents/architecture.md": "Design documents",
        "08-tasks.yaml": "Build",
        "10-verification.yaml": release_check,
        "11-release-plan.md": "Release",
        "12-handover.md": "Docs",
    }
    names = [*stages, *(["tasks/T-001/09-build-log.md"] if in_tasks else [])]
    run = Run(state, {name: name for name in names}, "Rates")
    groups = {one.name: one.group for one in documents(run)}
    assert groups == stages | (
        {"tasks/T-001/09-build-log.md": "Build"} if in_tasks else {}
    )
    # The request came before the answers, whatever the alphabet says.
    assert list(groups)[:3] == ["00-request.md", "00-answers.md", "02-prd.md"]


def test_an_app_that_the_factory_added_shows_before_an_update(
    service: Service, remote: FakeRemote
) -> None:
    listed = b"apps:\n  - name: Loan Desk\n    about: Loans\n    code: {}\n"
    remote.branches["master"] = {".factory/apps.yaml": listed}
    apps = {app["name"]: app for app in service.apps()}
    assert apps["Loan Desk"]["has_code"] is True
    assert "PropertyOS" in apps


def test_the_create_button_sends_the_kind_and_the_name() -> None:
    line = command_line(Decision("new-app", "page Loan Calculator"))
    assert line == "/new-app page Loan Calculator"
    with pytest.raises(DecisionError, match="Every new app is public"):
        command_line(Decision("new-app", "private page Loan Calculator"))
    with pytest.raises(DecisionError, match="3 to 40"):
        command_line(Decision("new-app", "page ../up"))


def test_a_building_run_names_its_tasks_and_since_when(service: Service) -> None:
    detail = service.run("0017-home-loan-calculator")["detail"]
    assert [task.id for task in detail.tasks][:2] == ["T-001", "T-002"]
    assert detail.tasks[1].title == "Work out the monthly payment"
    working = [step for step in detail.steps if step.since]
    assert [(step.label, step.task) for step in working] == [("Builder", "T-002")]


@pytest.mark.parametrize("text", ["", "tasks: [{id: T-001}]", ": :", "- a list"])
def test_a_task_file_that_cannot_be_read_names_no_task(text: str) -> None:
    assert task_names(text) == ()


def test_a_public_factory_is_said_so_on_the_first_screens(
    client: TestClient, remote: FakeRemote
) -> None:
    assert client.get("/api/home").json()["public"] is False
    remote.is_private = False
    assert client.get("/api/home").json()["public"] is True


def test_a_run_without_an_app_brings_what_the_form_asked_for(
    service: Service, remote: FakeRemote
) -> None:
    path = f"{ROOT}{SCOPE}/state.json"
    state = json.loads(remote.files[path])
    state["app"] = None
    state["waiting"] = {
        "kind": "code",
        "what": "test-designer",
        "since": state["waiting"]["since"],
    }
    remote.files[path] = json.dumps(state).encode()
    remote.files[f"{ROOT}{SCOPE}/00-request.md"] = (
        b"# Todo\n\n### New app name\n\nTodo list\n\n"
        b"### New app kind\n\nOne web page, no server\n"
    )
    service.reader.snapshot(fresh=True)
    detail = service.run(SCOPE)["detail"]
    assert detail.actions.create_app
    assert (detail.new_app.name, detail.new_app.kind) == ("Todo list", "page")


def test_releases_are_read_from_each_app_that_can_release(
    service: Service, remote: FakeRemote, client: TestClient
) -> None:
    repo = next(a.repo for a in service.settings.apps if a.name == "Todo list") or ""
    title = f"Release {'a' * 40} to staging"
    remote.released[repo, "release.yml"] = [AppRun(title, "success", "2026-12-24")]

    found = client.get("/api/releases").json()

    # Apps with no release workflow are left out.
    assert [one["name"] for one in found] == ["Todo list"]
    assert found[0]["where"]["staging"]["version"] == "a" * 7


def test_an_app_shows_every_release_it_has_had(
    service: Service, remote: FakeRemote, client: TestClient
) -> None:
    repo = next(a.repo for a in service.settings.apps if a.name == "Todo list") or ""
    old, new = "a" * 40, "b" * 40
    remote.released[repo, "release.yml"] = [
        AppRun(f"Release {new} to production", "", "2026-12-26", "https://x/3"),
        AppRun(f"Release {new} to staging", "failure", "2026-12-25"),
        AppRun("Release", "success", "2026-12-24"),
        AppRun(f"Release {old} to staging", "success", "2026-12-23"),
        AppRun(f"Release {old} to staging", "failure", "2026-12-22"),
    ]
    remote.released[repo, "uat.yml"] = [AppRun(f"UAT passed {old}", "success", "")]

    found = client.get("/api/releases/Todo%20list").json()

    assert found["releasable"] and not found["more"]
    assert [(r["environment"], r["result"], r["uat"]) for r in found["rows"]] == [
        ("production", "under way", ""),
        ("staging", "failed", ""),
        ("staging", "released", "passed"),
        # A release that failed was never signed off, whatever a later one of it was.
        ("staging", "failed", ""),
    ]
    assert client.get("/api/releases/smart-queue").json()["releasable"] is False


def test_releases_the_key_may_not_read_say_so(
    service: Service, remote: FakeRemote, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_: str) -> None:
        raise RemoteError(403, "no")

    monkeypatch.setattr(remote, "app_runs", refuse)

    assert {one["readable"] for one in service.releases()} == {False}
    assert service.releases()


def test_starter_fixes_are_asked_for_an_app_made_from_one(
    service: Service, remote: FakeRemote
) -> None:
    service.starter_update("Bench Tracker")
    assert remote.started == [("starter-update.yml", {"app": "Bench Tracker"})]
    with pytest.raises(DecisionError, match="wasn't made from a starter"):
        service.starter_update("smart-queue")


PLANNED = """modules:
  - {id: M1, name: Sign-in, release: 1, depends_on: [], request: Add sign-in.}
  - {id: M2, name: Positions, release: 1, depends_on: [M1], request: Add positions.}
  - {id: M3, name: Bench, release: 1, depends_on: [M2], request: Add the bench.}
"""


def planned(remote: FakeRemote, approved: bool = True) -> None:
    """A product plan, the run that wrote it, and a finished run of its first module."""

    def put(run_id: str, title: str, status: str, more: dict[str, str]) -> None:
        state = RunState(run_id, "me", "2026-12-23T10:00:00+00:00", "test", 40, 360, [])
        state.status, state.app = status, "Bench Tracker"  # type: ignore[assignment]
        files = {"state.json": json.dumps(state.to_json()), "00-request.md": title}
        for name, text in {**files, **more}.items():
            remote.files[f"{ROOT}{run_id}/{name}"] = text.encode()

    plan = {"15-product-plan.md": "# Plan", "15-modules.yaml": PLANNED}
    put("0101-plan", "# Plan Bench Tracker", "done", plan)
    put("0102-m1", "# Bench Tracker M1: sign-in", "done", {})
    if approved:
        remote.files[f"{ROOT}memory/bench-tracker.md"] = b"# Plan"


def test_the_modules_of_an_approved_plan_say_what_can_start(
    client: TestClient, remote: FakeRemote
) -> None:
    planned(remote)
    # The demo has a product in milestones of its own, which comes second.
    product, demo = client.get("/api/modules").json()
    assert demo["app"] == "Club Gear"
    assert [one["state"] for one in demo["modules"]] == [
        "done",
        "under_way",
        "not_started",
        "not_started",
    ]
    assert product["app"] == "Bench Tracker" and product["plan_run"] == "0101-plan"
    first, second, third = product["modules"]
    assert (first["state"], first["run_id"]) == ("done", "0102-m1")
    assert (second["state"], second["waits_for"]) == ("not_started", [])
    assert third["waits_for"] == ["M2"]
    assert second["request"] == "Add positions."
    # A plan from before modules had a scope still shows.
    assert second["scope_in"] == [] and first["open_faults"] == 0
    # The tracker: which wave, and no estimate from a single finished milestone.
    assert [one["wave"] for one in product["modules"]] == [1, 2, 3]
    assert product["ready"] and second["estimate_usd"] is None
    assert (first["tasks_all"], first["approvals"]) == (0, 0)


def test_a_plan_that_nobody_approved_has_no_modules_to_start(
    client: TestClient, remote: FakeRemote
) -> None:
    planned(remote, approved=False)
    found = client.get("/api/modules").json()
    assert [one["app"] for one in found] == ["Club Gear"]


def test_the_provider_and_models_can_be_chosen(
    client: TestClient, remote: FakeRemote
) -> None:
    shown = client.get("/api/providers").json()
    assert shown["active"] == "anthropic" and not shown["can_save_logins"]
    assert shown["providers"][0]["models"]
    body = {"active": "anthropic", "models": {"builder": "claude-opus-5-6"}}
    sent = client.post("/api/providers", json=body, headers={"x-factory-app": "1"})
    assert sent.status_code == 200
    _, files, _ = remote.uploaded[-1]
    assert b"builder: claude-opus-5-6" in files[".factory/providers.yaml"]
    body["models"] = {"builder": "gpt-9"}
    again = client.post("/api/providers", json=body, headers={"x-factory-app": "1"})
    assert again.status_code >= 400


def test_a_providers_settings_are_saved_and_checked(
    client: TestClient, remote: FakeRemote
) -> None:
    bedrock = client.get("/api/providers").json()["providers"][1]
    assert bedrock["id"] == "bedrock" and bedrock["settings"][0]["value"]
    body = {"provider": "bedrock", "values": {"region": "ap-south-1"}}
    sent = client.post(
        "/api/providers/settings", json=body, headers={"x-factory-app": "1"}
    )
    assert sent.status_code == 200
    _, files, _ = remote.uploaded[-1]
    assert b"region: ap-south-1" in files[".factory/providers.yaml"]
    body["values"] = {"region": "no such place"}
    again = client.post(
        "/api/providers/settings", json=body, headers={"x-factory-app": "1"}
    )
    assert again.status_code >= 400


def test_a_branch_that_github_cuts_short_is_read_folder_by_folder() -> None:
    folders = {
        "top": [{"type": "tree", "path": ".factory", "sha": "f"}],
        "f": [{"type": "tree", "path": "runs", "sha": "r"}],
        "r": [{"type": "tree", "path": "0001-a", "sha": "a"}],
        "a": [{"type": "blob", "path": "state.json", "sha": "s"}],
    }

    class Cut(GitHub):
        def _get(self, path: str) -> Any:
            name = path.split("/git/trees/")[1].split("?")[0]
            if name == "factory-runs":
                return {"sha": "top", "truncated": True, "tree": []}
            return {"tree": folders[name]}

    found = Cut("o/r", "t").tree("factory-runs")
    assert found == {".factory/runs/0001-a/state.json": "s"}


def test_a_product_gets_an_owner_and_a_team_and_shows_as_mine(
    client: TestClient, remote: FakeRemote
) -> None:
    remote.branches.pop("factory-owners")
    empty = client.get("/api/ownership").json()
    assert empty["teams"] == [] and empty["mine"] == [] and empty["editable"]

    assert (
        post(client, "/api/teams/Web", {"members": ["@sam", "Sam", VIEWER]}).status_code
        == 200
    )
    assert post(client, "/api/owners/Todo%20list", {"team": "Web"}).status_code == 200
    assert post(client, "/api/owners/smart-queue", {"owner": "sam"}).status_code == 200

    found = client.get("/api/ownership").json()
    assert found["teams"] == [{"name": "Web", "members": [VIEWER, "sam"]}]
    assert found["mine"] == ["Todo list"]
    assert client.get("/api/runs?whose=mine").json()["total"] == 0

    assert post(client, "/api/owners/smart-queue", {"owner": VIEWER}).status_code == 200
    assert client.get("/api/runs?whose=mine").json()["total"] > 0

    # A team that goes leaves no product pointing at it.
    assert post(client, "/api/teams/Web", {"remove": True}).status_code == 200
    assert "Todo list" not in client.get("/api/ownership").json()["products"]


@pytest.mark.parametrize(
    "path,body",
    [
        ("/api/teams/Web", {"members": ["not a name"]}),
        ("/api/teams/___", {"members": []}),
        ("/api/owners/smart-queue", {"team": "Nobody"}),
    ],
)
def test_an_owner_or_team_that_makes_no_sense_is_refused(
    client: TestClient, path: str, body: dict[str, Any]
) -> None:
    assert post(client, path, body).status_code == 422


def test_only_an_approver_changes_owners(service: Service, remote: FakeRemote) -> None:
    remote.login = "someone-else"
    with pytest.raises(DecisionError):
        service.set_team("Web", [])
    assert not remote.uploaded
