"""What people attach to a request: what gets in, and that agents get all of it."""

from __future__ import annotations

import io
import json
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest
from conftest import RAVI, REPO, Bench
from test_web import NOW

from factory import uploads
from factory.checks import load_checks
from factory.cli import receive
from factory.config import load_factory
from factory.desk import Desk
from factory.errors import NotAllowedError, RecordError
from factory.github import NewRequest
from factory.web import pages_fetch
from factory.web.decide import DecisionError
from factory.web.demo import FakeRemote, demo_service
from factory.web.known import settings
from factory.web.remote import GitHub, RemoteError

WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
PICTURE = b"\x89PNG\r\n\x1a\nnot really"


def word_file(body: str) -> bytes:
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as packed:
        packed.writestr(
            "word/document.xml",
            f'<w:document xmlns:w="{WORD}"><w:body>{body}</w:body></w:document>',
        )
    return data.getvalue()


def line(text: str, style: str = "") -> str:
    shape = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{shape}<w:r><w:t>{text}</w:t></w:r></w:p>"


def test_a_word_document_becomes_text_with_its_headings_and_tables() -> None:
    table = "<w:tbl>" + "".join(
        f"<w:tr><w:tc>{line(a)}</w:tc><w:tc>{line(b)}</w:tc></w:tr>"
        for a, b in (("Role", "May"), ("Lead", "Approve"))
    )
    body = line("Rules", "Heading2") + line("Only leads approve.") + table + "</w:tbl>"
    _, kept = uploads.pack([("PRD v3.docx", word_file(body))], [])
    assert kept["S1.md"].decode() == (
        "## Rules\n\nOnly leads approve.\n\n| Role | May |\n| --- | --- |\n"
        "| Lead | Approve |\n"
    )


def test_each_source_gets_a_number_and_a_safe_name() -> None:
    _, kept = uploads.pack(
        [("../../Screen one.PNG", PICTURE), ("notes.txt", b"One rule")],
        [" https://example.com/design ", ""],
    )
    assert set(kept) == {"S1.png", "S2.txt", "sources.json"}
    assert json.loads(kept["sources.json"]) == [
        {"id": "S1", "name": "Screen one.PNG", "file": "S1.png"},
        {"id": "S2", "name": "notes.txt", "file": "S2.txt"},
        {"id": "S3", "link": "https://example.com/design"},
    ]


@pytest.mark.parametrize(
    ("files", "links", "problem"),
    [
        ([("run.exe", b"x")], [], "attach"),
        ([("a.docx", b"not a zip")], [], "isn't a Word document"),
        ([("a.txt", b"\xff\xfe")], [], "isn't plain"),
        ([("a.png", b"x" * 4_000_001)], [], "4 MB"),
        ([("a.txt", b"x")] * 11, [], "at most 10"),
        ([], ["javascript:alert(1)"], "starts with https"),
        ([("key.txt", b"AKIAABCDEFGHIJKLMNOP")], [], "cancel it"),
    ],
)
def test_what_may_not_come_in(
    files: list[tuple[str, bytes]], links: list[str], problem: str
) -> None:
    with pytest.raises(NotAllowedError, match=problem):
        uploads.pack(files, links)


def test_an_attached_request_reaches_the_agents(bench: Bench, tmp_path: Path) -> None:
    upload, kept = uploads.pack(
        [("screen.png", PICTURE)], ["https://example.com/other-app"]
    )
    for name, data in kept.items():
        (tmp_path / upload / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / upload / name).write_bytes(data)
    body = f"Build it.\n\n### Files and links\n\n{uploads.mark(upload)}"
    request = NewRequest(42, "Test", body, RAVI, "a test")
    desk = Desk(bench.engine.flow, bench.engine, bench.people, bench.records)
    run, _ = receive(desk, request, tmp_path / "step", tmp_path)
    assert bench.records.folder(run).joinpath("sources/S1.png").read_bytes() == PICTURE
    listed = bench.records.folder(run).joinpath("00-sources.md").read_text()
    assert "- S1: sources/S1.png" in listed
    assert "- S2: https://example.com/other-app (a link, not opened)" in listed


def test_a_missing_upload_is_not_ignored(bench: Bench, tmp_path: Path) -> None:
    body = uploads.mark("0" * 32)
    request = NewRequest(42, "Test", body, RAVI, "a test")
    desk = Desk(bench.engine.flow, bench.engine, bench.people, bench.records)
    with pytest.raises(RecordError, match="can't be read"):
        receive(desk, request, tmp_path / "step", tmp_path)
    assert uploads.upload_of("upload:../../etc") is None


def test_the_app_keeps_the_files_on_their_own_branch() -> None:
    service = demo_service(settings(REPO), lambda: NOW)
    remote = service.remote
    assert isinstance(remote, FakeRemote)
    service.request("Tracker", "A list.", "", "", [("a.txt", b"One")], [])
    ((branch, files, _),) = remote.uploaded
    upload = uploads.upload_of(remote.issues("factory")[0].body)
    assert branch == "factory-uploads" and upload
    assert files[f"{upload}/S1.txt"] == b"One"
    with pytest.raises(DecisionError, match="attach"):
        service.request("Tracker", "A list.", "", "", [("a.exe", b"x")], [])
    assert len(remote.uploaded) == 1


class Recording(GitHub):
    """Answers like GitHub, and keeps what was asked."""

    def __init__(self, branch_exists: bool) -> None:
        super().__init__("a/b", "key")
        self.branch_exists = branch_exists
        self.calls: list[tuple[str, str, Any]] = []

    def _call(self, method: str, url: str, data: Any = None, *_: Any, **__: Any) -> Any:
        path = url.split("/repos/a/b")[-1]
        self.calls.append((method, path, data))
        if method == "GET" and "/git/ref/" in path:
            if not self.branch_exists:
                raise RemoteError(404, "none")
            return {"object": {"sha": "parent"}}
        if method == "GET":
            return {"tree": {"sha": "old-tree"}}
        return {"sha": "made"}


@pytest.mark.parametrize("exists", [False, True])
def test_files_are_added_to_the_branch_in_one_change(exists: bool) -> None:
    github = Recording(exists)
    github.put_files("factory-uploads", {"x/a.txt": b"One"}, "Add")
    writes = [(m, p) for m, p, _ in github.calls if m != "GET"]
    last = (
        ("PATCH", "/git/refs/heads/factory-uploads")
        if exists
        else ("POST", "/git/refs")
    )
    assert writes == [
        ("POST", "/git/blobs"),
        ("POST", "/git/trees"),
        ("POST", "/git/commits"),
        last,
    ]
    tree = next(d for m, p, d in github.calls if p == "/git/trees")
    assert ("base_tree" in tree) == exists


def test_a_new_branch_for_a_change_starts_from_the_named_one() -> None:
    class OnlyMaster(Recording):
        def _call(self, method: str, url: str, data: Any = None, *_: Any) -> Any:
            if method == "GET" and url.endswith("/git/ref/heads/master"):
                self.calls.append((method, "/git/ref/heads/master", data))
                return {"object": {"sha": "master-head"}}
            return super()._call(method, url, data)

    github = OnlyMaster(branch_exists=False)
    github.put_files("connect/x", {"a.txt": b"One"}, "Add", start="master")

    commit = next(d for _, p, d in github.calls if p == "/git/commits")
    assert commit["parents"] == ["master-head"]
    assert [(m, p) for m, p, _ in github.calls][-1] == ("POST", "/git/refs")


def test_requirements_must_mention_every_source(tmp_path: Path) -> None:
    checks = load_checks(load_factory(REPO), "product-analyst")
    assert checks is not None
    (tmp_path / "00-sources.md").write_text("- S1: sources/S1.md\n- S2: x\n")
    (tmp_path / "02-prd.md").write_text("## Requirements\nFrom [S1].\n")
    said = list(checks._every_source(tmp_path))  # type: ignore[attr-defined]
    assert len(said) == 1 and "[S2]" in said[0]


def test_the_text_behind_a_link_comes_along() -> None:
    def fetch(url: str) -> str:
        if "closed" in url:
            raise NotAllowedError("the site answered 403")
        return "## Features\n- Queues"

    links = ["https://example.com/a", "https://example.com/closed"]
    _, kept = uploads.pack([], links, fetch)
    assert kept["S1.md"].decode().startswith("# The page at https://example.com/a")
    first, second = json.loads(kept["sources.json"])
    assert first["file"] == "S1.md" and "file" not in second
    assert second["note"] == "couldn't be read: the site answered 403"


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:8080/",
        "http://localhost/",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/",
        "file:///etc/passwd",
        "ftp://example.com/",
    ],
)
def test_a_link_cannot_reach_into_a_private_network(url: str) -> None:
    with pytest.raises(NotAllowedError):
        pages_fetch.check_address(url)


def test_a_name_that_changes_after_the_check_reaches_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[str] = []

    class Inside(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            asked.append(self.path)

    server = HTTPServer(("127.0.0.1", 0), Inside)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    # As if the name passed the check, and then pointed at this computer.
    monkeypatch.setattr(pages_fetch, "check_address", lambda _: None)
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    try:
        with pytest.raises(NotAllowedError, match="private network"):
            pages_fetch.fetch_page(f"http://127.0.0.1:{server.server_port}/secret")
    finally:
        server.shutdown()
        server.server_close()
    assert asked == []


def test_a_page_becomes_text_without_its_scripts() -> None:
    page = (
        "<html><head><title>x</title></head><body><script>steal()</script>"
        "<h2>Plans</h2><ul><li>Free</li><li>Team</li></ul><p>Pay  monthly.</p>"
    )
    text = pages_fetch.as_text(page)
    assert "steal" not in text and "### Plans" in text
    assert "- Free" in text and "Pay monthly." in text
