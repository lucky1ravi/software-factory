"""Later fixes in a starter kit, for the apps that were made from it before.

Three copies of each file are compared: as the starter gave it to the app, as the
starter has it now, and as the app has it. What only the starter changed is taken.
Where both changed different lines, both are kept. The rest is left as the app has
it, and named, so that a person can look.
"""

from __future__ import annotations

import posixpath
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from factory.config import App
from factory.errors import ConfigError
from factory.new_app import KITS, copy_kit

# The app's note of the factory's commit that its starter files were last taken from.
# Under it, one line `left <commit> <file>` for each fix that could not be added, with
# the commit that the app's copy of that file still comes from. `first` stands for the
# app's own first commit. A note without the line `complete` was written before left-out
# fixes were kept, so everything since the app was made is looked at again.
TAKEN = ".starter"
COMPLETE = "complete"
# The first commit of an app that the factory made.
FIRST = "Start from the factory's starter kit"
# A merge of these line by line can give a file that no tool accepts.
NEVER_MERGED = ("package-lock.json",)
# The scan behind sign-in, and what only an app with the starter's sign-in has.
SCAN_SIGN_IN = "e2e/signed-in.mjs"
SIGN_IN_STEP = "/code-setup"
# The starter's example walk, and the menu link that it clicks.
WALKS = "e2e/walks.mjs"
WALKED_LINK = "Team"
JAVA_IMPORT = re.compile(r"^import\s+(?:static\s+)?([\w.]+?)(\.\*)?;", re.MULTILINE)
SCREEN_IMPORT = re.compile(
    r"""^import\s+(?:type\s+)?([^;'"]*?)\s*from\s+["'](\.[^"']+)["']""", re.MULTILINE
)


@dataclass(frozen=True)
class Update:
    """What an update did to an app, and what it could not do."""

    changed: tuple[str, ...] = ()
    left: tuple[str, ...] = ()


def update_app(factory_home: Path, app: App, copy: Path) -> Update:
    """Put the starter's later fixes into `copy`, the app's repository with history."""
    if app.starter is None:
        raise ConfigError(f"{app.name} wasn't made from a starter, or isn't marked so.")
    kit = KITS[app.starter]
    with tempfile.TemporaryDirectory() as made:
        before, now = Path(made, "before"), Path(made, "now")
        copy_kit(factory_home / kit.folder, kit, app.name, now)
        taken, earlier = _note(copy)
        _as_given(factory_home, app.starter, app, copy, before, taken, earlier)
        done = merge(before, now, copy)
    if done.changed:
        head = _git(factory_home, "rev-parse", "HEAD").decode().strip()
        # A fix that was left out stays on offer: it is compared from where it was.
        waiting = [f"left {earlier.get(n, taken)} {n}" for n in done.left]
        note = "\n".join([head, COMPLETE, *waiting])
        (copy / TAKEN).write_text(f"{note}\n", "utf-8")
    return done


def _note(copy: Path) -> tuple[str, dict[str, str]]:
    """The commit the app's files come from, and the older one of each file left out."""
    note = copy / TAKEN
    if not note.is_file():
        return "first", {}
    taken, *others = note.read_text(encoding="utf-8").splitlines() or [""]
    earlier = {}
    for line in others:
        if line == COMPLETE:
            continue
        word, commit, name = (line.split(" ", 2) + ["", ""])[:3]
        if word != "left" or not name or not (commit == "first" or _is_commit(commit)):
            raise ConfigError(f"The app's {TAKEN} file doesn't read as it should.")
        earlier[name] = commit
    if not _is_commit(taken.strip()):
        raise ConfigError(f"The app's {TAKEN} file doesn't name a commit.")
    return (taken.strip() if COMPLETE in others else "first"), earlier


def _is_commit(text: str) -> bool:
    return len(text) == 40 and all(c in "0123456789abcdef" for c in text)


def merge(before: Path, now: Path, app: Path) -> Update:
    """Change the files in `app` by what changed from `before` to `now`."""
    changed, left = [], []
    for name in sorted(_files(before) | _files(now)):
        old, new, own = (_read(root / name) for root in (before, now, app))
        if old == new or own == new:
            continue
        if own == old:
            _write(app / name, new, now / name)
            changed.append(name)
            continue
        both = _both(name, old, new, own)
        if both is None:
            left.append(name)
        elif both != own:
            (app / name).write_bytes(both)
            changed.append(name)
    # A new file can lean on a part that the app has taken out or changed.
    new_files = [name for name in changed if not (before / name).is_file()]
    for name in _cannot_build(app, new_files):
        (app / name).unlink()
        changed.remove(name)
        left.append(name)
    # A new test tool can expect screens or a sign-in that the app has made its own.
    if SCAN_SIGN_IN in new_files and not _signs_in_as_the_starter(app):
        (app / SCAN_SIGN_IN).unlink()
        changed.remove(SCAN_SIGN_IN)
        left.append(SCAN_SIGN_IN)
    if WALKS in new_files and not _has_the_walked_link(app):
        _empty_the_walks(app / WALKS)
    return Update(tuple(changed), tuple(sorted(left)))


def _signs_in_as_the_starter(app: Path) -> bool:
    code = (app / "backend/src/main/java").rglob("*.java")
    return any(SIGN_IN_STEP in f.read_text("utf-8", errors="replace") for f in code)


def _has_the_walked_link(app: Path) -> bool:
    menu = app / "frontend/src/components/Layout.tsx"
    if not menu.is_file():
        return False
    text = menu.read_text("utf-8", errors="replace")
    return re.search(rf"""(>|["'])\s*{WALKED_LINK}\s*(<|["'])""", text) is not None


def _empty_the_walks(walks: Path) -> None:
    """Keep the file and what it says, for the app's own walks to be written into."""
    text = walks.read_text("utf-8")
    emptied = re.sub(
        r"export const walks = \[.*\];",
        "export const walks = [];",
        text,
        flags=re.DOTALL,
    )
    walks.write_text(emptied, encoding="utf-8")


def _cannot_build(app: Path, added: list[str]) -> list[str]:
    """The added files that can't work in the app, and those that go with them.

    A new feature comes whole or not at all: half of one, such as a door without its
    lock, is worse than none.
    """
    out: set[str] = set()
    while True:
        more = {n for n in added if n not in out and _misses(app, n, out)}
        more |= {n for n in added if n not in out and _package(n) in map(_package, out)}
        if not more:
            return sorted(out)
        out |= more


def _package(name: str) -> str:
    """The folder of a file. Java code and its tests share one package."""
    folder = name.rpartition("/")[0]
    return folder.replace("src/test/java/", "src/main/java/")


def _misses(app: Path, name: str, out: set[str]) -> bool:
    """Whether one file uses a part of the product that isn't there."""
    if name.endswith(".java"):
        return _misses_java(app, name, out)
    if name.endswith((".ts", ".tsx")):
        return _misses_screen(app, name, out)
    return False


def _misses_java(app: Path, name: str, out: set[str]) -> bool:
    text = (app / name).read_text(encoding="utf-8", errors="replace")
    module, _, inside = name.partition("src/")
    roots = [f"{module}src/{kind}/java" for kind in ("main", "test")]

    def there(path: str) -> bool:
        return path not in out and (app / path).is_file()

    for imported, every in JAVA_IMPORT.findall(text):
        parts = imported.split(".")
        # Only the product's own classes: a library's are not files in the app.
        if not any((app / root / "/".join(parts[:2])).is_dir() for root in roots):
            continue
        if every and any((app / root / "/".join(parts)).is_dir() for root in roots):
            continue
        if not any(
            there(f"{root}/{'/'.join(parts[:end])}.java")
            for root in roots
            for end in range(len(parts), 1, -1)
        ):
            return True
    return False


def _misses_screen(app: Path, name: str, out: set[str]) -> bool:
    text = (app / name).read_text(encoding="utf-8", errors="replace")
    for wanted, path in SCREEN_IMPORT.findall(text):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
        places = (target, f"{target}.ts", f"{target}.tsx", f"{target}/index.ts")
        found = next((p for p in places if p not in out and (app / p).is_file()), None)
        if found is None:
            return True
        if not found.endswith((".ts", ".tsx")):
            continue
        given = (app / found).read_text(encoding="utf-8", errors="replace")
        if "export * from" in given:
            continue
        braces = re.search(r"\{([^}]*)\}", wanted)
        for part in (braces[1] if braces else "").split(","):
            used = part.strip().removeprefix("type ").split(" as ")[0].strip()
            if used and not re.search(
                rf"export\s+(?:default\s+)?(?:async\s+)?(?:abstract\s+)?"
                rf"(?:function|const|let|class|interface|type|enum)\s+{used}\b"
                rf"|export\s+(?:type\s+)?\{{[^}}]*\b{used}\b",
                given,
            ):
                return True
    return False


def words(app: App, done: Update) -> str:
    """The text of the pull request."""
    lines = [
        f"Fixes made in the factory's starter kit after {app.name} was created.",
        "",
        "The app's own changes are kept. **Run the app's tests before you merge.**",
        "",
        "Changed:",
        *[f"- `{name}`" for name in done.changed],
    ]
    if done.left:
        lines += [
            "",
            "Not changed or not added, because the app has changed the same lines, or "
            "no longer has what a new file needs. The starter's fix may still be "
            "wanted there:",
            *[f"- `{name}`" for name in done.left],
        ]
    return "\n".join(lines) + "\n"


def _folders_of(starter: str) -> tuple[str, str]:
    """Where the starter is, and where it was before all starters had one folder.

    An app may have been made before that, and its files are read from that time.
    """
    before = "starter" if starter == "web" else f"starter-{starter}"
    return KITS[starter].folder, before


def _as_given(
    factory_home: Path,
    starter: str,
    app: App,
    copy: Path,
    target: Path,
    taken: str,
    earlier: dict[str, str],
) -> None:
    """The starter's files as the app last took them."""

    def write(commit: str, into: Path) -> None:
        if commit == "first":
            first = _git(copy, "rev-list", "--max-parents=0", "HEAD").decode()
            start = first.split()[0]
            if _git(copy, "log", "-1", "--format=%s", start).decode().strip() != FIRST:
                raise ConfigError(f"{app.name} didn't start as a copy of a starter.")
            _unpack(copy, start, into)
            return
        then = into.parent / f"then-{commit}"
        folders = _folders_of(starter)
        _unpack(factory_home, commit, then, *folders)
        given = next((then / f for f in folders if (then / f).is_dir()), None)
        if given is None:
            raise ConfigError(f"The factory had no such starter at {commit}.")
        copy_kit(given, KITS[starter], app.name, into)

    write(taken, target)
    others: dict[str, Path] = {}
    for name, commit in earlier.items():
        if commit not in others:
            others[commit] = target.parent / f"as-{commit}"
            write(commit, others[commit])
        old = others[commit] / name
        path = target / name
        if not path.resolve().is_relative_to(target.resolve()):
            raise ConfigError(f"A file's name leads outside the app: {name!r}")
        if old.is_file():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(old.read_bytes())
        else:
            path.unlink(missing_ok=True)


def _unpack(repo: Path, commit: str, target: Path, *paths: str) -> None:
    """Write out the files of a commit. Links and other special entries are left."""
    listed = _git(repo, "ls-tree", "-r", "-z", "--full-tree", commit, "--", *paths)
    for entry in filter(None, listed.split(b"\0")):
        about, name = entry.split(b"\t", 1)
        mode, _, blob = about.split()
        if mode not in (b"100644", b"100755"):
            continue
        path = target / name.decode()
        if not path.resolve().is_relative_to(target.resolve()):
            raise ConfigError(f"A file's name leads outside the app: {name!r}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_git(repo, "cat-file", "blob", blob.decode()))
        if mode == b"100755":
            path.chmod(0o755)


def _git(repo: Path, *words: str) -> bytes:
    done = subprocess.run(["git", "-C", str(repo), *words], capture_output=True)
    if done.returncode:
        raise ConfigError(f"git {words[0]} failed: {done.stderr.decode().strip()}")
    return done.stdout


def _files(root: Path) -> set[str]:
    found = (path for path in root.rglob("*") if path.is_file())
    return {path.relative_to(root).as_posix() for path in found}


def _read(path: Path) -> bytes | None:
    # A link could point anywhere, so it is never read or written through.
    if path.is_symlink():
        return b"link"
    return path.read_bytes() if path.is_file() else None


def _write(target: Path, content: bytes | None, source: Path) -> None:
    if content is None:
        target.unlink()
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    target.chmod(source.stat().st_mode)


def _both(
    name: str, old: bytes | None, new: bytes | None, own: bytes | None
) -> bytes | None:
    """The app's file with the starter's change in it, if the two don't clash."""
    if old is None or new is None or own is None:
        return None
    if Path(name).name in NEVER_MERGED or any(
        b"\0" in text for text in (old, new, own)
    ):
        return None
    with tempfile.TemporaryDirectory() as place:
        paths = []
        for label, text in (("own", own), ("old", old), ("new", new)):
            paths.append(Path(place, label))
            paths[-1].write_bytes(text)
        done = subprocess.run(
            ["git", "merge-file", "-p", "--quiet", *map(str, paths)],
            capture_output=True,
        )
    return done.stdout if done.returncode == 0 else None
