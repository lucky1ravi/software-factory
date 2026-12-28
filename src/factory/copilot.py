"""Start the GitHub Copilot command-line tool for one step that runs no commands.

Copilot can't be told which files it may write as closely as Claude Code can, and it
doesn't return a filled-in form. So the factory does both itself: after the session it
undoes every change that the agent's permissions don't allow, and it reads the form
from the end of the answer and checks it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from factory.claude import Question
from factory.config import form_problems, read_json
from factory.stepfolder import (
    APP,
    AgentResult,
    StepFolder,
    StepOrder,
    matches,
    snapshot,
)

# The environment variable that holds the login.
TOKEN = "COPILOT_GITHUB_TOKEN"
NO_LOGIN = (
    "GitHub Copilot isn't set up yet. Save a Copilot token on the AI providers screen."
)
# The session sees these and its own login, so it holds no other login.
PASSED_ON = (
    "PATH",
    "LANG",
    "HTTPS_PROXY",
    "HTTP_PROXY",
    "NO_PROXY",
    "NODE_EXTRA_CA_CERTS",
    "SSL_CERT_FILE",
)
# The factory's tools, by Copilot's names. No shell, web, sub-agent or question tool.
TOOLS = {
    "Read": ("view",),
    "Grep": ("grep",),
    "Glob": ("glob",),
    "Write": ("create", "edit", "apply_patch"),
    "Edit": ("create", "edit", "apply_patch"),
}
# Copilot accepts no smaller limit.
FEWEST_CREDITS = 30
ANSWER = (
    "\n\nWhen the work is done, end your answer with one JSON object and nothing "
    "after it. It must match this JSON Schema:\n"
)


class Copilot:
    """Runs one agent as its own Copilot session."""

    def __init__(
        self,
        home: Path,
        environment: Mapping[str, str],
        models: Mapping[str, str],
        program: Sequence[str] = ("copilot",),
    ) -> None:
        self.home = home.resolve()
        self.environment = environment
        # Copilot's name for each of the factory's models.
        self.models = models
        self.program = tuple(program)

    def run(self, folder: StepFolder) -> AgentResult:
        """Run the session of a prepared step, and keep only what it may change."""
        order = folder.order()
        form = read_json(self.home / "schemas" / f"{order.form}.schema.json")
        prompt = f"{self._instructions(order.agent)}\n\n{order.prompt}"
        with tempfile.TemporaryDirectory() as place:
            work, before = Path(place) / "work", Path(place) / "before"
            shutil.move(folder.work, work)
            shutil.copytree(work, before, symlinks=True)
            result = self._session(
                work, prompt, form, order.model, order.tools, order.usd, order.seconds
            )
            undone = keep_allowed(work, before, self._may_change(order))
            shutil.move(work, folder.work)
        if not undone:
            return result
        denied = tuple(f"Write: {name}"[:300] for name in undone[:20])
        return AgentResult(**{**vars(result), "denied": denied})

    def ask(self, question: Question) -> AgentResult:
        """Get one filled-in form from a model, which sees only the question."""
        with tempfile.TemporaryDirectory() as empty:
            return self._session(
                Path(empty),
                question.text,
                question.form,
                question.model,
                ("Read",),
                question.usd,
                question.seconds,
            )

    def _instructions(self, agent: str) -> str:
        """The agent's instructions: its worker file without the header."""
        text = (self.home / "agents" / f"{agent}.md").read_text("utf-8")
        return text.split("\n---", 1)[-1].strip() if text.startswith("---") else text

    def _may_change(self, order: StepOrder) -> list[str]:
        path = self.home / "permissions" / f"{order.agent}.json"
        allowed = read_json(path)["permissions"]["allow"]
        own = [
            rule.removeprefix("Edit(").removesuffix(")").removeprefix("./")
            for rule in allowed
            if rule.startswith("Edit(")
        ]
        code = order.code.may_change if order.code else ()
        return [*own, *(f"{APP}/{path}" for path in code)]

    def _session(
        self,
        folder: Path,
        prompt: str,
        form: Mapping[str, Any],
        model: str,
        tools: Sequence[str],
        usd: float,
        seconds: int,
    ) -> AgentResult:
        """Run a session, and turn every way it can end into a result."""
        if not self.environment.get(TOKEN):
            return AgentResult(ok=False, problem=NO_LOGIN, worth_a_retry=False)
        offered = sorted({name for tool in tools for name in TOOLS.get(tool, ())})
        command = [
            *self.program,
            "-p",
            prompt + ANSWER + json.dumps(form),
            "--silent",
            "--model",
            self.models.get(model, model),
            f"--available-tools={','.join(offered)}",
            "--allow-tool=write",
            "--no-ask-user",
            "--no-custom-instructions",
            "--disable-builtin-mcps",
            "--disallow-temp-dir",
            "--no-auto-update",
            "--no-experimental",
            f"--max-ai-credits={max(FEWEST_CREDITS, round(usd * 100))}",
        ]
        kept = {k: v for k, v in self.environment.items() if k in PASSED_ON and v}
        with tempfile.TemporaryDirectory() as home:
            env = {
                **kept,
                TOKEN: self.environment[TOKEN],
                # A new home, so that no saved setting or approval applies.
                "HOME": home,
                "COPILOT_HOME": str(Path(home) / "copilot"),
                "COPILOT_AUTO_UPDATE": "false",
            }
            try:
                done = subprocess.run(
                    command,
                    cwd=folder,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=seconds,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                problem = f"It was still working after {seconds // 60} minutes."
                return AgentResult(ok=False, problem=problem)
            except OSError as error:
                return AgentResult(ok=False, problem=f"Copilot didn't start: {error}")
        return read_answer(done.returncode, done.stdout, done.stderr, form)


def read_answer(
    code: int, stdout: str, stderr: str, form: Mapping[str, Any]
) -> AgentResult:
    """Find the filled-in form at the end of the answer. Copilot reports no cost."""
    if code:
        last = (stderr.strip().splitlines() or ["no message"])[-1]
        return AgentResult(ok=False, problem=f"Copilot stopped: {last[:300]}")
    decoder, found, at = json.JSONDecoder(), None, stdout.find("{")
    while at >= 0:
        try:
            value, end = decoder.raw_decode(stdout, at)
        except ValueError:
            end = at + 1
        else:
            if isinstance(value, dict) and not form_problems(form, value):
                found = value
        at = stdout.find("{", end)
    if found is None:
        return AgentResult(ok=False, problem="It finished without filling in its form.")
    return AgentResult(ok=True, answer=found)


def keep_allowed(work: Path, before: Path, may_change: Sequence[str]) -> list[str]:
    """Undo every change that isn't allowed. Returns the names of those files."""
    old, new = snapshot(before), snapshot(work)
    undone = sorted(
        name
        for name in old.keys() | new.keys()
        if old.get(name) != new.get(name) and not matches(name, may_change)
    )
    for name in undone:
        path = work / name
        if path.is_symlink() or path.is_file():
            path.unlink()
        if name in old:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(before / name, path, follow_symlinks=False)
    return undone
