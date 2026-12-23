"""Security checks that the control program runs on an app. No AI takes part.

Three things are looked at: unsafe code and hard-coded passwords (with Semgrep), known
weak packages, and licences that don't allow use in a closed product. A change is
judged by what it adds. What was wrong before is listed for a person, and stops nothing.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from factory.errors import ConfigError, RecordError
from factory.packages import NOT_OURS, Ask, Package, listed, weaknesses

SETTINGS = ".factory/security.yaml"
SECONDS = 900
BLOCKING = ("ERROR", "CRITICAL", "HIGH")
# Test code holds made-up passwords and risky calls on purpose, and users never run it.
# Texts such as a README only talk about code.
NOT_SCANNED = (
    "*.md",
    "test/",
    "tests/",
    "__tests__/",
    "heldout/",
    "*.test.*",
    "*.spec.*",
    "test_*.py",
    "*_test.py",
    "*Test.java",
    "*Tests.java",
)
MOST_SHOWN = 30


@dataclass(frozen=True)
class Accepted:
    """A finding that a person has looked at and accepts for a while, in one app."""

    app: str
    rule: str
    where: str
    why: str
    by: str
    until: str


@dataclass(frozen=True)
class ScanSettings:
    """What the checks use. It comes from the factory's repository, never the app's."""

    rules: str
    packs: tuple[str, ...] = ()
    blocked_licences: tuple[str, ...] = ()
    accepted: tuple[Accepted, ...] = ()

    @staticmethod
    def from_json(data: Mapping[str, Any]) -> ScanSettings:
        """Rebuild settings from a step's order."""
        return ScanSettings(
            data["rules"],
            tuple(data["packs"]),
            tuple(data["blocked_licences"]),
            tuple(Accepted(**entry) for entry in data["accepted"]),
        )


@dataclass(frozen=True)
class Problem:
    """One thing that a check found."""

    kind: str  # "code", "package" or "licence"
    rule: str
    where: str  # a file, or a package's name
    text: str
    serious: bool
    line: int = 0
    # Stays the same when the lines around it move.
    mark: str = ""

    @property
    def key(self) -> tuple[str, str, str, str]:
        """What makes two findings the same one."""
        return self.kind, self.rule, self.where, self.mark

    @property
    def said(self) -> str:
        """The finding in one line."""
        place = f"{self.where} line {self.line}" if self.line else self.where
        return f"{place}: {self.text} [{self.rule}]"


@dataclass(frozen=True)
class Scan:
    """What the checks found in one state of an app."""

    problems: tuple[Problem, ...] = ()
    packages: tuple[Package, ...] = ()
    skipped: tuple[str, ...] = ()

    @staticmethod
    def from_json(data: Mapping[str, Any]) -> Scan:
        """Rebuild a scan from its file."""
        return Scan(
            tuple(Problem(**entry) for entry in data["problems"]),
            tuple(Package(**entry) for entry in data["packages"]),
            tuple(data["skipped"]),
        )


@dataclass(frozen=True)
class Scans:
    """The app before and after a change, side by side."""

    before: Scan
    after: Scan
    accepted: tuple[Accepted, ...] = ()

    @property
    def new(self) -> list[Problem]:
        """What the change brought, without what a person has accepted."""
        left = Counter(problem.key for problem in self.before.problems)
        found = []
        for problem in self.after.problems:
            if left[problem.key]:
                left[problem.key] -= 1
            elif not self._is_accepted(problem):
                found.append(problem)
        return found

    @property
    def old(self) -> list[Problem]:
        """What is still there from before."""
        new = self.new
        return [
            p for p in self.after.problems if p not in new and not self._is_accepted(p)
        ]

    @property
    def allowed(self) -> list[Problem]:
        """What is there, but a person has accepted it."""
        return [p for p in self.after.problems if self._is_accepted(p)]

    @property
    def added_packages(self) -> list[Package]:
        """Packages that the app didn't use before the change."""
        had = {(p.ecosystem, p.name) for p in self.before.packages}
        return [p for p in self.after.packages if (p.ecosystem, p.name) not in had]

    def _is_accepted(self, problem: Problem) -> bool:
        return any(
            (each.rule, each.where) == (problem.rule, problem.where)
            for each in self.accepted
        )


def load_settings(home: Path, today: date, app: str) -> ScanSettings | None:
    """The factory's security settings. Without the file, nothing is checked.

    An accepted finding counts only for its app, and only until its date.
    """
    path = home / SETTINGS
    if not path.is_file():
        return None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        accepted = []
        for entry in data.get("accepted") or []:
            each = Accepted(**{**entry, "until": str(entry["until"])})
            if each.app == app and date.fromisoformat(each.until) >= today:
                accepted.append(each)
        return ScanSettings(
            (path.parent / data["rules"]).read_text(encoding="utf-8"),
            tuple(data.get("packs") or []),
            tuple(data.get("blocked_licences") or []),
            tuple(accepted),
        )
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as error:
        raise ConfigError(f"{SETTINGS} is wrong: {error}") from error


def scan(
    folder: Path,
    settings: ScanSettings,
    java: Sequence[Package] = (),
    skipped: Sequence[str] = (),
    ask: Ask | None = None,
) -> Scan:
    """Check an app as it lies in a folder. `java` is what Maven said it uses."""
    code, missed = _code_problems(folder, settings)
    packages, unlisted = listed(folder)
    packages += java
    found = [*code]
    for weak in weaknesses(packages, ask):
        fix = f" Fixed in {', '.join(weak.fixed_in)}." if weak.fixed_in else ""
        package = weak.package
        found.append(
            Problem(
                "package",
                weak.name,
                package.name,
                f"Version {package.version} is weak. {weak.summary}.{fix}",
                weak.serious,
            )
        )
    found += _licence_problems(packages, settings.blocked_licences)
    return Scan(tuple(found), tuple(packages), (*skipped, *missed, *unlisted))


def sbom(packages: Sequence[Package]) -> str:
    """The list of all packages, in the CycloneDX form that auditors ask for."""
    components = [
        {
            "type": "library",
            "name": p.name,
            "version": p.version,
            "purl": p.purl,
            **({"licenses": [{"license": {"name": p.licence}}]} if p.licence else {}),
        }
        for p in packages
    ]
    data = {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1}
    return json.dumps({**data, "components": components}, indent=1) + "\n"


def report(scans: Scans) -> str:
    """The result of the checks as a document for reviewers and people."""
    new, old = scans.new, scans.old
    lines = [
        "# Security checks",
        "",
        "The control program ran these checks on a clean machine. No AI takes part.",
        "A change can't go on with a new serious finding.",
        "",
        f"- New serious findings: {sum(p.serious for p in new)}",
        f"- New minor findings: {sum(not p.serious for p in new)}",
        f"- Serious findings that were there before: {sum(p.serious for p in old)}",
        f"- Minor findings that were there before: {sum(not p.serious for p in old)}",
        f"- Packages in use: {len(scans.after.packages)}, "
        f"new: {len(scans.added_packages)}",
    ]
    added = [
        f"{p.name} {p.version} ({p.licence or 'licence unknown'})"
        for p in scans.added_packages
    ]
    accepted = [
        f"{p.said}. Accepted by {each.by} until {each.until}: {each.why}"
        for p in scans.allowed
        for each in scans.accepted
        if (each.rule, each.where) == (p.rule, p.where)
    ]
    for title, entries in (
        ("New findings", [p.said for p in new]),
        ("New packages", added),
        ("Serious findings from before", _from_before(old)),
        ("Accepted by a person", accepted),
        ("Not checked", list(scans.after.skipped)),
    ):
        lines += ["", f"## {title}", ""]
        lines += [f"- {entry}" for entry in entries[:MOST_SHOWN]] or ["None"]
        if len(entries) > MOST_SHOWN:
            lines.append(f"- And {len(entries) - MOST_SHOWN} more.")
    return "\n".join(lines) + "\n"


def _from_before(old: Sequence[Problem]) -> list[str]:
    """One line for each old finding, but only one for each weak package."""
    serious = [p for p in old if p.serious]
    weak = Counter(p.where for p in serious if p.kind == "package")
    return [
        *(f"{name}: {count} serious weak points" for name, count in weak.items()),
        *(p.said for p in serious if p.kind != "package"),
    ]


def to_json(scans: Scans) -> dict[str, Any]:
    """Both sides, ready for a step's file."""
    return {"before": asdict(scans.before), "after": asdict(scans.after)}


def _licence_problems(
    packages: Sequence[Package], blocked: Sequence[str]
) -> Iterator[Problem]:
    for package in packages:
        # A package under "A OR B" may be used under either of them.
        choices = [c.strip(" ()") for c in package.licence.split(" OR ")]
        if package.licence and all(_is_blocked(c, blocked) for c in choices):
            yield Problem(
                "licence",
                "licence-not-allowed",
                package.name,
                f"Its licence, {package.licence}, doesn't allow use in a closed "
                "product. Use another package",
                True,
            )


def _is_blocked(licence: str, blocked: Sequence[str]) -> bool:
    name = licence.lower()
    if "classpath" in name:
        return False
    return any(name == b.lower() or name.startswith(f"{b.lower()}-") for b in blocked)


def _code_problems(
    folder: Path, settings: ScanSettings
) -> tuple[list[Problem], list[str]]:
    program = os.environ.get("FACTORY_SEMGREP", "semgrep")
    with tempfile.TemporaryDirectory() as place:
        copy = Path(place) / "code"
        # The app can't say what is left out: its own lists of that don't come along.
        shutil.copytree(
            folder,
            copy,
            symlinks=True,
            ignore=shutil.ignore_patterns(".semgrepignore", *NOT_OURS),
        )
        ignored = "".join(f"{line}\n" for line in NOT_SCANNED)
        (copy / ".semgrepignore").write_text(ignored, encoding="utf-8")
        rules = Path(place) / "rules.yaml"
        rules.write_text(settings.rules, encoding="utf-8")
        configs = [str(rules), *settings.packs]
        command = [
            program,
            "scan",
            "--metrics=off",
            "--disable-version-check",
            # A comment in the code must not be able to switch a rule off.
            "--disable-nosem",
            "--no-git-ignore",
            "--json",
            "--quiet",
            *(word for config in configs for word in ("--config", config)),
            ".",
        ]
        try:
            done = subprocess.run(
                command,
                cwd=copy,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=SECONDS,
                check=False,
            )
            data = json.loads(done.stdout)
        except FileNotFoundError as error:
            raise RecordError("The code scanner isn't installed here.") from error
        except (subprocess.TimeoutExpired, ValueError) as error:
            raise RecordError(f"The code scanner didn't finish: {error}") from error
        if done.returncode not in (0, 1):
            said = "; ".join(e.get("message", "") for e in data.get("errors", []))
            raise RecordError(f"The code scanner failed: {said[:600]}")
        missed = sorted(
            {
                f"{error['path']} couldn't be read fully by the code scanner."
                for error in data.get("errors", [])
                if error.get("path")
            }
        )
        return list(_findings(data.get("results", []), copy)), missed


def _findings(results: Sequence[Mapping[str, Any]], folder: Path) -> Iterator[Problem]:
    seen: set[tuple[str, str, int]] = set()
    texts: dict[str, list[str]] = {}
    for found in sorted(results, key=lambda r: (r["path"], r["start"]["line"])):
        name = found["path"].removeprefix("./")
        # A rule's full name says where its file lay. Its last part is the rule.
        rule = found["check_id"].rsplit(".", 1)[-1]
        start, end = found["start"]["line"], found["end"]["line"]
        if (name, rule, start) in seen:
            continue
        seen.add((name, rule, start))
        if name not in texts:
            path = folder / name
            texts[name] = path.read_text("utf-8", errors="replace").splitlines()
        # Only a mark of the lines is kept, because they may hold a password.
        lines = " ".join(" ".join(texts[name][start - 1 : end]).split())
        extra = found["extra"]
        yield Problem(
            "code",
            rule,
            name,
            " ".join(str(extra.get("message", "")).split())[:220].rstrip("."),
            str(extra.get("severity", "")).upper() in BLOCKING,
            start,
            hashlib.sha256(lines.encode()).hexdigest()[:16],
        )
