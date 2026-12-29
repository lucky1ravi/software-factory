"""The few things that the app reads from and writes to GitHub."""

from __future__ import annotations

import base64
import json
import logging
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.parse import quote, urlencode

API = "https://api.github.com"
TIMEOUT_SECONDS = 30
# What to say when no answer came. Keyed by whether it was only a read.
NO_ANSWER = {
    True: "GitHub didn't answer. Check the internet connection, then try again.",
    False: (
        "GitHub didn't answer. Check the internet connection. "
        "Before you send again, look whether it already arrived."
    ),
}
_LOG = logging.getLogger(__name__)
PAGE_SIZE = 100


class RemoteError(Exception):
    """GitHub refused, or could not be reached."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class Issue:
    """An issue, with only what the app shows."""

    number: int
    title: str
    body: str
    state: str
    labels: tuple[str, ...]
    created_at: str


@dataclass(frozen=True)
class Comment:
    """One message on an issue."""

    id: int
    by: str
    by_program: bool
    at: str
    body: str


@dataclass(frozen=True)
class AppRun:
    """One run of a workflow in an app's own repository."""

    title: str
    # Empty while it runs.
    conclusion: str
    at: str
    url: str = ""


class Remote(Protocol):
    """Everything the app needs from the place that keeps the runs."""

    def viewer(self) -> str:
        """The login of the person who uses the app."""

    def default_branch(self) -> str:
        """The branch that the workflows run from."""

    def tree(self, branch: str) -> dict[str, str]:
        """Every file of a branch and its checksum. Empty if there is no branch."""

    def blob(self, sha: str) -> bytes:
        """The content of the file with this checksum."""

    def issues(self, label: str, state: str = "open") -> list[Issue]:
        """The issues with this label, newest first."""

    def comments(self, issue: int) -> list[Comment]:
        """Every message on an issue, oldest first."""

    def busy_issues(self) -> set[int]:
        """The issues whose factory workflow is under way right now."""

    def put_files(
        self, branch: str, files: Mapping[str, bytes], message: str, start: str = ""
    ) -> None:
        """Add files to a branch in one change. The branch is made if it isn't there,
        from the branch `start` if one is named."""

    def app_runs(self, repo: str, workflow: str, most: int = 30) -> list[AppRun] | None:
        """The runs of a workflow in an app's repository, newest first. None if the app
        has no such workflow."""

    def private(self) -> bool:
        """Whether only invited people can read the repository."""

    def compare_url(self, branch: str) -> str:
        """The page where a person reads a branch's change and merges it."""

    def open_issue(self, title: str, body: str) -> int:
        """Open an issue and return its number."""

    def add_label(self, issue: int, label: str) -> None:
        """Put a label on an issue."""

    def add_comment(self, issue: int, body: str) -> None:
        """Write on an issue, as the person who uses the app."""

    def start_workflow(self, name: str, inputs: Mapping[str, str]) -> None:
        """Start one of the factory's workflows by hand."""


class GitHub:
    """Talks to one repository. The token stays in this process."""

    def __init__(self, repo: str, token: str) -> None:
        self.repo = repo
        self._token = token
        self._viewer: str | None = None
        self._default_branch: str | None = None
        # Unchanged answers don't count against GitHub's hourly limit.
        self._seen: dict[str, tuple[str, Any]] = {}
        # The files of a folder, by its checksum. Only used for a very large branch.
        self._folders: dict[str, dict[str, str]] = {}

    def viewer(self) -> str:
        if self._viewer is None:
            self._viewer = str(self._call("GET", f"{API}/user")["login"])
        return self._viewer

    def default_branch(self) -> str:
        if self._default_branch is None:
            self._default_branch = str(self._get("")["default_branch"])
        return self._default_branch

    def tree(self, branch: str) -> dict[str, str]:
        try:
            found = self._get(f"/git/trees/{quote(branch, safe='')}?recursive=1")
        except RemoteError as error:
            # No branch yet means no run yet. A wrong repository is a real error.
            if error.status != 404:
                raise
            self.default_branch()
            return {}
        if found.get("truncated"):
            # GitHub cuts a long answer short, which would hide runs without a word.
            return self._walk(str(found["sha"]))
        return {e["path"]: e["sha"] for e in found["tree"] if e["type"] == "blob"}

    def _walk(self, sha: str, depth: int = 0) -> dict[str, str]:
        """Every file under a folder, asked folder by folder."""
        if sha in self._folders:
            return self._folders[sha]
        # The runs' own folders are three down. Each of those is asked in one go.
        whole = "?recursive=1" if depth >= 3 else ""
        found = self._get(f"/git/trees/{quote(sha, safe='')}{whole}")
        if found.get("truncated"):
            raise RemoteError(502, "A folder of the records is too large to read.")
        files: dict[str, str] = {}
        for entry in found["tree"]:
            if entry["type"] == "blob":
                files[entry["path"]] = entry["sha"]
            elif entry["type"] == "tree" and not whole:
                inside = self._walk(entry["sha"], depth + 1)
                files.update({f"{entry['path']}/{n}": s for n, s in inside.items()})
        self._folders[sha] = files
        return files

    def blob(self, sha: str) -> bytes:
        raw = self._call(
            "GET",
            f"{API}/repos/{self.repo}/git/blobs/{quote(sha, safe='')}",
            accept="application/vnd.github.raw+json",
            parse=False,
        )
        return bytes(raw)

    def issues(self, label: str, state: str = "open") -> list[Issue]:
        query = urlencode({"labels": label, "state": state, "per_page": PAGE_SIZE})
        return [
            Issue(
                number=item["number"],
                title=item["title"],
                body=item["body"] or "",
                state=item["state"],
                labels=tuple(one["name"] for one in item["labels"]),
                created_at=item["created_at"],
            )
            for item in self._get(f"/issues?{query}")
            if "pull_request" not in item
        ]

    def comments(self, issue: int) -> list[Comment]:
        found: list[Comment] = []
        page = 1
        while True:
            batch = self._get(
                f"/issues/{issue}/comments?per_page={PAGE_SIZE}&page={page}"
            )
            found += [
                Comment(
                    id=item["id"],
                    by=item["user"]["login"],
                    by_program=item["user"]["type"] == "Bot",
                    at=item["created_at"],
                    body=item["body"] or "",
                )
                for item in batch
            ]
            if len(batch) < PAGE_SIZE:
                return found
            page += 1

    def busy_issues(self) -> set[int]:
        found = self._get("/actions/workflows/factory.yml/runs?per_page=50")
        busy = set()
        for run in found["workflow_runs"]:
            words = str(run.get("display_title", "")).split()
            if run["status"] != "completed" and len(words) == 2 and words[1].isdigit():
                busy.add(int(words[1]))
        return busy

    def app_runs(self, repo: str, workflow: str, most: int = 30) -> list[AppRun] | None:
        path = f"{quote(repo, safe='/')}/actions/workflows/{quote(workflow, safe='')}"
        size = min(most, PAGE_SIZE)
        found: list[AppRun] = []
        page = 1
        while True:
            url = f"{API}/repos/{path}/runs?per_page={size}&page={page}"
            try:
                batch = self._call("GET", url)["workflow_runs"]
            except RemoteError as error:
                if error.status != 404:
                    raise
                return None
            found += [
                AppRun(
                    title=str(run.get("display_title", "")),
                    conclusion=str(run.get("conclusion") or ""),
                    at=str(run.get("updated_at", "")),
                    url=str(run.get("html_url", "")),
                )
                for run in batch
            ]
            if len(batch) < size or len(found) >= most:
                return found[:most]
            page += 1

    def private(self) -> bool:
        return bool(self._get("")["private"])

    def compare_url(self, branch: str) -> str:
        base = quote(self.default_branch(), safe="")
        head = quote(branch, safe="/")
        return f"https://github.com/{self.repo}/compare/{base}...{head}?expand=1"

    def put_files(
        self, branch: str, files: Mapping[str, bytes], message: str, start: str = ""
    ) -> None:
        ref = f"/git/ref/heads/{quote(branch, safe='')}"
        try:
            parent: str | None = self._get(ref)["object"]["sha"]
        except RemoteError as error:
            if error.status != 404:
                raise
            parent = None
        exists = parent is not None
        if not exists and start:
            parent = self._get(f"/git/ref/heads/{quote(start, safe='')}")["object"][
                "sha"
            ]
        entries = []
        for path, data in files.items():
            content = base64.b64encode(data).decode()
            blob = self._post("/git/blobs", {"content": content, "encoding": "base64"})
            entries.append(
                {"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}
            )
        tree: dict[str, Any] = {"tree": entries}
        if parent:
            tree["base_tree"] = self._get(f"/git/commits/{parent}")["tree"]["sha"]
        made = self._post("/git/trees", tree)
        parents = [parent] if parent else []
        commit = self._post(
            "/git/commits",
            {"message": message, "tree": made["sha"], "parents": parents},
        )
        if exists:
            path = f"/git/refs/heads/{quote(branch, safe='')}"
            self._call(
                "PATCH",
                f"{API}/repos/{self.repo}{path}",
                data={"sha": commit["sha"]},
            )
        else:
            self._post(
                "/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit["sha"]}
            )

    def open_issue(self, title: str, body: str) -> int:
        made = self._post("/issues", {"title": title, "body": body})
        return int(made["number"])

    def add_label(self, issue: int, label: str) -> None:
        self._post(f"/issues/{issue}/labels", {"labels": [label]})

    def add_comment(self, issue: int, body: str) -> None:
        self._post(f"/issues/{issue}/comments", {"body": body})

    def start_workflow(self, name: str, inputs: Mapping[str, str]) -> None:
        self._post(
            f"/actions/workflows/{quote(name, safe='')}/dispatches",
            {"ref": self.default_branch(), "inputs": dict(inputs)},
        )

    def _get(self, path: str) -> Any:
        return self._call("GET", f"{API}/repos/{self.repo}{path}")

    def _post(self, path: str, data: Mapping[str, Any]) -> Any:
        return self._call("POST", f"{API}/repos/{self.repo}{path}", data=data)

    def _call(
        self,
        method: str,
        url: str,
        data: Mapping[str, Any] | None = None,
        accept: str = "application/vnd.github+json",
        parse: bool = True,
    ) -> Any:
        headers = {
            "Accept": accept,
            "Authorization": f"Bearer {self._token}",
            "User-Agent": "factory-app",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        remembered = self._seen.get(url) if method == "GET" and parse else None
        if remembered:
            headers["If-None-Match"] = remembered[0]
        body = None if data is None else json.dumps(data).encode()
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            raw, tag = _send(request)
        except urllib.error.HTTPError as error:
            if error.code == 304 and remembered:
                return remembered[1]
            raise RemoteError(error.code, _why(error)) from error
        except OSError as error:
            _LOG.warning("GitHub didn't answer %s %s: %s", method, url, error)
            raise RemoteError(502, NO_ANSWER[method == "GET"]) from error
        if not parse:
            return raw
        found = json.loads(raw) if raw else None
        if method == "GET" and tag:
            self._seen[url] = (tag, found)
        return found


def _send(request: urllib.request.Request) -> tuple[bytes, str | None]:
    """The answer and its ETag. A read is tried twice, so a short break
    in the network isn't shown. A write is never repeated by itself."""
    attempts = 2 if request.get_method() == "GET" else 1
    while True:
        attempts -= 1
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as answer:
                return answer.read(), answer.headers.get("ETag")
        except urllib.error.HTTPError:
            raise
        except OSError:
            if not attempts:
                raise


def _why(error: urllib.error.HTTPError) -> str:
    """What GitHub said, in words a person can act on."""
    try:
        said = str(json.loads(error.read())["message"])
    except (ValueError, KeyError, TypeError):
        said = str(error.reason)
    if error.code == 401:
        return f"GitHub doesn't accept the token. It may have expired. ({said})"
    # GitHub says "too often" with the same code as "not allowed".
    if error.code in (403, 429) and "rate limit" in said.lower():
        return f"GitHub's limit for this hour is used up. Wait a while. ({said})"
    if error.code in (403, 404):
        return (
            "The token may not be used for this. It needs, for the factory's "
            "repository: Contents read, Issues read and write, Actions read and "
            f"write. ({said})"
        )
    return f"GitHub refused: {said}"
