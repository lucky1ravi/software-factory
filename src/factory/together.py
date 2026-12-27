"""The apps of one request, started together and called the way they call each other.

Each app gets its own throwaway database, and a fresh secret key for every app that may
call it. Then each call of the contract is sent to the app that offers it, with the
contract's own example, and the answer is compared with the example's.

The set-up is written here, not taken from the apps' compose.yaml: an agent may change
that file, and it must not decide what runs on the machine that does this check.
"""

from __future__ import annotations

import base64
import json
import re
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from factory import several
from factory.documents import part, readable
from factory.errors import ConfigError
from factory.messages import quiet
from factory.several import link_name

PASSED, FAILED, NOT_TRIED = "passed", "failed", "not tried"
FIRST_PORT = 18080
# Only an app's addresses for other apps take a key.
FOR_APPS = "/api/apps/"
_CALL = re.compile(r"^(GET|POST|PUT|PATCH|DELETE) +(/\S*)$")
_LINE = re.compile(r"^[-* ]*\**(Offered by|Used by)\**:\**\s*(.+?)\s*$", re.MULTILINE)
_HOLE = re.compile(r"\{(\w+)\}")


@dataclass(frozen=True)
class Call:
    """One call of the contract, as far as a program can try it."""

    name: str
    offered_by: str
    used_by: tuple[str, ...]
    example: Mapping[str, Any] | None


@dataclass(frozen=True)
class Result:
    what: str
    outcome: str
    why: str = ""


# How a request is sent: method, address, headers and body. It gives status and body.
Send = Callable[[str, str, Mapping[str, str], bytes | None], tuple[int, bytes]]


def keys_for(links: Sequence[str]) -> dict[tuple[str, str], str]:
    """A secret key for each (caller, provider)."""
    return {
        (caller, provider): secrets.token_hex(24)
        for caller in links
        for provider in links
        if caller != provider
    }


def compose(
    links: Sequence[str], keys: Mapping[tuple[str, str], str]
) -> dict[str, Any]:
    """The set-up that runs the apps. Each link is also the app's folder."""
    services: dict[str, Any] = {}
    for number, link in enumerate(links):
        owner, app_login = secrets.token_hex(16), secrets.token_hex(16)
        services[f"db-{link}"] = {
            "image": "postgres:16",
            "environment": {
                "POSTGRES_DB": "product",
                "POSTGRES_USER": "owner",
                "POSTGRES_PASSWORD": owner,
            },
            "healthcheck": {
                "test": ["CMD", "pg_isready", "-U", "owner", "-d", "product"],
                "interval": "3s",
                "retries": 20,
            },
        }
        settings = {
            "DB_URL": f"jdbc:postgresql://db-{link}:5432/product",
            "DB_OWNER_USER": "owner",
            "DB_OWNER_PASSWORD": owner,
            "DB_APP_PASSWORD": app_login,
            "APP_SECRET_KEY": base64.b64encode(secrets.token_bytes(32)).decode(),
            # This runs without HTTPS, on one machine, and is thrown away.
            "COOKIE_SECURE": "false",
            "FIRST_COMPANY": "Together",
            "FIRST_ADMIN_EMAIL": "admin@example.com",
            "FIRST_ADMIN_PASSWORD": secrets.token_hex(12),
        }
        for other in links:
            if other == link:
                continue
            caller = f"PRODUCT_APPS_CALLERS_{other.upper()}"
            partner = f"PRODUCT_APPS_PARTNERS_{other.upper()}"
            settings[f"{caller}_KEY"] = keys[(other, link)]
            settings[f"{partner}_URL"] = f"http://app-{other}:8080"
            settings[f"{partner}_KEY"] = keys[(link, other)]
        services[f"app-{link}"] = {
            "build": f"./{link}",
            "ports": [f"127.0.0.1:{FIRST_PORT + number}:8080"],
            "environment": settings,
            "depends_on": {f"db-{link}": {"condition": "service_healthy"}},
        }
    return {"services": services}


def address(number: int) -> str:
    return f"http://127.0.0.1:{FIRST_PORT + number}"


def read_calls(contract: str) -> list[Call]:
    """The contract's calls, with who offers and uses each, and its example."""
    examples = several.examples(contract)
    section = part(contract, "Calls") or ""
    pieces = several.CALL.split(section)[1:]
    found = []
    for name, body in zip(pieces[::2], pieces[1::2], strict=True):
        name = readable(name).strip().strip("`")
        said = {key: value.strip(" .`*") for key, value in _LINE.findall(body)}
        used = tuple(u.strip(" `*") for u in said.get("Used by", "").split(","))
        example = next(
            (e for e in examples.get(name, []) if isinstance(e, Mapping)), None
        )
        found.append(
            Call(name, said.get("Offered by", ""), tuple(u for u in used if u), example)
        )
    return found


def send(
    method: str, url: str, headers: Mapping[str, str], body: bytes | None
) -> tuple[int, bytes]:
    if not url.startswith("http://127.0.0.1:"):
        raise ConfigError(f"Only apps on this computer are called, not {url}.")
    request = urllib.request.Request(
        url, body, dict(headers), method=method
    )  # noqa: S310
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:  # noqa: S310
            return answer.status, answer.read(1_000_000)
    except urllib.error.HTTPError as refused:
        return refused.code, refused.read(10_000)
    except (urllib.error.URLError, OSError) as broken:
        return 0, str(broken).encode()


def wait_for(url: str, seconds: float, send: Send = send) -> bool:
    """Whether an app says that it is up, within this long."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if send("GET", f"{url}/actuator/health", {}, None)[0] == 200:
            return True
        time.sleep(3)
    return False


def check(
    apps: Mapping[str, str],
    keys: Mapping[tuple[str, str], str],
    contract: str,
    send: Send = send,
) -> list[Result]:
    """Try every key, then every call. `apps` maps each app's name to its address."""
    results = [
        _ping(caller, provider, url, keys, send)
        for provider, url in apps.items()
        for caller in apps
        if caller != provider
    ]
    for call in read_calls(contract):
        results.append(_try(call, apps, keys, send))
    return results


def _ping(
    caller: str,
    provider: str,
    url: str,
    keys: Mapping[tuple[str, str], str],
    send: Send,
) -> Result:
    what = f"{caller} signs in to {provider}"
    key = keys[(link_name(caller), link_name(provider))]
    status, body = send("GET", f"{url}{FOR_APPS}ping", _signed(key), None)
    said = _json(body)
    if status == 200 and isinstance(said, Mapping):
        if said.get("app") == link_name(caller):
            return Result(what, PASSED)
        return Result(what, FAILED, "The app took the key for another app's.")
    if status == 404:
        return Result(
            what,
            FAILED,
            f"{provider} has no {FOR_APPS} addresses yet. Press Get starter fixes.",
        )
    return Result(what, FAILED, f"It answered {status}.")


def _try(
    call: Call,
    apps: Mapping[str, str],
    keys: Mapping[tuple[str, str], str],
    send: Send,
) -> Result:
    shaped = _CALL.match(call.name)
    if not shaped or not shaped[2].startswith(FOR_APPS):
        return Result(call.name, NOT_TRIED, f"Not an HTTP call under {FOR_APPS}.")
    method, path = shaped[1], shaped[2]
    provider = _named(call.offered_by, apps)
    if provider is None:
        return Result(call.name, NOT_TRIED, "The contract doesn't say who offers it.")
    users = [u for u in (_named(n, apps) for n in call.used_by) if u]
    callers = [u for u in users or list(apps) if u != provider]
    if not callers:
        return Result(call.name, NOT_TRIED, "No other app of this run uses it.")
    if call.example is None:
        return Result(call.name, NOT_TRIED, "The contract has no example of it.")
    sent = call.example.get("request")
    given = dict(sent) if isinstance(sent, Mapping) else {}
    for hole in _HOLE.findall(path):
        if hole not in given:
            return Result(call.name, NOT_TRIED, f"The example gives no {{{hole}}}.")
        path = path.replace(f"{{{hole}}}", urllib.parse.quote(str(given.pop(hole)), ""))
    body = None
    if method in ("GET", "DELETE"):
        if given:
            path += "?" + urllib.parse.urlencode(given, doseq=True)
    else:
        body = json.dumps(given if isinstance(sent, Mapping) else sent).encode()
    key = keys[(link_name(callers[0]), link_name(provider))]
    headers = _signed(key) | ({"Content-Type": "application/json"} if body else {})
    status, answered = send(method, apps[provider] + path, headers, body)
    return _judge(call, status, answered, bool(_HOLE.search(call.name)))


def _judge(call: Call, status: int, answered: bytes, has_hole: bool) -> Result:
    said = answered.decode(errors="replace").strip().replace("\n", " ")[:200]
    if 200 <= status < 300:
        expected = (call.example or {}).get("answer")
        missing = sorted(set(_missing(expected, _json(answered), "")))
        if missing:
            return Result(call.name, FAILED, f"The answer lacks: {', '.join(missing)}.")
        return Result(call.name, PASSED)
    if status == 404 and has_hole:
        why = "A fresh app doesn't have the record that the example names."
        return Result(call.name, NOT_TRIED, why)
    if status in (409, 422):
        return Result(call.name, NOT_TRIED, f"The app refused the data: {said}")
    return Result(call.name, FAILED, f"It answered {status or 'nothing'}: {said}")


def _missing(expected: Any, got: Any, where: str) -> Iterator[str]:
    """The fields of the example's answer that the real answer doesn't have."""
    if isinstance(expected, Mapping):
        if not isinstance(got, Mapping):
            yield where.rstrip(".") or "a set of named fields"
            return
        for name, inner in expected.items():
            if name not in got:
                yield f"{where}{name}"
            elif got[name] is not None:
                yield from _missing(inner, got[name], f"{where}{name}.")
    elif isinstance(expected, list) and expected:
        if not isinstance(got, list):
            yield where.rstrip(".") or "a list"
        elif got:
            yield from _missing(expected[0], got[0], where)


def _named(name: str, apps: Mapping[str, str]) -> str | None:
    wanted = link_name(name)
    return next((app for app in apps if link_name(app) == wanted), None)


def _signed(key: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {key}"}


def _json(body: bytes) -> Any:
    try:
        return json.loads(body)
    except ValueError:
        return None


def report(results: Sequence[Result]) -> str:
    """What was tried and how it ended, in words for the person."""
    counts = {
        o: sum(r.outcome == o for r in results) for o in (PASSED, FAILED, NOT_TRIED)
    }
    lines = [
        "## The apps run together",
        "",
        f"{counts[PASSED]} passed, {counts[FAILED]} failed, "
        f"{counts[NOT_TRIED]} not tried.",
        "",
        "| What | Result | Why |",
        "| --- | --- | --- |",
    ]
    for result in results:
        cells = (result.what, result.outcome, result.why)
        # What an app answered may be in here, so nobody is notified by it.
        clean = (quiet(c).replace("|", "/").replace("\n", " ") for c in cells)
        lines.append("| " + " | ".join(clean) + " |")
    lines += [
        "",
        "Each app started with an empty database. A call that needs records which "
        "aren't there counts as not tried.",
    ]
    return "\n".join(lines) + "\n"


def write_compose(folder: Path, setup: Mapping[str, Any]) -> Path:
    path = folder / "together.compose.yaml"
    path.write_text(yaml.safe_dump(dict(setup), sort_keys=False), encoding="utf-8")
    return path
