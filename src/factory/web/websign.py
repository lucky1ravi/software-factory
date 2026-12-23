"""Sign-in on the web: your GitHub key, kept by your browser in a locked cookie.

The server stores nothing about anybody. A key can do here only what it can do on
GitHub, and only the logins that the setup names get in.
"""

from __future__ import annotations

import base64
import hashlib
from collections.abc import Callable
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from fastapi import Request, Response

from factory.web.api import NotSignedIn, Session
from factory.web.service import Conflict, Service

COOKIE = "__Host-factory"
KEPT_SECONDS = 7 * 24 * 60 * 60


class WebSession(Session):
    """Every request brings its own key, so nobody gets another person's sign-in."""

    def __init__(
        self,
        sign_in: Callable[[str], Service],
        allowed: frozenset[str],
        secret: str,
    ) -> None:
        super().__init__(None, sign_in)
        if not allowed or len(secret) < 32:
            raise ValueError("The web app needs allowed logins and a long secret.")
        self._open = sign_in
        self._allowed = frozenset(login.casefold() for login in allowed)
        digest = hashlib.sha256(secret.encode()).digest()
        self._lock = Fernet(base64.urlsafe_b64encode(digest))
        # Services of keys that were checked, so a warm server reads each file once.
        self._known: dict[str, Service] = {}

    def use(self, request: Request) -> Service:
        sealed = request.cookies.get(COOKIE, "")
        try:
            token = self._lock.decrypt(sealed.encode(), ttl=KEPT_SECONDS).decode()
        except InvalidToken:
            raise NotSignedIn from None
        return self._service(token)

    def state(self, request: Request) -> dict[str, Any]:
        try:
            self.use(request)
        except NotSignedIn:
            return {"ready": False, "problem": "", "web": True}
        return {"ready": True, "problem": "", "web": True}

    def connect(self, token: str, response: Response) -> None:
        self._service(token)
        response.set_cookie(
            COOKIE,
            self._lock.encrypt(token.encode()).decode(),
            max_age=KEPT_SECONDS,
            path="/",
            secure=True,
            httponly=True,
            samesite="strict",
        )

    def disconnect(self, response: Response) -> None:
        response.delete_cookie(COOKIE, path="/", secure=True, httponly=True)

    def forget(self, response: Response) -> None:
        self.disconnect(response)

    def _service(self, token: str) -> Service:
        mark = hashlib.sha256(token.encode()).hexdigest()
        if mark not in self._known:
            service = self._open(token)
            if service.me().login.casefold() not in self._allowed:
                raise Conflict("This GitHub account isn't allowed in this app.")
            self._known[mark] = service
        return self._known[mark]
