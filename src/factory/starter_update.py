"""Later fixes in a starter kit, for the apps that were made from it before.

Three copies of each file are compared: as the starter gave it to the app, as the
starter has it now, and as the app has it. What only the starter changed is taken.
Where both changed different lines, both are kept. The rest is left as the app has
it, and named, so that a person can look.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from factory.config import App
from factory.errors import ConfigError
from factory.new_app import COMPLETE, KITS, TAKEN, copy_kit
from factory.starter_fit import put_back_what_cannot_work

# Under the commit in an app's note stands one line `left <commit> <file>` for each fix
# that could not be added, with the commit that the app's copy of that file still comes
# from. `first` stands for the app's own first commit. A note without `complete` is from
# before left-out fixes were kept, so everything since then is looked at again. Only a
# file that the app has as the starter had it at that commit was surely taken.
# The first commit of an app that the factory made.
FIRST = "Start from the factory's starter kit"
# A merge of these line by line can give a file that no tool accepts.
NEVER_MERGED = ("package-lock.json",)
# In these the order of two whole additions, such as two methods, makes no difference.
ADDED_TO = (".java", ".ts", ".tsx", ".css", ".md")
PAIRS = ((b"{", b"}"), (b"(", b")"), (b"[", b"]"))
CLASH = re.compile(
    rb"^<<<<<<< own\r?\n(.*?)^\|{7} old\r?\n(.*?)^=======\r?\n(.*?)^>>>>>>> new\r?\n",
    re.MULTILINE | re.DOTALL,
)
MARK = re.compile(rb"^(?:<<<<<<< own|>>>>>>> new)", re.MULTILINE)
MOST_CLASHES = 127
# The scan behind sign-in, and what only an app with the starter's sign-in has.
SCAN_SIGN_IN = "e2e/signed-in.mjs"
SIGN_IN_STEP = "/code-setup"
# The starter's example walk, and the menu link that it clicks.
WALKS = "e2e/walks.mjs"
WALKED_LINK = "Team"
# The tour of all screens, and what only it uses.
TOUR = "e2e/tour.mjs"
TOUR_HELPERS = ("e2e/failures.mjs", "e2e/pages.mjs")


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
        taken, earlier, unsure = _note(copy)
        if unsure and _knows(factory_home, unsure):
            then = Path(made, "then")
            _as_given(factory_home, app.starter, app, copy, then, unsure, {})
            same = (n for n in _files(then) if _read(then / n) == _read(copy / n))
            earlier = dict.fromkeys(same, unsure)
        _as_given(factory_home, app.starter, app, copy, before, taken, earlier)
        done = merge(before, now, copy)
    if done.changed:
        head = _git(factory_home, "rev-parse", "HEAD").decode().strip()
        # A fix that was left out stays on offer: it is compared from where it was.
        waiting = [f"left {earlier.get(n, taken)} {n}" for n in done.left]
        note = "\n".join([head, COMPLETE, *waiting])
        (copy / TAKEN).write_text(f"{note}\n", "utf-8")
    return done


def _note(copy: Path) -> tuple[str, dict[str, str], str]:
    """The commit the app's files come from, and the older one of each file left out.

    The last word is the commit of a note that doesn't say what was left out.
    """
    note = copy / TAKEN
    if not note.is_file():
        return "first", {}, ""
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
    if COMPLETE not in others:
        return "first", earlier, taken.strip()
    return taken.strip(), earlier, ""


def _is_commit(text: str) -> bool:
    return len(text) == 40 and all(c in "0123456789abcdef" for c in text)


def merge(before: Path, now: Path, app: Path) -> Update:
    """Change the files in `app` by what changed from `before` to `now`."""
    taken: dict[str, bytes | None] = {}
    left: list[str] = []
    for name in sorted(_files(before) | _files(now)):
        old, new, own = (_read(root / name) for root in (before, now, app))
        if old == new or own == new:
            continue
        if own == old:
            _write(app / name, new, now / name)
            taken[name] = own
            continue
        both = _both(name, old, new, own)
        if both is None:
            left.append(name)
        elif both != own:
            (app / name).write_bytes(both)
            taken[name] = own
    left += put_back_what_cannot_work(now, app, taken, left)
    # A new test tool can expect screens or a sign-in that the app has made its own.
    if taken.get(SCAN_SIGN_IN, b"") is None and not _signs_in_as_the_starter(app):
        (app / SCAN_SIGN_IN).unlink()
        del taken[SCAN_SIGN_IN]
        left.append(SCAN_SIGN_IN)
    tour = _read(app / TOUR) or b""
    for name in TOUR_HELPERS:
        # Beside a tour of the app's own, nobody would use them.
        if taken.get(name, b"") is None and Path(name).name.encode() not in tour:
            (app / name).unlink()
            del taken[name]
            left.append(name)
    if taken.get(WALKS, b"") is None and not _has_the_walked_link(app):
        _empty_the_walks(app / WALKS)
    return Update(tuple(taken), tuple(sorted(left)))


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
            "a fix needs something that the app doesn't have or has made its own. "
            "The starter's fix may still be wanted there:",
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
        if not _knows(factory_home, commit):
            raise ConfigError(
                f"The {TAKEN} file of {app.name} names a commit that this copy of the "
                f"factory doesn't have: {commit}"
            )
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
    entries = [entry.split(b"\t", 1) for entry in listed.split(b"\0") if entry]
    files = [(about.split(), name.decode()) for about, name in entries]
    files = [one for one in files if one[0][0] in (b"100644", b"100755")]
    contents = _contents(repo, [about[2] for about, _ in files])
    for (about, name), content in zip(files, contents, strict=True):
        path = target / name
        if not path.resolve().is_relative_to(target.resolve()):
            raise ConfigError(f"A file's name leads outside the app: {name!r}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        if about[0] == b"100755":
            path.chmod(0o755)


def _contents(repo: Path, blobs: list[bytes]) -> Iterator[bytes]:
    """What stands in many files. One call of git for each would take long."""
    told = _git(repo, "cat-file", "--batch", said=b"".join(b + b"\n" for b in blobs))
    at = 0
    for _ in blobs:
        start = told.index(b"\n", at) + 1
        end = start + int(told[at:start].split()[2])
        yield told[start:end]
        at = end + 1


def _knows(repo: Path, commit: str) -> bool:
    command = ["git", "-C", str(repo), "cat-file", "-e", f"{commit}^{{commit}}"]
    return subprocess.run(command, capture_output=True).returncode == 0


def _git(repo: Path, *words: str, said: bytes | None = None) -> bytes:
    command = ["git", "-C", str(repo), *words]
    done = subprocess.run(command, input=said, capture_output=True)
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
        labels = ("-L", "own", "-L", "old", "-L", "new")
        command = ["git", "merge-file", "-p", "--quiet", "--diff3", *labels]
        done = subprocess.run([*command, *map(str, paths)], capture_output=True)
    if done.returncode == 0:
        return done.stdout
    # It says how many places clash. More than that means that it could not work.
    if done.returncode > MOST_CLASHES or not name.endswith(ADDED_TO):
        return None
    return _with_both_additions(done.stdout)


def _with_both_additions(merged: bytes) -> bytes | None:
    """Both additions, where the app and the starter added something at the same place.

    So a page of the app's own and a new one of the starter's both get their route.
    Where either changed what was there, or an addition isn't whole, nobody can tell.
    """

    def both(clash: re.Match[bytes]) -> bytes:
        own, old, new = clash.groups()
        whole = all(
            one.count(a) == one.count(b) for one in (own, new) for a, b in PAIRS
        )
        twice = {line.strip() for line in own.splitlines() if len(line.strip()) > 1}
        twice &= {line.strip() for line in new.splitlines()}
        return clash[0] if old or twice or not whole else new + own

    text = CLASH.sub(both, merged)
    return None if MARK.search(text) else text
