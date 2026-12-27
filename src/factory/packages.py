"""The packages an app is built from, and the weak ones among them.

Lists are read from the app's own files, so nothing of the app is run for them. Java is
the exception: Maven works out the full list, on the code as it was before the change.
Gradle's list is the lock file that it keeps in the app.
The known weak points come from OSV (osv.dev), a free public list.
"""

from __future__ import annotations

import json
import re
import time
import tomllib
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

from factory.errors import RecordError

OSV = "https://api.osv.dev/v1"
BATCH = 500
TRIES = 3
# Folders that hold other people's code or build results, not the app's own files.
NOT_OURS = ("node_modules", "target", "build", "dist", ".venv", ".git")
PINNED = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9._-]*)(?:\[[^\]]*\])?\s*==\s*([^\s;\\]+)")
SERIOUS = ("HIGH", "CRITICAL")
REGISTRY = "https://registry.npmjs.org/"
LOCKED = re.compile(r"^([A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+):([^=:\s]+)=")
LOCK_NAME = re.compile(
    r"(?:[A-Za-z0-9_@][A-Za-z0-9_.@-]*/)*(package-lock\.json|go\.sum|Cargo\.lock)"
)
CRATES = "registry+https://github.com/rust-lang/crates.io-index"
PYTHON_LOCKS = ("poetry.lock", "uv.lock")
GO_SUM = re.compile(r"(\S+) v(\S+?)(/go\.mod)? h1:[A-Za-z0-9+/]+=*")

# Ask OSV: with a body it's a POST, and without one a GET.
Ask = Callable[[str, Mapping[str, Any] | None], Mapping[str, Any]]


@dataclass(frozen=True)
class Package:
    """One package that the app uses, in one version."""

    # "npm", "PyPI", "Maven", "Go", "crates.io" or "NuGet", as OSV calls them
    ecosystem: str
    name: str
    version: str
    licence: str = ""

    @property
    def purl(self) -> str:
        """The package's name in the form that security tools share."""
        kinds = {"npm": "npm", "PyPI": "pypi", "Maven": "maven", "NuGet": "nuget"}
        kind = (kinds | {"Go": "golang", "crates.io": "cargo"})[self.ecosystem]
        name = self.name.replace(":", "/").replace("@", "%40")
        # Go's versions start with a v, which OSV leaves out.
        version = f"v{self.version}" if self.ecosystem == "Go" else self.version
        return f"pkg:{kind}/{name}@{version}"


@dataclass(frozen=True)
class Weakness:
    """A known weak point in one of the app's packages."""

    name: str  # OSV's name for it
    package: Package
    summary: str
    serious: bool
    fixed_in: tuple[str, ...] = ()


def own_files(folder: Path, pattern: str) -> list[Path]:
    """The app's own files of one kind, without those of other people."""
    return sorted(
        path
        for path in folder.rglob(pattern)
        if path.is_file()
        and not path.is_symlink()
        and not set(path.relative_to(folder).parts[:-1]) & set(NOT_OURS)
    )


def safe_lock(name: str, text: str) -> bool:
    """Whether a lock file may go into an app.

    npm and Rust packages must all come from their public registry. Go checks its
    packages against a public record itself, so its file only has to look like one.
    """
    named = LOCK_NAME.fullmatch(name)
    if not named:
        return False
    try:
        if named[1] == "go.sum":
            return all(GO_SUM.fullmatch(line) for line in text.splitlines() if line)
        if named[1] == "Cargo.lock":
            locked = tomllib.loads(text)["package"]
            return all(str(entry.get("source", CRATES)) == CRATES for entry in locked)
        entries = json.loads(text)["packages"].values()
        return all(
            str(entry.get("resolved", REGISTRY)).startswith(REGISTRY)
            for entry in entries
        )
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def listed(folder: Path) -> tuple[list[Package], list[str]]:
    """The packages that an app's own files name, and what couldn't be checked.

    These are npm and Python packages, and Gradle's, Go's, Rust's and .NET's where the
    app has a lock file.
    """
    found: list[Package] = []
    skipped: list[str] = []
    for path in own_files(folder, "package-lock.json"):
        found += _from_lock(path, folder)
    for path in own_files(folder, "package.json"):
        if not (path.parent / "package-lock.json").is_file():
            where = path.relative_to(folder).as_posix()
            skipped.append(f"{where} has no package-lock.json next to it.")
    for path in own_files(folder, "requirements*.txt"):
        packages, loose = _from_requirements(path)
        found += packages
        if loose:
            where = path.relative_to(folder).as_posix()
            skipped.append(f"{where} has no exact version for {', '.join(loose[:8])}.")
    for name in PYTHON_LOCKS:
        for path in own_files(folder, name):
            found += _from_python_lock(path, folder)
    for path in own_files(folder, "pyproject.toml"):
        if _needs_python(path) and not _python_versions_beside(path.parent):
            where = path.relative_to(folder).as_posix()
            skipped.append(f"{where} has no lock file or requirements.txt next to it.")
    for path in own_files(folder, "packages.lock.json"):
        found += _from_nuget_lock(path, folder)
    for path in own_files(folder, "*.csproj"):
        needs = "<PackageReference" in path.read_text("utf-8", errors="replace")
        if needs and not (path.parent / "packages.lock.json").is_file():
            where = path.relative_to(folder).as_posix()
            skipped.append(f"{where} has no packages.lock.json next to it.")
    locks = own_files(folder, "gradle.lockfile")
    for path in locks:
        found += _from_gradle_lock(path)
    if not locks and own_files(folder, "build.gradle*"):
        skipped.append(
            "The Gradle packages weren't checked: there is no gradle.lockfile."
        )
    for path in own_files(folder, "go.sum"):
        found += _from_go_sum(path)
    for path in own_files(folder, "go.mod"):
        needs = "require" in path.read_text(encoding="utf-8", errors="replace")
        if needs and not (path.parent / "go.sum").is_file():
            where = path.relative_to(folder).as_posix()
            skipped.append(f"{where} has no go.sum next to it.")
    crates = own_files(folder, "Cargo.lock")
    for path in crates:
        found += _from_cargo_lock(path, folder)
    if not crates and own_files(folder, "Cargo.toml"):
        skipped.append("The Rust packages weren't checked: there is no Cargo.lock.")
    return sorted(set(found), key=_order), skipped


def _from_python_lock(path: Path, folder: Path) -> Iterator[Package]:
    """The packages in a Poetry or uv lock file."""
    try:
        entries = tomllib.loads(path.read_text(encoding="utf-8")).get("package", [])
        for entry in entries:
            source = entry.get("source", {})
            # uv lists the app and its own folders too.
            if not set(source) & {"virtual", "editable", "directory"}:
                yield Package("PyPI", str(entry["name"]), str(entry["version"]))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        where = path.relative_to(folder).as_posix()
        raise RecordError(f"{where} is damaged: {error}") from error


def _needs_python(path: Path) -> bool:
    """Whether a pyproject.toml asks for any package."""
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8", errors="replace"))
        poetry = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
        named = data.get("project", {}).get("dependencies", [])
        return bool(named) or bool(set(poetry) - {"python"})
    except (ValueError, TypeError, AttributeError):
        # A file that can't be read may ask for anything.
        return True


def _python_versions_beside(place: Path) -> bool:
    return any((place / name).is_file() for name in PYTHON_LOCKS) or any(
        place.glob("requirements*.txt")
    )


def _from_nuget_lock(path: Path, folder: Path) -> Iterator[Package]:
    """The packages in a .NET lock file, which lists them for each framework."""
    try:
        frameworks = json.loads(path.read_text(encoding="utf-8-sig"))["dependencies"]
        for entries in frameworks.values():
            for name, entry in entries.items():
                # A "Project" entry is one of the app's own projects.
                if entry.get("type") != "Project":
                    yield Package("NuGet", name, str(entry["resolved"]))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        where = path.relative_to(folder).as_posix()
        raise RecordError(f"{where} is damaged: {error}") from error


def _from_go_sum(path: Path) -> Iterator[Package]:
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        # A line for a go.mod alone is a version that was only looked at.
        if (summed := GO_SUM.fullmatch(line)) and not summed[3]:
            yield Package("Go", summed[1], summed[2])


def _from_cargo_lock(path: Path, folder: Path) -> Iterator[Package]:
    try:
        entries = tomllib.loads(path.read_text(encoding="utf-8")).get("package", [])
    except ValueError as error:
        where = path.relative_to(folder).as_posix()
        raise RecordError(f"{where} is damaged: {error}") from error
    for entry in entries:
        # A package without a source is one of the app's own folders.
        if "source" in entry:
            yield Package("crates.io", str(entry["name"]), str(entry["version"]))


def _from_lock(path: Path, folder: Path) -> Iterator[Package]:
    try:
        entries = json.loads(path.read_text(encoding="utf-8")).get("packages", {})
    except (ValueError, AttributeError) as error:
        where = path.relative_to(folder).as_posix()
        raise RecordError(f"{where} is damaged: {error}") from error
    for place, entry in entries.items():
        # The empty place is the app itself, and a link is one of its own folders.
        if "node_modules/" not in place or entry.get("link"):
            continue
        name = entry.get("name") or place.rsplit("node_modules/", 1)[1]
        if "version" in entry:
            licence = entry.get("license")
            yield Package(
                "npm",
                name,
                entry["version"],
                licence if isinstance(licence, str) else "",
            )


def _from_requirements(path: Path) -> tuple[list[Package], list[str]]:
    found, loose = [], []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-")):
            continue
        pinned = PINNED.match(line)
        if pinned:
            name = re.sub(r"[-_.]+", "-", pinned[1]).lower()
            found.append(Package("PyPI", name, pinned[2]))
        else:
            loose.append(re.split(r"[\s<>=~!;\[]", line, maxsplit=1)[0])
    return found, loose


def _from_gradle_lock(path: Path) -> Iterator[Package]:
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if locked := LOCKED.match(line):
            yield Package("Maven", locked[1], locked[2])


def maven_projects(folder: Path) -> list[Path]:
    """The top pom.xml files. Their modules come with them."""
    found = own_files(folder, "pom.xml")
    return [
        path
        for path in found
        if not any(
            other.parent in path.parent.parents for other in found if other != path
        )
    ]


def declared_maven(folder: Path) -> dict[str, str]:
    """What the pom.xml files name themselves, with a version where it's written."""
    found: dict[str, str] = {}
    for path in own_files(folder, "pom.xml"):
        try:
            root = ElementTree.parse(path).getroot()
        except (ElementTree.ParseError, DefusedXmlException) as error:
            where = path.relative_to(folder).as_posix()
            raise RecordError(f"{where} is damaged: {error}") from error
        if root is None:
            continue
        space = root.tag[: root.tag.index("}") + 1] if "}" in root.tag else ""
        values = {
            entry.tag.removeprefix(space): (entry.text or "").strip()
            for entry in root.findall(f"{space}properties/*")
        }
        for kind in ("dependency", "plugin"):
            for entry in root.iter(f"{space}{kind}"):
                group = entry.findtext(f"{space}groupId", "org.apache.maven.plugins")
                artifact = entry.findtext(f"{space}artifactId", "")
                version = entry.findtext(f"{space}version", "").strip()
                named = re.fullmatch(r"\$\{(.+)\}", version)
                if named:
                    version = values.get(named[1], "")
                name = f"{group.strip()}:{artifact.strip()}"
                found[name] = version or found.get(name, "")
    return found


def read_bom(path: Path) -> list[Package]:
    """The packages in a list that the CycloneDX tool wrote for Maven."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise RecordError(f"There is no list of the Java packages: {error}") from error
    return [
        Package(
            "Maven",
            f"{entry.get('group', '')}:{entry['name']}",
            entry.get("version", ""),
            _licence(entry.get("licenses", [])),
        )
        for entry in data.get("components", [])
        # The app's own modules have no address to download them from.
        if str(entry.get("purl", "")).startswith("pkg:maven/")
    ]


def _licence(entries: Sequence[Mapping[str, Any]]) -> str:
    names = [
        entry.get("expression")
        or (entry.get("license") or {}).get("id")
        or (entry.get("license") or {}).get("name", "")
        for entry in entries
    ]
    return " OR ".join(name for name in names if name)


def with_changes(
    full: Sequence[Package], before: Mapping[str, str], after: Mapping[str, str]
) -> tuple[list[Package], list[str]]:
    """The Java packages after a change, without running anything of the change.

    `full` is the list from before. Only what the pom.xml files now name differently
    is put in. What those packages bring with them shows in the next run.
    """
    changed = {name: v for name, v in after.items() if before.get(name) != v}
    found = [package for package in full if not changed.get(package.name)]
    found += [Package("Maven", name, v) for name, v in changed.items() if v]
    skipped = [
        f"{name} is new, and its version comes from elsewhere, so it wasn't checked."
        for name, version in changed.items()
        if not version and name not in before
    ]
    return sorted(set(found), key=_order), skipped


def weaknesses(packages: Sequence[Package], ask: Ask | None = None) -> list[Weakness]:
    """The known weak points of these packages, each of them once."""
    ask = ask or _ask_osv
    hits: list[tuple[Package, str]] = []
    for start in range(0, len(packages), BATCH):
        batch = packages[start : start + BATCH]
        queries = [
            {
                "package": {"name": p.name, "ecosystem": p.ecosystem},
                "version": p.version,
            }
            for p in batch
        ]
        results = ask("querybatch", {"queries": queries}).get("results", [])
        if len(results) != len(batch):
            raise RecordError("The list of weak packages answered with gaps.")
        hits += [
            (package, entry["id"])
            for package, result in zip(batch, results, strict=True)
            for entry in result.get("vulns", [])
        ]
    details = {name: ask(f"vulns/{name}", None) for name in {name for _, name in hits}}
    return list(_merged(hits, details))


def _merged(
    hits: Iterable[tuple[Package, str]], details: Mapping[str, Mapping[str, Any]]
) -> Iterator[Weakness]:
    """One weak point often has several names. The one with a rating stands for it."""
    seen: set[tuple[Package, str]] = set()
    rated = sorted(hits, key=lambda hit: (not _rating(details[hit[1]]), hit[1]))
    for package, name in rated:
        data = details[name]
        names = {name, *data.get("aliases", [])}
        if data.get("withdrawn") or any((package, each) in seen for each in names):
            continue
        seen |= {(package, each) for each in names}
        rating = _rating(data)
        yield Weakness(
            name,
            package,
            " ".join(str(data.get("summary", "")).split())[:200],
            # Without a rating nobody can say that it's harmless.
            not rating or rating in SERIOUS or name.startswith("MAL-"),
            _fixed_in(data, package),
        )


def _rating(data: Mapping[str, Any]) -> str:
    return str((data.get("database_specific") or {}).get("severity", "")).upper()


def _fixed_in(data: Mapping[str, Any], package: Package) -> tuple[str, ...]:
    found = [
        event["fixed"]
        for affected in data.get("affected", [])
        if affected.get("package", {}).get("name") == package.name
        for span in affected.get("ranges", [])
        if span.get("type") != "GIT"
        for event in span.get("events", [])
        if "fixed" in event
    ]
    return tuple(dict.fromkeys(found))[:4]


def _order(package: Package) -> tuple[str, str, str]:
    return package.ecosystem, package.name, package.version


def _ask_osv(path: str, body: Mapping[str, Any] | None) -> Mapping[str, Any]:
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(f"{OSV}/{path}", data=data)
    for attempt in range(1, TRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as answer:
                return dict(json.load(answer))
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            if attempt == TRIES:
                raise RecordError(
                    f"The list of weak packages can't be read: {error}"
                ) from error
            time.sleep(2 * attempt)
    raise AssertionError("unreachable")
