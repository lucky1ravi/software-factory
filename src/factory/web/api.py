"""The web server: a few addresses for data, and the screens as files."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from factory.errors import FactoryError
from factory.web.decide import Decision, DecisionError, Name
from factory.web.remote import RemoteError
from factory.web.service import Conflict, NotFound, Service

STATIC = Path(__file__).parent / "static"
# Every request that changes something must carry this header. A page of another
# site can't send it without asking first, and the app never says yes.
GUARD_HEADER = "x-factory-app"
PAGE_RULES = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-src 'self'; "
    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
)
# A prototype is a page that an agent wrote. Its scripts run shut off from the app
# and from the internet: no login, no calls, no forms.
PREVIEW_RULES = (
    "sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; "
    "style-src 'unsafe-inline'; img-src data:; font-src data:; "
    "frame-ancestors 'self'"
)


class DecisionBody(BaseModel):
    command: Name
    seen: str
    text: str = Field(default="", max_length=20_000)
    gate: str = ""
    agent: str = ""


class RequestBody(BaseModel):
    title: str = Field(max_length=200)
    want: str = Field(max_length=20_000)
    app: str = ""
    when: str = Field(default="", max_length=200)


class ReasonBody(BaseModel):
    reason: str = Field(default="", max_length=2_000)


class AlertsBody(BaseModel):
    app: str
    signals: str = Field(max_length=60_000)


class TokenBody(BaseModel):
    token: str = Field(max_length=500)


class Session:
    """The service, once there is a token that works."""

    def __init__(
        self, service: Service | None, sign_in: Callable[[str], Service] | None = None
    ) -> None:
        self.service = service
        self.sign_in = sign_in
        self.problem = ""

    def use(self) -> Service:
        if self.service is None:
            raise NotSignedIn
        return self.service


class NotSignedIn(Exception):
    """No token yet."""


def create_app(session: Session, hosts: frozenset[str]) -> FastAPI:
    """Set up the server. `hosts` are the only names it answers to."""
    app = FastAPI(title="Factory app", docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def guard(request: Request, call_next: Any) -> Response:
        # Another website could point a name of its own at this computer, so the
        # server answers only to its own names.
        if request.headers.get("host", "").lower() not in hosts:
            return _error(403, "This app answers only on your own computer.")
        if request.method not in ("GET", "HEAD"):
            origin = request.headers.get("origin")
            foreign = origin and origin.split("//", 1)[-1].lower() not in hosts
            if request.headers.get(GUARD_HEADER) != "1" or foreign:
                return _error(403, "This request didn't come from the app.")
        response: Response = await call_next(request)
        response.headers.setdefault("Content-Security-Policy", PAGE_RULES)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        return response

    _errors(app)
    _reading(app, session)
    _writing(app, session)
    _screens(app)
    return app


def _reading(app: FastAPI, session: Session) -> None:
    @app.get("/api/setup")
    def setup() -> dict[str, Any]:
        return {"ready": session.service is not None, "problem": session.problem}

    @app.get("/api/home")
    def home() -> dict[str, Any]:
        return session.use().home()

    @app.get("/api/runs/{run_id}")
    def run(run_id: str) -> dict[str, Any]:
        return session.use().run(run_id)

    @app.get("/api/runs/{run_id}/file")
    def file(run_id: str, name: str) -> dict[str, str]:
        return session.use().file(run_id, name)

    @app.get("/preview/{run_id}")
    def preview(run_id: str, name: str) -> HTMLResponse:
        page = session.use().page(run_id, name)
        return HTMLResponse(page, headers={"Content-Security-Policy": PREVIEW_RULES})

    @app.get("/api/settings")
    def factory_settings() -> dict[str, Any]:
        return session.use().factory_settings()

    @app.get("/api/apps")
    def apps() -> list[dict[str, Any]]:
        return session.use().apps()

    @app.get("/api/reports")
    def reports() -> list[dict[str, Any]]:
        return session.use().reports()

    @app.get("/api/tickets")
    def tickets() -> list[dict[str, Any]]:
        return session.use().tickets()


def _writing(app: FastAPI, session: Session) -> None:
    @app.post("/api/setup")
    def sign_in(body: TokenBody) -> dict[str, bool]:
        if session.sign_in is None or session.service is not None:
            raise Conflict("The app is signed in already.")
        session.service = session.sign_in(body.token.strip())
        session.problem = ""
        return {"ready": True}

    @app.post("/api/runs/{run_id}/decision")
    def decide(run_id: str, body: DecisionBody) -> dict[str, str]:
        decision = Decision(body.command, body.text, body.gate, body.agent)
        return {"sent": session.use().decide(run_id, decision, body.seen)}

    @app.post("/api/requests")
    def request(body: RequestBody) -> dict[str, int]:
        issue = session.use().request(body.title, body.want, body.app, body.when)
        return {"issue": issue}

    @app.post("/api/stop-all")
    def stop_all(body: ReasonBody) -> dict[str, bool]:
        session.use().stop_all(body.reason)
        return {"sent": True}

    @app.post("/api/resume-all")
    def resume_all() -> dict[str, bool]:
        session.use().resume_all()
        return {"sent": True}

    @app.post("/api/tickets/{issue}/start")
    def work_on(issue: int) -> dict[str, bool]:
        session.use().work_on(issue)
        return {"sent": True}

    @app.post("/api/alerts")
    def alerts(body: AlertsBody) -> dict[str, bool]:
        session.use().alerts(body.app, body.signals)
        return {"sent": True}


def _errors(app: FastAPI) -> None:
    codes: dict[type[Exception], int] = {
        NotFound: 404,
        Conflict: 409,
        DecisionError: 422,
        FactoryError: 500,
    }

    def answer(_: Request, error: Exception) -> Response:
        code = next(c for kind, c in codes.items() if isinstance(error, kind))
        return _error(code, str(error))

    for kind in codes:
        app.add_exception_handler(kind, answer)

    @app.exception_handler(NotSignedIn)
    def not_signed_in(_: Request, __: NotSignedIn) -> Response:
        return _error(401, "Sign in first.")

    @app.exception_handler(RemoteError)
    def refused(_: Request, error: RemoteError) -> Response:
        return _error(502, str(error))


def _screens(app: FastAPI) -> None:
    if not (STATIC / "index.html").is_file():
        return
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html")


def _error(code: int, message: str) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=code)
