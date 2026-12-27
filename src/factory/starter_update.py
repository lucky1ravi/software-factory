"""Later fixes in a starter kit, for the apps that were made from it before.

Three copies of each file are compared: as the starter gave it to the app, as the
starter has it now, and as the app has it. What only the starter changed is taken.
Where both changed different lines, both are kept. The rest is left as the app has
it, and named, so that a person can look.
"""

from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from factory.config import App
from factory.errors import ConfigError
from factory.new_app import KITS, copy_kit

# The app's note of the factory's commit that its starter files were last taken from.
TAKEN = ".starter"
# The first commit of an app that the factory made.
FIRST = "Start from the factory's starter kit"
# A merge of these line by line can give a file that no tool accepts.
NEVER_MERGED = ("package-lock.json",)


@dataclass(frozen=True)
class Update:
    """What an update did to an app, and what it could not do."""

    changed: tuple[str, ...] = ()
    left: tuple[str, ...] = ()


def update_app(factory_home: Path, app: App, copy: Path) -> Update:
    """Put the starter's later fixes into `copy`, the app's repository with history."""
    if app.starter is None:
        raise ConfigError(f"{app.name} wasn't made from a starter, or isn't marked so.")
    kit = next(k for k in KITS.values() if k.folder == _folder_of(app.starter))
    with tempfile.TemporaryDirectory() as made:
        before, now = Path(made, "before"), Path(made, "now")
        copy_kit(factory_home / kit.folder, kit, app.name, now)
        _as_given(factory_home, kit.folder, app, copy, before)
        done = merge(before, now, copy)
    if done.changed:
        taken = _git(factory_home, "rev-parse", "HEAD").decode().strip()
        (copy / TAKEN).write_text(f"{taken}\n", encoding="utf-8")
    return done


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
    return Update(tuple(changed), tuple(left))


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
            "Not changed, because the app has changed the same lines. The starter's "
            "fix may still be wanted there:",
            *[f"- `{name}`" for name in done.left],
        ]
    return "\n".join(lines) + "\n"


def _folder_of(starter: str) -> str:
    return "starter" if starter == "web" else f"starter-{starter}"


def _as_given(
    factory_home: Path, folder: str, app: App, copy: Path, target: Path
) -> None:
    """The starter's files as the app last took them."""
    note = copy / TAKEN
    if note.is_file():
        taken = note.read_text(encoding="utf-8").strip()
        if not all(c in "0123456789abcdef" for c in taken) or len(taken) != 40:
            raise ConfigError(f"The app's {TAKEN} file doesn't name a commit.")
        then = target.parent / "then"
        _unpack(factory_home, taken, then, folder)
        kit = next(k for k in KITS.values() if k.folder == folder)
        copy_kit(then / folder, kit, app.name, target)
        return
    first = _git(copy, "rev-list", "--max-parents=0", "HEAD").decode().split()[0]
    if _git(copy, "log", "-1", "--format=%s", first).decode().strip() != FIRST:
        raise ConfigError(f"{app.name} didn't start as a copy of a starter.")
    _unpack(copy, first, target)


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
