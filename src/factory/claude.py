"""Start Claude Code for one step, locked down to that step."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from factory.code import CodeOrder, environment
from factory.config import read_json
from factory.stepfolder import APP, AgentResult, StepFolder, StepOrder

PLUGIN = "software-factory"
# The session sees these and nothing else, so it never holds a GitHub, Jira or
# cloud login.
PASSED_ON = (
    "PATH",
    "HOME",
    "LANG",
    "TMPDIR",
    "HTTPS_PROXY",
    "HTTP_PROXY",
    "NO_PROXY",
    "NODE_EXTRA_CA_CERTS",
    "SSL_CERT_FILE",
    "ANDROID_HOME",
)
LOGINS = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")
# An app's tests may take longer than the usual two minutes for a command. And every
# command starts in the agent's own folder, wherever the last one went.
COMMANDS = {
    "BASH_DEFAULT_TIMEOUT_MS": "600000",
    "BASH_MAX_TIMEOUT_MS": "1200000",
    "CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR": "1",
}
USED_UP = 429
# Where the tools of a session say what they want.
ASKED_FOR = ("command", "file_path", "path", "pattern")
MOST_DENIED = 20
HOW_TO_LOG_IN = (
    "Run `claude setup-token` on your computer, and save the result in this "
    "repository's Actions secrets as CLAUDE_CODE_OAUTH_TOKEN."
)
NO_LOGIN = f"Claude access isn't set up yet. {HOW_TO_LOG_IN}"
OLD_LOGIN = f"Claude refused the login, so it may have expired. {HOW_TO_LOG_IN}"
ENDINGS = {
    "error_max_turns": "It used all its turns before it finished.",
    "error_max_budget_usd": "It used all the money for this step.",
}


@dataclass(frozen=True)
class Access:
    """How Claude Code reaches its models. It gets this login and no other."""

    # The environment variables that hold a login. Any one of them is enough.
    logins: tuple[str, ...] = LOGINS
    # What else Claude Code is told, such as where the models are.
    variables: Mapping[str, str] = field(default_factory=dict)
    # The provider's name for a model, where it differs from the factory's.
    models: Mapping[str, str] = field(default_factory=dict)
    no_login: str = NO_LOGIN
    refused: str = OLD_LOGIN
    refused_on: tuple[int, ...] = (401,)


HALF_SAVED = re.compile(r"(.+)\.tmp\.\d+\.[0-9a-f]{8,}")
ANTHROPIC_ACCESS = Access()


@dataclass(frozen=True)
class Question:
    """A question to a model that needs no files, no tools and no agent."""

    model: str
    text: str
    form: Mapping[str, Any]
    usd: float = 0.5
    seconds: int = 300


class ClaudeCode:
    """Runs one agent as its own Claude Code session."""

    def __init__(
        self,
        home: Path,
        environment: Mapping[str, str],
        program: Sequence[str] = ("claude",),
        access: Access = ANTHROPIC_ACCESS,
    ) -> None:
        self.home = home.resolve()
        self.environment = environment
        self.program = tuple(program)
        self.access = access

    def command(self, order: StepOrder, work: Path) -> list[str]:
        """The full command. Every limit is passed here, not left to the agent."""
        form = read_json(self.home / "schemas" / f"{order.form}.schema.json")
        permissions = read_json(self.home / "permissions" / f"{order.agent}.json")
        settings = with_full_paths(permissions, order.code, work.resolve())
        if "Bash" in order.tools:
            settings = closed_box(settings, order.code)
        return [
            *self.program,
            "-p",
            order.prompt,
            "--plugin-dir",
            str(self.home),
            "--agent",
            f"{PLUGIN}:{order.agent}",
            "--settings",
            json.dumps(settings),
            *_limits(
                self.access.models.get(order.model, order.model),
                order.tools,
                order.usd,
                form,
            ),
        ]

    def run(self, folder: StepFolder) -> AgentResult:
        """Run the session of a prepared step, away from every Git repository.

        On GitHub, the step lies inside the checkout of this repository. There, Claude
        Code refused to write files that the agent's permissions allow.
        """
        order = folder.order()
        limits = (order.counts_usd, order.seconds)
        extra = {**environment(order.code), **COMMANDS} if order.code else {}
        with tempfile.TemporaryDirectory() as place:
            work = Path(place) / "work"
            shutil.move(folder.work, work)
            command = self.command(order, work)
            result = self._session(command, work, "", *limits, extra)
            clear_half_saved(work)
            shutil.move(work, folder.work)
        return result

    def ask(self, question: Question) -> AgentResult:
        """Get one filled-in form from a model, which sees only the question."""
        model = self.access.models.get(question.model, question.model)
        options = _limits(model, (), question.usd, question.form)
        command = [*self.program, "-p", "Do what the input says.", "--max-turns", "4"]
        command += options
        limits = (question.usd, question.seconds)
        with tempfile.TemporaryDirectory() as empty:
            return self._session(command, Path(empty), question.text, *limits)

    def _session(
        self,
        command: Sequence[str],
        folder: Path,
        text: str,
        counts_usd: float,
        seconds: int,
        extra: Mapping[str, str] | None = None,
    ) -> AgentResult:
        """Run a session, and turn every way it can end into a result."""
        if not any(self.environment.get(name) for name in self.access.logins):
            problem = self.access.no_login
            return AgentResult(ok=False, problem=problem, worth_a_retry=False)
        try:
            done = subprocess.run(
                command,
                cwd=folder,
                env={**(extra or {}), **self._session_environment()},
                input=text,
                capture_output=True,
                text=True,
                timeout=seconds,
                check=False,
            )
        except subprocess.TimeoutExpired:
            # What it spent isn't known, so a usual amount counts.
            return AgentResult(
                ok=False,
                usd=counts_usd,
                problem=f"It was still working after {seconds // 60} minutes.",
            )
        except OSError as error:
            return AgentResult(ok=False, problem=f"Claude Code didn't start: {error}")
        return read_output(done.stdout, done.stderr, counts_usd, self.access)

    def _session_environment(self) -> dict[str, str]:
        # GitHub passes a missing secret as empty text, which isn't a login.
        names = (*PASSED_ON, *self.access.logins)
        kept = {k: v for k, v in self.environment.items() if k in names and v}
        scrub = {"CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1"}
        return {**kept, **self.access.variables, **scrub}


def clear_half_saved(work: Path) -> None:
    """Remove what Claude Code itself leaves behind when it couldn't save a file.

    It writes notes.md.tmp.1792.86d83815eaa4 first and then gives it the real name. A
    copy that stays would count as a file that the agent may not write.
    """
    for path in list(work.rglob("*.tmp.*")):
        found = HALF_SAVED.fullmatch(path.name)
        if found and path.with_name(found[1]).is_file() and not path.is_symlink():
            path.unlink()


def with_full_paths(
    permissions: Mapping[str, Any], code: CodeOrder | None, work: Path
) -> dict[str, Any]:
    """An agent's permissions, with the files of the app that it may change.

    Every rule for files gets the full path of the agent's folder. "./" means the folder
    where the last command ended, so after one `cd` an agent couldn't save its work.
    """
    own = permissions["permissions"]
    files = [f"Edit(./{APP}/{path})" for path in (code.may_change if code else ())]
    # Claude Code writes C:\one\two as /c/one/two in its rules.
    drive, rest = work.drive.rstrip(":").lower(), work.as_posix()[len(work.drive) :]
    place = f"/{drive}{rest}" if drive else rest
    rules = [rule.replace("(./", f"(/{place}/") for rule in (*own["allow"], *files)]
    return {"permissions": {**own, "allow": rules}}


def closed_box(
    permissions: Mapping[str, Any], code: CodeOrder | None
) -> dict[str, Any]:
    """These permissions, with a box around every command that the agent runs.

    In the box, a command has no internet and no login. It can write only in the agent's
    folder, and in the folders where the app's tools keep their packages.
    """
    own = permissions["permissions"]
    cache = list(code.cache) if code else []
    return {
        "permissions": {
            **own,
            "allow": [*own["allow"], "Bash"],
            "blockReadsOutsideWorkingDirectories": True,
        },
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "autoAllowBashIfSandboxed": True,
            "allowUnsandboxedCommands": False,
            "network": {"allowedDomains": [], "strictAllowlist": True},
            "filesystem": {"allowWrite": cache, "allowRead": cache},
        },
    }


def _limits(
    model: str, tools: Sequence[str], usd: float, form: Mapping[str, Any]
) -> list[str]:
    """The options that hold every session to its limits."""
    return [
        "--model",
        model,
        "--restricted",
        "--tools",
        ",".join(tools),
        "--strict-mcp-config",
        "--permission-mode",
        "dontAsk",
        "--permission-prompts",
        "none",
        "--max-budget-usd",
        f"{usd:.2f}",
        "--json-schema",
        json.dumps(form),
        "--output-format",
        "json",
    ]


def read_output(
    stdout: str, stderr: str, counts_usd: float, access: Access = ANTHROPIC_ACCESS
) -> AgentResult:
    """Read Claude Code's report. An unreadable one counts at a usual amount."""
    try:
        report: Any = json.loads(stdout)
        usd, turns = float(report["total_cost_usd"]), int(report["num_turns"])
    except (ValueError, KeyError, TypeError):
        last = (stderr.strip().splitlines() or ["no message"])[-1]
        return AgentResult(
            ok=False, usd=counts_usd, problem=f"It ended without a report: {last[:300]}"
        )
    problem = _problem(report, access)
    status = report.get("api_error_status") or 0
    return AgentResult(
        ok=problem is None,
        usd=usd,
        turns=turns,
        session=report.get("session_id"),
        answer=report.get("structured_output"),
        problem=problem,
        # A refused login or a used-up plan gets the same answer a moment later.
        worth_a_retry=not 400 <= status < 500,
        plan_used_up=status == USED_UP,
        models=tuple(sorted(report.get("modelUsage") or ())),
        denied=_denied(report),
    )


def _denied(report: Mapping[str, Any]) -> tuple[str, ...]:
    """What the session tried and wasn't allowed to do, in a few words each."""
    tries = []
    for denial in report.get("permission_denials") or ():
        wish = denial.get("tool_input") or {}
        what = next((wish[key] for key in ASKED_FOR if wish.get(key)), "")
        tries.append(f"{denial.get('tool_name')}: {what}"[:300])
    return tuple(tries[:MOST_DENIED])


def _problem(report: Mapping[str, Any], access: Access) -> str | None:
    ending = str(report.get("subtype"))
    if ending in ENDINGS:
        return ENDINGS[ending]
    if report.get("api_error_status") in access.refused_on:
        return access.refused
    if report.get("api_error_status") == USED_UP:
        return str(report.get("result"))[:300]
    if report.get("is_error") or ending != "success":
        return f"It stopped with an error: {str(report.get('result') or ending)[:300]}"
    if not isinstance(report.get("structured_output"), dict):
        return "It finished without filling in its form."
    return None


def current_environment() -> Mapping[str, str]:
    """The environment of this process."""
    return os.environ
