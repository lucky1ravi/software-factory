"""The app on the web: who gets in, and what Lambda is handed."""

from __future__ import annotations

import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from factory.web import cloud
from factory.web.api import GUARD_HEADER, create_app
from factory.web.demo import demo_service
from factory.web.known import HOME, settings
from factory.web.remote import GitHub, RemoteError
from factory.web.service import Service
from factory.web.version import VERSION_FILE, version
from factory.web.websign import COOKIE, WebSession

HOST = "d111.cloudfront.net"
ORIGIN_SECRET = "o" * 40
COOKIE_SECRET = "c" * 40
SCREENS = HOME / "src/factory/web/static"
NOW = datetime(2026, 12, 23, 12, 0, tzinfo=UTC)
NETWORK = {"x-origin-secret": ORIGIN_SECRET, "x-app-host": HOST}
SEND = {**NETWORK, GUARD_HEADER: "1", "origin": f"https://{HOST}"}


def demo() -> Service:
    return demo_service(settings(HOME), lambda: NOW)


def session(allowed: str = "") -> tuple[WebSession, list[str]]:
    opened: list[str] = []

    def sign_in(token: str) -> Service:
        if not token.startswith("good"):
            raise RemoteError(401, "GitHub didn't accept the key.")
        opened.append(token)
        return demo()

    owner = allowed or demo().me().login
    return WebSession(sign_in, frozenset({owner}), COOKIE_SECRET), opened


def client(of: WebSession) -> TestClient:
    app = create_app(of, frozenset(), ORIGIN_SECRET)
    return TestClient(app, base_url="https://function.lambda-url.on.aws")


def signed_in(of: WebSession) -> TestClient:
    browser = client(of)
    answer = browser.post("/api/setup", json={"token": "good-key"}, headers=SEND)
    assert answer.status_code == 200
    return browser


def test_the_functions_own_address_refuses_everyone() -> None:
    browser = client(session()[0])
    for headers in ({}, {"x-app-host": HOST}, {"x-origin-secret": "x" * 40}):
        assert browser.get("/api/setup", headers=headers).status_code == 403


def test_nothing_is_shown_before_you_sign_in() -> None:
    browser = client(session()[0])
    setup = browser.get("/api/setup", headers=NETWORK).json()
    assert setup == {"ready": False, "problem": "", "web": True}
    for address in ("/api/home", "/api/apps", "/api/reports", "/api/settings"):
        assert browser.get(address, headers=NETWORK).status_code == 401


def test_your_key_signs_you_in_and_is_kept_locked() -> None:
    of, opened = session()
    browser = signed_in(of)
    cookie = browser.cookies[COOKIE]
    assert "good-key" not in cookie
    assert browser.get("/api/home", headers=NETWORK).status_code == 200
    assert opened == ["good-key"]


def test_the_cookie_can_only_travel_safely() -> None:
    answer = client(session()[0]).post(
        "/api/setup", json={"token": "good-key"}, headers=SEND
    )
    said = answer.headers["set-cookie"].lower()
    for rule in ("httponly", "secure", "samesite=strict", "path=/", "max-age=604800"):
        assert rule in said


def test_one_persons_sign_in_is_not_given_to_another() -> None:
    of, _ = session()
    signed_in(of)
    assert client(of).get("/api/home", headers=NETWORK).status_code == 401


def test_a_cookie_that_was_changed_is_refused() -> None:
    of, _ = session()
    browser = client(of)
    browser.cookies.set(COOKIE, "made-up", domain="function.lambda-url.on.aws")
    assert browser.get("/api/home", headers=NETWORK).status_code == 401


def test_another_github_account_does_not_get_in() -> None:
    browser = client(session(allowed="somebody-else")[0])
    answer = browser.post("/api/setup", json={"token": "good-key"}, headers=SEND)
    assert answer.status_code == 409
    assert "set-cookie" not in answer.headers


def test_a_wrong_key_does_not_get_in() -> None:
    browser = client(session()[0])
    answer = browser.post("/api/setup", json={"token": "bad"}, headers=SEND)
    assert answer.status_code == 401


def test_failed_sign_ins_are_limited_for_one_address_only() -> None:
    now = [0.0]
    of, _ = session()
    of._clock = lambda: now[0]
    browser = client(of)

    def tries(token: str, address: str) -> int:
        headers = {**SEND, "x-app-client": address}
        answer = browser.post("/api/setup", json={"token": token}, headers=headers)
        return int(answer.status_code)

    assert [tries("bad", "1.2.3.4") for _ in range(5)] == [401] * 5
    assert tries("good-key", "1.2.3.4") == 429
    assert tries("good-key", "5.6.7.8") == 200
    now[0] = 15 * 60 + 1
    assert tries("good-key", "1.2.3.4") == 200


def test_github_being_down_is_not_a_wrong_try() -> None:
    def down(_: str) -> Service:
        raise RemoteError(502, "GitHub can't be reached.")

    of = WebSession(down, frozenset({"someone"}), COOKIE_SECRET)
    browser = client(of)
    answers = [
        browser.post("/api/setup", json={"token": "good-key"}, headers=SEND)
        for _ in range(7)
    ]

    assert {answer.status_code for answer in answers} == {502}


def test_the_screen_shows_which_build_runs(tmp_path: Path) -> None:
    (tmp_path / VERSION_FILE).write_text("abc1234, 24 Dec 2026\n")
    assert version(tmp_path) == "abc1234, 24 Dec 2026"
    assert version(HOME) != "unknown"

    shown = signed_in(session()[0]).get("/api/settings", headers=NETWORK).json()

    assert shown["version"] == version(HOME)


def test_a_sign_in_from_another_site_is_refused() -> None:
    browser = client(session()[0])
    foreign = {**SEND, "origin": "https://evil.example"}
    answer = browser.post("/api/setup", json={"token": "good-key"}, headers=foreign)
    assert answer.status_code == 403


def test_a_key_that_github_takes_back_signs_you_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    of, _ = session()
    browser = signed_in(of)

    def gone(*_: Any) -> None:
        raise RemoteError(401, "GitHub didn't accept the key.")

    monkeypatch.setattr(Service, "home", gone)
    answer = browser.get("/api/home", headers=NETWORK)
    assert answer.status_code == 401
    assert COOKIE not in browser.cookies


def test_sign_out_forgets_the_key() -> None:
    browser = signed_in(session()[0])
    assert browser.post("/api/sign-out", headers=SEND).status_code == 200
    assert browser.get("/api/home", headers=NETWORK).status_code == 401


ENV = {
    "FACTORY_REPO": "someone/software-factory",
    "RECORDS_BRANCH": "factory-runs",
    "ALLOWED_LOGINS": "someone",
    "ORIGIN_SECRET": ORIGIN_SECRET,
    "COOKIE_SECRET": COOKIE_SECRET,
}


@pytest.mark.parametrize("setting", sorted(ENV))
def test_a_missing_setting_stops_the_server(setting: str) -> None:
    env = {name: value for name, value in ENV.items() if name != setting}
    with pytest.raises((KeyError, ValueError)):
        cloud.web_app(env)


@pytest.mark.parametrize(
    "setting", ["ORIGIN_SECRET", "COOKIE_SECRET", "ALLOWED_LOGINS"]
)
def test_a_weak_setting_stops_the_server(setting: str) -> None:
    with pytest.raises(ValueError):
        cloud.web_app({**ENV, setting: ""})


def event(path: str) -> dict[str, Any]:
    """A request as a Lambda web address hands it over."""
    return {
        "version": "2.0",
        "rawPath": path,
        "rawQueryString": "",
        "headers": {**NETWORK, "host": "function.lambda-url.on.aws"},
        "requestContext": {"http": {"method": "GET", "path": path, "sourceIp": "::1"}},
        "isBase64Encoded": False,
    }


def test_lambda_serves_the_screens_and_the_fonts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name, value in ENV.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(cloud, "_adapter", None)
    page: Any = cloud.handler(event("/"), None)
    assert page["statusCode"] == 200
    assert "<div id=" in page["body"]
    font = next(SCREENS.rglob("*.woff2"))
    path = "/" + font.relative_to(SCREENS).as_posix()
    answer: Any = cloud.handler(event(path), None)
    assert answer["statusCode"] == 200
    assert answer["isBase64Encoded"] is True


@pytest.mark.parametrize(("method", "tries"), [("GET", 2), ("POST", 1)])
def test_no_answer_from_github_is_said_plainly(
    monkeypatch: pytest.MonkeyPatch, method: str, tries: int
) -> None:
    asked: list[str] = []

    def unreachable(request: urllib.request.Request, **_: object) -> None:
        asked.append(request.get_method())
        raise urllib.error.URLError("[WinError 10060] no response")

    monkeypatch.setattr(urllib.request, "urlopen", unreachable)
    with pytest.raises(RemoteError) as failed:
        GitHub("owner/repo", "token")._call(method, "https://api.github.com/x")

    assert str(failed.value).startswith("GitHub didn't answer.")
    assert "WinError" not in str(failed.value)
    # A write is never sent twice by itself.
    assert asked == [method] * tries
