"""The app on AWS Lambda. The settings come from the function's environment."""

from __future__ import annotations

import os
from collections.abc import Mapping

from fastapi import FastAPI
from mangum import Mangum

from factory.web.api import create_app
from factory.web.known import HOME, settings
from factory.web.reading import Reader
from factory.web.remote import GitHub
from factory.web.service import Service
from factory.web.websign import WebSession


def web_app(env: Mapping[str, str]) -> FastAPI:
    """The server for the web. A missing setting stops it from starting."""
    known = settings(HOME)

    repo, branch = env["FACTORY_REPO"], env["RECORDS_BRANCH"]

    def sign_in(token: str) -> Service:
        remote = GitHub(repo, token)
        return Service(remote, Reader(remote, branch), known)

    allowed = frozenset(n.strip() for n in env["ALLOWED_LOGINS"].split(",") if n)
    if len(env["ORIGIN_SECRET"]) < 32:
        raise ValueError("The web app needs a long origin secret.")
    session = WebSession(sign_in, allowed, env["COOKIE_SECRET"])
    return create_app(session, frozenset(), env["ORIGIN_SECRET"])


def handler(event: dict[str, object], context: object) -> object:
    """What Lambda calls. The server is built once and then reused."""
    global _adapter
    if _adapter is None:
        _adapter = Mangum(web_app(os.environ), lifespan="off")
    return _adapter(event, context)  # type: ignore[arg-type]


_adapter: Mangum | None = None
