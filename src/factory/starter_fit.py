"""Which of a starter's fixes can work in an app that has changed other files.

An update takes each file for itself. But files lean on each other: a page calls a
part, a class asks another one, a test looks at a page. Where the app has made one of
them its own, the fix of the other can break the app. Such a fix is put back here, and
stays on offer.
"""

from __future__ import annotations

import posixpath
import re
from pathlib import Path

JAVA_IMPORT = re.compile(r"^import\s+(?:static\s+)?([\w.]+?)(\.\*)?;", re.MULTILINE)
SCREEN_IMPORT = re.compile(
    r"""^import\s+(?:type\s+)?([^;'"]*?)\s*from\s+["'](\.[^"']+)["']""", re.MULTILINE
)
SCREENS = (".ts", ".tsx", ".mjs")
CODE = (".java", *SCREENS)
NOT_THE_APPS = {"node_modules", "target", "dist", "reports", ".git"}

# `String name(`, `UUID company,` and the like: what a class offers to others.
JAVA_NAME = re.compile(r"[\w>\]]\s+(\w+)(?=\s*[(,)=;])")
JAVA_METHOD = re.compile(r"(\w+|[>\]])\s+(\w+)(?=\s*\()")
NO_TYPE = {"return", "new", "throw", "else", "private"}
# `name:`, `name?:` and what is exported: the fields and parts that others can use.
SCREEN_NAME = re.compile(
    r"\b(\w+)(?=\??:)|\b(?:function|const|class|interface|type)\s+(\w+)"
)
TABLE_NAME = re.compile(
    r"\bcreate\s+table\s+(?:if\s+not\s+exists\s+)?(?:\w+\.)?(\w+)"
    r"|\badd\s+(?:column\s+)?(?:if\s+not\s+exists\s+)?(?!constraint\b|primary\b)(\w+)",
    re.IGNORECASE,
)
WORD = re.compile(r"\w+")
QUOTED = re.compile(r"""["'`]([^"'`\n]*)["'`]""")
STYLE = re.compile(r"\.([a-z][\w-]*)")

STEP = re.compile(r"/db/(migration|sample)/V(\d+)(?:__\w+)?\.sql$")
SETTING = re.compile(r"\bvar\.(\w+)")
LOOK = "frontend/src/index.css"
PARTS = "frontend/src/kit/"
PARTS_LOOK = "kit/kit.css"


def put_back_what_cannot_work(
    now: Path, app: Path, taken: dict[str, bytes | None], left: list[str]
) -> list[str]:
    """Undo each taken fix that would break the app, and give back their names.

    `taken` has the app's own content of each file, or None where it had none. What is
    put back leaves `taken`. One fix put back can be what another one needs, so this
    goes on until nothing changes.
    """
    back: list[str] = []
    while True:
        names = [n for n in taken if _cannot_stay(now, app, n, taken, [*left, *back])]
        # A new feature comes whole or not at all: half of one, such as a door without
        # its lock, is worse than none.
        halves = {_package(n) for n in [*names, *back] if not _was_there(app, n, taken)}
        names += [
            n
            for n, own in taken.items()
            if own is None and n not in names and _package(n) in halves
        ]
        if not names:
            return back
        for name in names:
            own = taken.pop(name)
            if own is None:
                (app / name).unlink(missing_ok=True)
            else:
                (app / name).parent.mkdir(parents=True, exist_ok=True)
                (app / name).write_bytes(own)
        back += names


def _was_there(app: Path, name: str, taken: dict[str, bytes | None]) -> bool:
    return taken[name] is not None if name in taken else (app / name).exists()


def _cannot_stay(
    now: Path,
    app: Path,
    name: str,
    taken: dict[str, bytes | None],
    left: list[str],
) -> bool:
    step = STEP.search(f"/{name}")
    if step:
        return _step_clashes(now, app, name, step, taken)
    if not (app / name).is_file():
        # What the starter took away may live on in a fix that the app can't take.
        return name.endswith(CODE) and bool(left)
    if name == LOOK:
        # The new look of all screens, under pages that have kept the old one.
        return any(n.startswith("frontend/src/") and n.endswith(".tsx") for n in left)
    if name.endswith(".tf"):
        return _misses_setting(app, name)
    if not name.endswith(CODE):
        return False
    return (
        _misses_file(app, name)
        or _misses_look(now, app, name)
        or _leans_on_what_is_not_there(now, app, name, taken[name], left)
        or _still_used(app, name, taken[name])
    )


def _package(name: str) -> str:
    """The folder of a file. Java code and its tests share one package."""
    folder = name.rpartition("/")[0]
    return folder.replace("src/test/java/", "src/main/java/")


# --- the database


def _step_clashes(
    now: Path,
    app: Path,
    name: str,
    step: re.Match[str],
    taken: dict[str, bytes | None],
) -> bool:
    """Whether a new step of the database comes before or beside the app's own."""
    number = int(step[2])
    if step[1] == "sample":
        # Made-up data for a step fits only that step.
        steps = Path(name.replace("/test/", "/main/")).parent.parent / "migration"
        same = [f.name for f in (now / steps).glob(f"V{number}__*.sql")]
        return not all((app / steps / n).is_file() for n in same)
    if taken[name] is not None:
        return False
    others = (
        f for f in (app / name).parent.glob("V*__*.sql") if f.name != Path(name).name
    )
    prefix = name.rpartition("/")[0]
    own = [
        int(found[1])
        for f in others
        if taken.get(f"{prefix}/{f.name}", b"") is not None
        and (found := re.match(r"V(\d+)__", f.name))
    ]
    return number <= max(own, default=0)


def _misses_setting(app: Path, name: str) -> bool:
    files = [f for f in (app / name).parent.glob("*.tf")]
    given = "\n".join(_text(f) for f in files)
    used = SETTING.findall(_text(app / name))
    return any(not re.search(rf'variable\s+"{v}"', given) for v in used)


# --- code


def _misses_look(now: Path, app: Path, name: str) -> bool:
    """Whether a screen has styles by name that the app doesn't know."""
    if name.startswith(PARTS) or not name.endswith(".tsx"):
        return False
    text = _text(app / name)
    if PARTS_LOOK not in _text(app / LOOK) and any(
        target.startswith(PARTS) for target in _targets(name, text)
    ):
        return True
    used = {word for quoted in QUOTED.findall(text) for word in quoted.split()}
    return bool(used & (_styles(now) - _styles(app)))


def _styles(root: Path) -> set[str]:
    look = _text(root / LOOK)
    if PARTS_LOOK in look:
        look += _text(root / PARTS / "kit.css")
    return set(STYLE.findall(look))


def _leans_on_what_is_not_there(
    now: Path, app: Path, name: str, own: bytes | None, left: list[str]
) -> bool:
    """Whether a fix uses something new that the app's copy of another file lacks."""
    text = _text(app / name)
    if "/src/test/" in name and any(_package(name) == _package(n) for n in left):
        # It may look at the feature through its address, without naming its class.
        return True
    fresh = set(WORD.findall(text)) - set(WORD.findall(_decoded(own)))
    for other in _others(now, name):
        if _read(now / other) == _read(app / other):
            continue
        if other.endswith(".sql"):
            missing = _tables(now / other) - _tables(app / other)
        elif not _uses(name, text, other):
            continue
        elif _is_test(name) and other in left:
            return True
        else:
            missing = _offers(other, _text(now / other))
            missing -= _offers(other, _text(app / other))
        if fresh & missing:
            return True
    return False


def _still_used(app: Path, name: str, own: bytes | None) -> bool:
    """Whether the app uses something that the fix has taken away."""
    if own is None or not name.endswith(CODE):
        return False
    new = _text(app / name)
    gone = _offers(name, _decoded(own), only_calls=True) - set(WORD.findall(new))
    if not gone:
        return False
    for other in _others(app, name):
        text = _text(app / other)
        if not (other.endswith(CODE) and _uses(other, text, name)):
            continue
        if gone & set(WORD.findall(text)):
            return True
    return False


def _others(root: Path, name: str) -> list[str]:
    """The other files that this one can lean on, or that can lean on it."""
    top = name.split("/")[0]
    ends = (".java", ".sql") if name.endswith(".java") else SCREENS
    found = []
    for path in (root / top).rglob("*"):
        inside = path.relative_to(root)
        if path.suffix not in ends or NOT_THE_APPS & set(inside.parts):
            continue
        if path.is_file() and not path.is_symlink() and inside.as_posix() != name:
            found.append(inside.as_posix())
    return found


def _uses(name: str, text: str, other: str) -> bool:
    if name.endswith(".java"):
        kind = Path(other).stem
        return re.search(rf"\b{re.escape(kind)}\b", text) is not None
    bare = re.sub(r"(/index)?\.\w+$", "", other)
    return any(t in (other, bare) for t in _targets(name, text))


def _targets(name: str, text: str) -> list[str]:
    folder = posixpath.dirname(name)
    found = SCREEN_IMPORT.findall(text)
    return [posixpath.normpath(posixpath.join(folder, path)) for _, path in found]


def _offers(name: str, text: str, only_calls: bool = False) -> set[str]:
    if name.endswith(".java"):
        if only_calls:
            return {n for kind, n in JAVA_METHOD.findall(text) if kind not in NO_TYPE}
        return set(JAVA_NAME.findall(text))
    return {n for pair in SCREEN_NAME.findall(text) for n in pair if n}


def _tables(path: Path) -> set[str]:
    return {n for pair in TABLE_NAME.findall(_text(path)) for n in pair if n}


def _is_test(name: str) -> bool:
    return ".test." in name or "/src/test/" in name


def _misses_file(app: Path, name: str) -> bool:
    """Whether a file names a part of the product that isn't there."""
    if name.endswith(".java"):
        return _misses_java(app, name)
    return _misses_screen(app, name)


def _misses_java(app: Path, name: str) -> bool:
    module, _, _ = name.partition("src/")
    roots = [f"{module}src/{kind}/java" for kind in ("main", "test")]
    for imported, every in JAVA_IMPORT.findall(_text(app / name)):
        parts = imported.split(".")
        # Only the product's own classes: a library's are not files in the app.
        if not any((app / root / "/".join(parts[:2])).is_dir() for root in roots):
            continue
        if every and any((app / root / "/".join(parts)).is_dir() for root in roots):
            continue
        if not any(
            (app / root / f"{'/'.join(parts[:end])}.java").is_file()
            for root in roots
            for end in range(len(parts), 1, -1)
        ):
            return True
    return False


def _misses_screen(app: Path, name: str) -> bool:
    folder = posixpath.dirname(name)
    for wanted, path in SCREEN_IMPORT.findall(_text(app / name)):
        target = posixpath.normpath(posixpath.join(folder, path))
        places = (target, f"{target}.ts", f"{target}.tsx", f"{target}/index.ts")
        found = next((p for p in places if (app / p).is_file()), None)
        if found is None:
            return True
        if not found.endswith(SCREENS):
            continue
        given = _text(app / found)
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


# --- files


def _read(path: Path) -> bytes | None:
    if path.is_symlink() or not path.is_file():
        return None
    return path.read_bytes()


def _decoded(content: bytes | None) -> str:
    return (content or b"").decode("utf-8", errors="replace")


def _text(path: Path) -> str:
    return _decoded(_read(path))
