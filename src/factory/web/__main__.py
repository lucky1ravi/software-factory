"""Start the app: `python -m factory.web`, then open the address that it shows."""

from __future__ import annotations

import argparse
import logging
import threading
import webbrowser
from pathlib import Path

import uvicorn

from factory.config import load_apps, load_factory, load_workflow
from factory.web import token as tokens
from factory.web.api import Session, create_app
from factory.web.demo import demo_service
from factory.web.reading import Reader
from factory.web.remote import GitHub, RemoteError
from factory.web.service import Service, Settings

HOME = Path(__file__).resolve().parents[3]
REPO = "lucky1ravi/software-factory"
PORT = 8765
log = logging.getLogger("factory.web")


def settings(home: Path) -> Settings:
    """The agents, gates and apps, from this copy of the repository."""
    factory = load_factory(home)
    folder = home / ".factory"
    return Settings(
        factory,
        load_workflow(factory, folder / "workflow.yaml"),
        load_apps(factory, folder / "apps.yaml"),
    )


def session(options: argparse.Namespace, known: Settings) -> Session:
    """Sign in with a token that is there already, or ask for one on the screen."""
    if options.demo:
        return Session(demo_service(known))

    def sign_in(token: str) -> Service:
        remote = GitHub(options.repo, token)
        service = Service(remote, Reader(remote, options.records_branch), known)
        # Both fail here, and not later, if the token can't do its work.
        service.home()
        tokens.keep(options.repo, token)
        return service

    found = tokens.find(options.repo)
    ready = Session(None, sign_in)
    if found:
        try:
            ready.service = sign_in(found)
        except RemoteError as error:
            ready.problem = str(error)
    return ready


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m factory.web")
    parser.add_argument("--repo", default=REPO, help="the factory's repository")
    parser.add_argument("--records-branch", default="factory-runs")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--demo", action="store_true", help="made-up runs, no GitHub")
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    address = f"http://127.0.0.1:{options.port}"
    hosts = frozenset({f"127.0.0.1:{options.port}", f"localhost:{options.port}"})
    app = create_app(session(options, settings(HOME)), hosts)
    log.info("The factory app runs at %s. Close this window to stop it.", address)
    if not options.no_browser:
        threading.Timer(1.0, webbrowser.open, [address]).start()
    # Only this computer can reach it.
    uvicorn.run(app, host="127.0.0.1", port=options.port, log_level="warning")


if __name__ == "__main__":
    main()
