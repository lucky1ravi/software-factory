"""The web server: a few addresses for data, and the screens as files."""

from __future__ import annotations

import base64
import binascii
import re
import secrets
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, SecretStr

from factory.errors import FactoryError
from factory.pages import PREVIEW_RULES
from factory.several import MOST_APPS
from factory.uploads import MOST_FILES, MOST_LINKS
from factory.web.connect import Connection
from factory.web.decide import Decision, DecisionError, Name
from factory.web.remote import RemoteError
from factory.web.service import Conflict, NotFound, Service
from factory.word import MIME

STATIC = Path(__file__).parent / "static"
# Every request that changes something must carry this header. A page of another
# site can't send it without asking first, and the app never says yes.
GUARD_HEADER = "x-factory-app"
PAGE_RULES = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-src 'self'; "
    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
)
# A downloaded prototype is opened from disk, where no server sends these rules.
# So the copy carries them itself.
COPY_RULES = (
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
    "script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; "
    "font-src data:; form-action 'none'; base-uri 'none'\">"
)
_DOCTYPE = re.compile(
    r"\A(?:\ufeff|\s|<!--.*?-->)*<!doctype[^>]*>", re.IGNORECASE | re.DOTALL
)


def copy_to_keep(page: str) -> str:
    """The prototype with its rules written in, before anything of its own."""
    found = _DOCTYPE.match(page)
    start = found.end() if found else 0
    head = page[:start] or "<!doctype html>"
    return f"{head}\n{COPY_RULES}\n{page[start:]}"


class DecisionBody(BaseModel):
    command: Name
    seen: str
    text: str = Field(default="", max_length=20_000)
    gate: str = ""
    agent: str = ""


class FeedbackBody(BaseModel):
    good: bool
    agent: str = Field(max_length=80)
    text: str = Field(max_length=2_000)


class LessonBody(BaseModel):
    approve: bool
    text: str = Field(default="", max_length=600)
    everywhere: bool = False
    never: str = Field(default="", max_length=120)
    always: str = Field(default="", max_length=120)
    same_as: str = Field(default="", pattern=r"^(L[0-9]{1,6})?$")


class OwnerBody(BaseModel):
    owner: str = Field(default="", max_length=60)
    team: str = Field(default="", max_length=60)


class TeamBody(BaseModel):
    members: list[str] = Field(default_factory=list, max_length=200)
    remove: bool = False


class SwitchBody(BaseModel):
    on: bool


class ConnectBody(BaseModel):
    name: str = Field(max_length=40)
    repo: str = Field(max_length=200)
    about: str = Field(max_length=300)
    today: str = Field(max_length=20_000)
    personal_data: bool = False
    rules: list[str] = Field(default_factory=list, max_length=10)
    health: str = Field(default="", max_length=300)
    client: str = Field(default="", max_length=100)
    consent: str = Field(default="", max_length=300)


class Attached(BaseModel):
    name: str = Field(max_length=200)
    # Base64. Its size is checked again after decoding.
    data: str = Field(max_length=5_400_000)


class RequestBody(BaseModel):
    title: str = Field(max_length=200)
    want: str = Field(max_length=20_000)
    app: str = ""
    # A request that changes several apps names them here, in the order of work.
    apps: list[str] = Field(default_factory=list, max_length=MOST_APPS)
    when: str = Field(default="", max_length=200)
    files: list[Attached] = Field(default_factory=list, max_length=MOST_FILES)
    links: list[str] = Field(default_factory=list, max_length=MOST_LINKS)
    plan_first: bool = False
    new_app_name: str = Field(default="", max_length=40)
    new_app_kind: str = Field(default="", max_length=10)


class ReasonBody(BaseModel):
    reason: str = Field(default="", max_length=2_000)


class AppBody(BaseModel):
    app: str


class LoginBody(BaseModel):
    provider: str
    name: str
    # Never shown in an error or a log.
    value: SecretStr = Field(max_length=4_000)


class ProviderBody(BaseModel):
    active: str
    models: dict[str, str] = Field(default_factory=dict)


class SettingsBody(BaseModel):
    provider: str
    values: dict[str, str]


class TestBody(BaseModel):
    provider: str


class AlertsBody(BaseModel):
    app: str
    signals: str = Field(max_length=60_000)


class TokenBody(BaseModel):
    token: str = Field(max_length=500)


# The web session needs the arguments that this one, on your own computer, ignores.
class Session:
    """The service, once there is a token that works. One person, on their computer."""

    def __init__(
        self, service: Service | None, sign_in: Callable[[str], Service] | None = None
    ) -> None:
        self.service = service
        self.sign_in = sign_in
        self.problem = ""

    def use(self, request: Request) -> Service:  # noqa: ARG002
        if self.service is None:
            raise NotSignedIn
        return self.service

    def state(self, request: Request) -> dict[str, Any]:  # noqa: ARG002
        return {
            "ready": self.service is not None,
            "problem": self.problem,
            "web": False,
        }

    def connect(
        self, token: str, response: Response, client: str = ""  # noqa: ARG002
    ) -> None:
        if self.sign_in is None or self.service is not None:
            raise Conflict("The app is signed in already.")
        self.service = self.sign_in(token)
        self.problem = ""

    def disconnect(self, response: Response) -> None:  # noqa: ARG002
        raise Conflict("On your own computer there is nothing to sign out of.")

    def forget(self, response: Response) -> None:  # noqa: ARG002
        """GitHub no longer takes the key. Here the person changes it by hand."""


class NotSignedIn(Exception):
    """No token yet."""


class TooManyTries(Exception):
    """Too many sign-ins failed, from one place, in a short time."""


def create_app(
    session: Session, hosts: frozenset[str], origin_secret: str = ""
) -> FastAPI:
    """Set up the server.

    On your computer, `hosts` are the only names it answers to. On the web the
    server sits behind a network that proves itself with `origin_secret` and says
    which name the browser used.
    """
    app = FastAPI(title="Factory app", docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def guard(request: Request, call_next: Any) -> Response:
        # Another website could point a name of its own at this computer, so the
        # server answers only to its own names.
        if origin_secret:
            proof = request.headers.get("x-origin-secret", "")
            if not secrets.compare_digest(proof.encode(), origin_secret.encode()):
                return _error(403, "Open the app at its own web address.")
            host = request.headers.get("x-app-host", "").lower()
            known = frozenset({host})
        else:
            host = request.headers.get("host", "").lower()
            known = hosts
        if not host or host not in known:
            return _error(403, "This app answers only on your own computer.")
        if request.method not in ("GET", "HEAD"):
            origin = request.headers.get("origin")
            foreign = origin and origin.split("//", 1)[-1].lower() not in known
            if request.headers.get(GUARD_HEADER) != "1" or foreign:
                return _error(403, "This request didn't come from the app.")
        response: Response = await call_next(request)
        response.headers.setdefault("Content-Security-Policy", PAGE_RULES)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        if origin_secret:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        return response

    _errors(app, session)
    _reading(app, session)
    _writing(app, session)
    _screens(app)
    return app


def _reading(app: FastAPI, session: Session) -> None:
    @app.get("/api/health")
    def health() -> dict[str, bool]:
        """For a monitor: the app is up. It asks GitHub nothing."""
        return {"ok": True}

    @app.get("/api/setup")
    def setup(request: Request) -> dict[str, Any]:
        return session.state(request)

    @app.get("/api/home")
    def home(request: Request) -> dict[str, Any]:
        return session.use(request).home()

    @app.get("/api/runs")
    def runs(
        request: Request,
        q: str = "",
        state: str = "",
        kind: str = "",
        product: str = "",
        sort: str = "started",
        down: bool = True,
        page: int = 0,
        size: int = 25,
        whose: str = "",
        every: bool = False,
    ) -> dict[str, Any]:
        return session.use(request).runs_page(
            mine=whose == "mine",
            every=every,
            words=q,
            state=state,
            kind=kind,
            product=product,
            sort=sort,
            down=down,
            page=page,
            size=size,
        )

    @app.get("/api/ownership")
    def ownership(request: Request) -> dict[str, Any]:
        return session.use(request).ownership()

    @app.post("/api/owners/{product}")
    def set_owner(request: Request, product: str, body: OwnerBody) -> dict[str, bool]:
        session.use(request).set_owner(product, body.owner, body.team)
        return {"saved": True}

    @app.post("/api/teams/{name}")
    def set_team(request: Request, name: str, body: TeamBody) -> dict[str, bool]:
        service = session.use(request)
        if body.remove:
            service.remove_team(name)
        else:
            service.set_team(name, body.members)
        return {"saved": True}

    @app.get("/api/products")
    def products(request: Request) -> list[dict[str, Any]]:
        return session.use(request).products()

    @app.get("/api/modules")
    def modules(request: Request) -> list[dict[str, Any]]:
        return session.use(request).modules()

    @app.get("/api/runs/{run_id}")
    def run(request: Request, run_id: str) -> dict[str, Any]:
        return session.use(request).run(run_id)

    @app.get("/api/runs/{run_id}/file")
    def file(request: Request, run_id: str, name: str) -> dict[str, Any]:
        return session.use(request).file(run_id, name)

    @app.get("/api/runs/{run_id}/word")
    def word(request: Request, run_id: str, name: str) -> Response:
        file, data = session.use(request).word(run_id, name)
        safe = quote(file)
        headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{safe}"}
        return Response(data, media_type=MIME, headers=headers)

    @app.get("/api/runs/{run_id}/design-documents")
    def design_documents(request: Request, run_id: str) -> Response:
        file, data = session.use(request).design_documents(run_id)
        headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(file)}"}
        return Response(data, media_type="application/zip", headers=headers)

    @app.get("/api/runs/{run_id}/prototype")
    def prototype(request: Request, run_id: str, name: str) -> Response:
        page = session.use(request).page(run_id, name)
        safe = quote(f"{run_id} prototype.html")
        headers = {
            "Content-Disposition": f"attachment; filename*=UTF-8''{safe}",
            "Content-Security-Policy": PREVIEW_RULES,
        }
        return HTMLResponse(copy_to_keep(page), headers=headers)

    @app.get("/preview/{run_id}")
    def preview(request: Request, run_id: str, name: str) -> HTMLResponse:
        page = session.use(request).page(run_id, name)
        return HTMLResponse(page, headers={"Content-Security-Policy": PREVIEW_RULES})

    @app.get("/api/lessons")
    def lessons(request: Request) -> list[dict[str, Any]]:
        return session.use(request).lessons()

    @app.get("/api/known-mistakes")
    def known_mistakes(request: Request) -> list[dict[str, Any]]:
        return session.use(request).known_mistakes()

    @app.get("/api/settings")
    def factory_settings(request: Request) -> dict[str, Any]:
        return session.use(request).factory_settings()

    @app.get("/api/apps")
    def apps(request: Request) -> list[dict[str, Any]]:
        return session.use(request).apps()

    @app.get("/api/starters")
    def starters(request: Request) -> list[dict[str, Any]]:
        return session.use(request).starters()

    @app.get("/api/releases")
    def releases(request: Request) -> list[dict[str, Any]]:
        return session.use(request).releases()

    @app.get("/api/releases/{name}")
    def release_history(request: Request, name: str) -> dict[str, Any]:
        return session.use(request).release_history(name)

    @app.get("/api/estimate")
    def estimate(request: Request) -> list[dict[str, Any]]:
        return session.use(request).estimate()

    @app.get("/api/connect")
    def connect_options(request: Request) -> dict[str, Any]:
        return session.use(request).connect_options()

    @app.get("/api/reports")
    def reports(request: Request) -> list[dict[str, Any]]:
        return session.use(request).reports()

    @app.get("/api/tickets")
    def tickets(request: Request) -> list[dict[str, Any]]:
        return session.use(request).tickets()


def _writing(app: FastAPI, session: Session) -> None:
    @app.post("/api/setup")
    def sign_in(
        request: Request, body: TokenBody, response: Response
    ) -> dict[str, bool]:
        # On the web, the network in front says where the request came from.
        client = request.headers.get("x-app-client", "")
        session.connect(body.token.strip(), response, client)
        return {"ready": True}

    @app.post("/api/sign-out")
    def sign_out(response: Response) -> dict[str, bool]:
        session.disconnect(response)
        return {"ready": False}

    @app.post("/api/runs/{run_id}/decision")
    def decide(request: Request, run_id: str, body: DecisionBody) -> dict[str, str]:
        decision = Decision(body.command, body.text, body.gate, body.agent)
        return {"sent": session.use(request).decide(run_id, decision, body.seen)}

    @app.post("/api/runs/{run_id}/feedback")
    def feedback(request: Request, run_id: str, body: FeedbackBody) -> dict[str, bool]:
        session.use(request).feedback(run_id, body.good, body.agent, body.text)
        return {"sent": True}

    @app.post("/api/lessons/{lesson_id}")
    def decide_lesson(
        request: Request, lesson_id: str, body: LessonBody
    ) -> dict[str, bool]:
        service = session.use(request)
        service.decide_lesson(
            lesson_id,
            body.approve,
            body.text,
            body.everywhere,
            body.never,
            body.always,
            body.same_as,
        )
        return {"sent": True}

    @app.post("/api/known-mistakes/{number}")
    def switch_known(
        request: Request, number: str, body: SwitchBody
    ) -> dict[str, bool]:
        session.use(request).switch_known(number, body.on)
        return {"sent": True}

    @app.post("/api/apps")
    def connect_app(request: Request, body: ConnectBody) -> dict[str, str]:
        app_to_add = Connection(**body.model_dump())
        return {"url": session.use(request).connect_app(app_to_add)}

    @app.post("/api/apps/starter-update")
    def starter_update(request: Request, body: AppBody) -> dict[str, bool]:
        session.use(request).starter_update(body.app)
        return {"sent": True}

    @app.post("/api/requests")
    def new_request(request: Request, body: RequestBody) -> dict[str, int]:
        try:
            files = [
                (f.name, base64.b64decode(f.data, validate=True)) for f in body.files
            ]
        except binascii.Error as error:
            raise DecisionError(
                "A file didn't arrive whole. Attach it again."
            ) from error
        issue = session.use(request).request(
            body.title,
            body.want,
            body.app,
            body.when,
            files,
            body.links,
            body.plan_first,
            (body.new_app_kind, body.new_app_name) if body.new_app_kind else None,
            body.apps,
        )
        return {"issue": issue}

    @app.get("/api/providers")
    def providers(request: Request) -> dict[str, Any]:
        return session.use(request).provider_settings()

    @app.post("/api/providers")
    def save_provider(request: Request, body: ProviderBody) -> dict[str, bool]:
        session.use(request).save_provider(body.active, body.models)
        return {"sent": True}

    @app.post("/api/providers/settings")
    def save_settings(request: Request, body: SettingsBody) -> dict[str, bool]:
        session.use(request).save_provider_settings(body.provider, body.values)
        return {"sent": True}

    @app.post("/api/providers/login")
    def save_login(request: Request, body: LoginBody) -> dict[str, bool]:
        value = body.value.get_secret_value()
        session.use(request).save_login(body.provider, body.name, value)
        return {"sent": True}

    @app.post("/api/providers/test")
    def test_provider(request: Request, body: TestBody) -> dict[str, bool]:
        session.use(request).test_provider(body.provider)
        return {"sent": True}

    @app.post("/api/stop-all")
    def stop_all(request: Request, body: ReasonBody) -> dict[str, bool]:
        session.use(request).stop_all(body.reason)
        return {"sent": True}

    @app.post("/api/resume-all")
    def resume_all(request: Request) -> dict[str, bool]:
        session.use(request).resume_all()
        return {"sent": True}

    @app.post("/api/tickets/{issue}/start")
    def work_on(request: Request, issue: int) -> dict[str, bool]:
        session.use(request).work_on(issue)
        return {"sent": True}

    @app.post("/api/alerts")
    def alerts(request: Request, body: AlertsBody) -> dict[str, bool]:
        session.use(request).alerts(body.app, body.signals)
        return {"sent": True}


def _errors(app: FastAPI, session: Session) -> None:
    codes: dict[type[Exception], int] = {
        NotFound: 404,
        Conflict: 409,
        DecisionError: 422,
        TooManyTries: 429,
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
        # A key that GitHub no longer takes means: sign in again.
        if error.status != 401:
            return _error(502, str(error))
        response = _error(401, str(error))
        session.forget(response)
        return response


def _screens(app: FastAPI) -> None:
    if not (STATIC / "index.html").is_file():
        return
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html")


def _error(code: int, message: str) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=code)
