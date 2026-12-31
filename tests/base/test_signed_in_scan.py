"""The starter's scan behind sign-in finds the addresses that the screens read."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest
from conftest import REPO

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="This needs Node.")

SCREEN = """
get("/api/rooms/page?size=5"); post("/api/rooms", values); get(`/api/rooms/${id}`);
<DataTable path="/api/bookings/page" />; get(`/api/day?date=${day}`);
post("/api/sign-out"); get("/api/me"); get('/api/owner/list');
"""
ANSWERS = {
    "/api/me": 200,
    "/api/rooms/page": 200,
    "/api/bookings/page": 200,
    "/api/rooms": 405,
    "/api/day": 400,
    "/api/owner/list": 403,
}


class App(BaseHTTPRequestHandler):
    """The least of a product: every sign-in step works, and the rest is as told."""

    answers: dict[str, int] = {}
    asked: list[str] = []

    def _answer(self, status: int, body: object) -> None:
        self.send_response(status)
        self.send_header("Set-Cookie", "SESSION=one")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self) -> None:
        if self.path.startswith("/api/sign-in/code-setup"):
            self._answer(200, {"secret": "GEZDGNBVGY3TQOJQ"})
        elif self.path.startswith("/api/sign-in"):
            self._answer(200, {})
        else:
            self.asked.append(self.path)
            self._answer(self.answers.get(self.path, 404), {})

    def do_POST(self) -> None:
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self._answer(200, {"next": "NEW_PASSWORD", "secret": "GEZDGNBVGY3TQOJQ"})

    def log_message(self, format: str, *args: object) -> None:
        """Say nothing."""


@pytest.fixture
def product(tmp_path: Path) -> Iterator[tuple[Path, str]]:
    """A product's folder with one screen, and the address where it runs."""
    (tmp_path / "e2e").mkdir()
    pages = tmp_path / "frontend/src/features/rooms"
    pages.mkdir(parents=True)
    script = REPO / "starters/web/e2e/signed-in.mjs"
    shutil.copyfile(script, tmp_path / "e2e/signed-in.mjs")
    (tmp_path / "e2e/targets.json").write_text('{"scan_paths": ["/api/me"]}')
    (pages / "RoomsPage.tsx").write_text(SCREEN)
    (pages / "RoomsPage.test.tsx").write_text('get("/api/only/in/a/test");')
    App.answers, App.asked = dict(ANSWERS), []
    server = ThreadingHTTPServer(("127.0.0.1", 0), App)
    Thread(target=server.serve_forever, daemon=True).start()
    yield tmp_path, f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def _scan(folder: Path, base: str) -> subprocess.CompletedProcess[str]:
    assert NODE is not None
    people = {"BASE_URL": base, "E2E_EMAIL": "a@example.com", "E2E_PASSWORD": "made up"}
    return subprocess.run(
        [NODE, "e2e/signed-in.mjs", "scan"],
        cwd=folder,
        env=os.environ | people,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_what_the_screens_read_is_scanned_without_a_list(
    product: tuple[Path, str],
) -> None:
    folder, base = product
    done = _scan(folder, base)
    assert done.returncode == 0, done.stderr
    plan = json.loads((folder / "scan/plan.yaml").read_text(encoding="utf-8"))
    paths = [one["url"].removeprefix(base) for one in plan["jobs"][0]["requests"]]
    assert paths == ["/api/me", "/api/bookings/page", "/api/rooms/page"]
    # What can't be read by its address alone is said, so that a person can add it.
    assert "Not scanned: /api/day answered 400." in done.stdout
    assert "Not scanned: /api/owner/list answered 403." in done.stdout
    assert "/api/rooms answered" not in done.stdout
    asked = set(App.asked)
    assert not asked & {"/api/only/in/a/test", "/api/sign-out", "/api/rooms/"}


def test_an_address_that_breaks_fails_the_scan(product: tuple[Path, str]) -> None:
    folder, base = product
    App.answers["/api/bookings/page"] = 500
    done = _scan(folder, base)
    assert done.returncode == 1
    assert "/api/bookings/page answered 500 to the signed-in admin." in done.stderr


def test_an_address_that_a_person_named_has_to_answer(
    product: tuple[Path, str],
) -> None:
    folder, base = product
    (folder / "e2e/targets.json").write_text('{"scan_paths": ["/api/gone"]}')
    done = _scan(folder, base)
    assert done.returncode == 1 and "/api/gone answered 404" in done.stderr
