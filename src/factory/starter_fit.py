"""Which of a starter's fixes can work in an app that has changed other files.

An update takes each file for itself. But files lean on each other: a page calls a
part and asks the server, a class asks another one, a test looks at a page. Where the
app has made one of them its own, the fix of the other can break the app. Such a fix is
put back here, and stays on offer.

This is judged without a compiler, so it can be wrong. The app's own tests decide.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Collection
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from factory import starter_code as code
from factory.starter_code import CODE, SCREENS, WORD

NOT_THE_APPS = {"node_modules", "target", "dist", "reports", ".git"}
MAIN, TESTS = "/src/main/java/", "/src/test/java/"
PAGES = "frontend/src/"
LOOK = f"{PAGES}index.css"
ROUTES = f"{PAGES}App.tsx"
PARTS = f"{PAGES}kit/"
PARTS_LOOK = "kit/kit.css"
# These look for the words on the screens. The tour finds its way in old apps too.
LOOKS_FOR_WORDS = ("e2e/journey.spec.ts", "e2e/walks.mjs", "e2e/tour-data.mjs")

STEP = re.compile(r"/db/(migration|sample)/V(\d+)(?:__\w+)?\.sql$")
SETTING = re.compile(r"\bvar\.(\w+)")
KEY = re.compile(r"^\s*([a-z][\w-]*):", re.MULTILINE)
READS_SETTINGS = re.compile(r"@ConfigurationProperties\b|@Value\(")
# Spring makes one thing of each such class, and calls it by the class's name.
MADE_BY_SPRING = re.compile(
    r"^@(?:RestController|Controller|Service|Component|Repository|Configuration)\b",
    re.MULTILINE,
)
ARTIFACT = re.compile(r"<artifactId>([^<]+)</artifactId>")
LISTS = {"package.json": "package-lock.json", "package-lock.json": "package.json"}
# Files that name others, but hold no code: a workflow that runs a tool, for example.
NAMES_FILES = (".yml", ".yaml", ".sh", ".json", "Dockerfile")


def put_back_what_cannot_work(
    now: Path, app: Path, taken: dict[str, bytes | None], left: list[str]
) -> list[str]:
    """Undo each taken fix that would break the app, and give back their names.

    `taken` has the app's own content of each file, or None where it had none. What is
    put back leaves `taken`. One fix put back can be what another one needs, so this
    goes on until nothing changes.
    """
    update = _Update(_Files(now), _Files(app), taken, set(left))
    update.leave_out_what_the_app_threw_away()
    back: list[str] = []
    while names := update.unfit():
        for name in names:
            update.put_back(name)
        back += names
    return back


class _Files:
    """The files in a folder. Each one is read once."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self._read: dict[str, bytes | None] = {}
        self.names: set[str] = set()
        for folder, inner, files in os.walk(root):
            inner[:] = [name for name in inner if name not in NOT_THE_APPS]
            here = Path(folder).relative_to(root)
            self.names |= {(here / name).as_posix() for name in files}

    def read(self, name: str) -> bytes | None:
        """What is in a file, or None. A link could point anywhere, so it is empty."""
        if name not in self._read:
            path = self.root / name
            there = path.is_file() and not path.is_symlink()
            self._read[name] = path.read_bytes() if there else None
        return self._read[name]

    def text(self, name: str) -> str:
        return _decoded(self.read(name))

    def has(self, name: str) -> bool:
        return self.read(name) is not None

    def put(self, name: str, content: bytes | None) -> None:
        path = self.root / name
        if content is None:
            path.unlink(missing_ok=True)
            self.names.discard(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            self.names.add(name)
        self._read[name] = content

    def ending(self, *ends: str) -> list[str]:
        return sorted(name for name in self.names if name.endswith(ends))


@dataclass
class _Update:
    """An app in the middle of an update."""

    now: _Files
    app: _Files
    taken: dict[str, bytes | None]
    # Files that the app has made its own, and fixes that were put back.
    left: set[str]
    # The folders of features that don't come: a new one, or one that the app has not.
    out: set[str] = field(default_factory=set)
    # Files of the starter that the app has deleted.
    thrown_away: set[str] = field(default_factory=set)

    def leave_out_what_the_app_threw_away(self) -> None:
        """A feature that the app hasn't any more gets no new parts."""
        here = {
            _package(n) for n in self.app.names if self.taken.get(n, b"") is not None
        }
        self.thrown_away = {name for name in self.left if not self.app.has(name)}
        self.out |= {_package(name) for name in self.thrown_away} - here

    def unfit(self) -> list[str]:
        """The taken fixes that can't stay as things are now."""
        names = [name for name in self.taken if self._cannot_stay(name)]
        # A new feature comes whole or not at all: half of one, such as a door without
        # its lock, is worse than none. A test may stay away alone.
        self.out |= {
            _package(name)
            for name in names
            if self.taken[name] is None and not code.is_test(name)
        }
        return names + [
            name
            for name, own in self.taken.items()
            if own is None and name not in names and _package(name) in self.out
        ]

    def put_back(self, name: str) -> None:
        """Give the app back what it had there."""
        self.app.put(name, self.taken.pop(name))
        self.left.add(name)

    def _is_todays(self, name: str) -> bool:
        """Whether the app has a file as the starter has it now. Those fit together."""
        return self.now.read(name) == self.app.read(name)

    def _own(self, name: str) -> str:
        """What the app had there before the update."""
        return _decoded(self.taken[name])

    def _cannot_stay(self, name: str) -> bool:
        if step := STEP.search(f"/{name}"):
            return self._step_clashes(name, step)
        if not self.app.has(name):
            return self._is_missed(name)
        if self._says_twice(name):
            return True
        kind = PurePosixPath(name).name
        if kind in LISTS:
            # The two describe one list. A tool refuses them when they differ.
            return name[: -len(kind)] + LISTS[kind] in self.left
        if name.endswith(".css"):
            return self._changes_look(name) or self._takes_away_styles(name)
        if name.endswith(".tf"):
            return self._misses_setting(name)
        if name.endswith(CODE):
            return any(
                rule(name)
                for rule in (
                    self._misses_file,
                    self._misses_library,
                    self._misses_look,
                    self._misses_page,
                    self._misses_words,
                    self._misses_key,
                    self._leans_on_what_is_not_there,
                    self._still_used,
                    self._clashes_with_a_class,
                    self._answers_twice,
                    self._asks_what_nobody_answers,
                    self._no_longer_answers,
                    self._opens_to_others,
                )
            )
        return name.endswith(NAMES_FILES) and self._names_a_missing_file(name)

    def _says_twice(self, name: str) -> bool:
        """Whether a file with changes of both now says the same thing twice.

        Each may have added it at another place. For git those are two additions.
        """
        text, own, now = self.app.text(name), self._own(name), self.now.text(name)
        if not own or text == now:
            return False
        again = code.twice(name, text)
        return bool(again - code.twice(name, own) - code.twice(name, now))

    def _is_missed(self, name: str) -> bool:
        """Whether the app still needs a file that the starter has taken away."""
        if not name.endswith(CODE):
            return False
        text = self._own(name)
        if code.is_test(name):
            # It goes with what it looks at. Where that stays, so does its test.
            looks_at = [
                o for o in self._others(self.app, name) if code.uses(name, text, o)
            ]
            return any(o in self.left for o in looks_at) and not self._lacks(name, text)
        return (
            self._no_longer_answers(name)
            or any(
                code.uses(other, self.app.text(other), name)
                for other in self._others(self.app, name)
            )
            or self._went_where_the_app_cannot_follow(text)
        )

    def _went_where_the_app_cannot_follow(self, text: str) -> bool:
        """Whether a class that nobody calls, such as a nightly job, would be missed.

        What it did may be in a new class now, and the app doesn't get that one. What
        answers addresses is judged by these.
        """
        new = {n for n in self.left - self.thrown_away if MAIN in n}
        return (
            MADE_BY_SPRING.search(text) is not None
            and not code.answers(text)
            and any(not self.app.has(name) for name in new)
        )

    # --- the database

    def _step_clashes(self, name: str, step: re.Match[str]) -> bool:
        """Whether a new step of the database comes before or beside the app's own."""
        folder, _, file = name.rpartition("/")
        if step[1] == "sample":
            # Made-up data for a step fits only that step.
            steps = f"{folder}/".replace("/test/", "/main/").replace(
                "sample", "migration"
            )
            same = [n for n in self.now.names if n.startswith(f"{steps}V{step[2]}__")]
            return not all(self.app.has(n) for n in same)
        if self.taken[name] is not None:
            # The app's databases have taken it, and it must stay as it was then.
            return True
        own = [
            (int(found[1]), other)
            for other in self.app.names
            if other.startswith(f"{folder}/")
            and other != name
            and self.taken.get(other, b"") is not None
            and (found := re.match(r"V(\d+)__", other.rpartition("/")[2]))
        ]
        made = code.new_tables(self.app.text(name))
        return int(step[2]) <= max((n for n, _ in own), default=0) or any(
            made & code.new_tables(self.app.text(other)) for _, other in own
        )

    # --- settings and lists

    def _misses_setting(self, name: str) -> bool:
        folder = name.rpartition("/")[0]
        given = "\n".join(
            self.app.text(n)
            for n in self.app.ending(".tf")
            if n.rpartition("/")[0] == folder
        )
        used = SETTING.findall(self.app.text(name))
        return any(not re.search(rf'variable\s+"{v}"', given) for v in used)

    def _misses_key(self, name: str) -> bool:
        """Whether a class reads a setting that the app's own file doesn't have."""
        text = self.app.text(name)
        if not name.endswith(".java") or not READS_SETTINGS.search(text):
            return False
        fresh = set(WORD.findall(text)) - set(WORD.findall(self._own(name)))
        for file in self.now.ending("main/resources/application.yml"):
            keys = set(KEY.findall(self.now.text(file)))
            missing = keys - set(KEY.findall(self.app.text(file)))
            if any(
                re.sub(r"-(\w)", lambda m: m[1].upper(), k) in fresh for k in missing
            ):
                return True
        return False

    def _names_a_missing_file(self, name: str) -> bool:
        """Whether it names a new file of the starter that the app doesn't get."""
        text, own = self.app.text(name), self._own(name)
        missing = {n.rpartition("/")[2] for n in self.now.names if not self.app.has(n)}
        return any(
            file in text and file not in own
            for file in missing - {n.rpartition("/")[2] for n in self.app.names}
        )

    def _misses_library(self, name: str) -> bool:
        """Whether a file needs a library that isn't in the app's own list."""
        text = self.app.text(name)
        if name.endswith(".java"):
            return self._misses_java_library(name, text)
        folder = name.partition("/")[0]
        lists = [f"{folder}/package.json", "package.json"]
        file = next((one for one in lists if self.now.has(one)), "")
        if not file or self._is_todays(file):
            return False
        return bool(
            code.libraries(text)
            & (_listed(self.now.text(file)) - _listed(self.app.text(file)))
        )

    def _misses_java_library(self, name: str, text: str) -> bool:
        file = f"{name.partition('src/')[0]}pom.xml"
        listed = set(ARTIFACT.findall(self.now.text(file)))
        if listed <= set(ARTIFACT.findall(self.app.text(file))):
            return False
        # The list doesn't say which packages a library has. So what counts is
        # whether the app used the package before.
        known = {
            imported.rpartition(".")[0]
            for other in self.app.ending(".java")
            for imported, _ in code.JAVA_IMPORT.findall(
                self._own(other) if other in self.taken else self.app.text(other)
            )
        }
        used = {i.rpartition(".")[0] for i, _ in code.JAVA_IMPORT.findall(text)}
        own = {
            n.partition(MAIN)[2].rpartition("/")[0].replace("/", ".")
            for n in self.now.names
            if MAIN in n
        }
        return any(
            not package.startswith(("java.", "javax."))
            and not any(package == p or package.startswith(f"{p}.") for p in own if p)
            for package in used - known
        )

    # --- the look and the words of the screens

    def _changes_look(self, name: str) -> bool:
        """Whether this is the new look of all screens, under pages with the old one."""
        if name != LOOK:
            return False
        is_new = PARTS_LOOK in self.app.text(name) and PARTS_LOOK not in self._own(name)
        return is_new and any(
            n.startswith(PAGES) and n.endswith(".tsx") for n in self.left
        )

    def _takes_away_styles(self, name: str) -> bool:
        gone = code.styles(self._own(name)) - code.styles(self.app.text(name))
        return any(
            gone & code.quoted_words(self.app.text(page))
            for page in self.app.ending(".tsx")
            if not self._is_todays(page)
        )

    def _misses_look(self, name: str) -> bool:
        """Whether a screen has styles by name that the app doesn't know."""
        if name.startswith(PARTS) or not name.endswith(".tsx"):
            return False
        text = self.app.text(name)
        if PARTS_LOOK not in self.app.text(LOOK) and any(
            path.startswith(PARTS) for _, path in code.imports(name, text)
        ):
            return True
        missing = _all_styles(self.now) - _all_styles(self.app)
        return bool(missing & code.quoted_words(text))

    def _misses_page(self, name: str) -> bool:
        """Whether a screen leads to a new page that the app doesn't show."""
        if not name.startswith(PAGES) or name == ROUTES or code.is_test(name):
            return False
        text, own = self.app.text(name), self._own(name)
        missing = code.pages(self.now.text(ROUTES)) - code.pages(self.app.text(ROUTES))
        return bool(missing & (code.links(text) - code.links(own)))

    def _misses_words(self, name: str) -> bool:
        """Whether a browser test looks for words that the app's screens don't have."""
        own = self._own(name) if name in LOOKS_FOR_WORDS else ""
        if not own:
            return False
        fresh = code.phrases(self.app.text(name)) - code.phrases(own)
        there, here = _screens(self.now), _screens(self.app)
        return any(one in there and one not in here for one in fresh)

    # --- code

    def _others(self, root: _Files, name: str) -> list[str]:
        """The other files that this one can lean on, or that can lean on it."""
        ends = (".java", ".sql") if name.endswith(".java") else SCREENS
        top = f"{name.split('/')[0]}/"
        return [n for n in root.ending(*ends) if n.startswith(top) and n != name]

    def _leans_on_what_is_not_there(self, name: str) -> bool:
        """Whether a fix uses something new that the app's copy of a file lacks."""
        text = self.app.text(name)
        if TESTS in f"/{name}" and any(
            _package(name) == _package(n) for n in self.left
        ):
            # It may look at the feature through its address, without naming its class.
            return True
        fresh = code.words(text) - code.words(self._own(name))
        # A class names its table in quotes.
        said = set(WORD.findall(text)) - set(WORD.findall(self._own(name)))
        for other in self._others(self.now, name):
            if self._is_todays(other):
                continue
            today, here = self.now.text(other), self.app.text(other)
            if other.endswith(".sql"):
                if said & (code.tables(today) - code.tables(here)):
                    return True
            elif not code.uses(name, text, other):
                continue
            elif code.is_test(name) and other in self.left:
                return True
            elif other.endswith(".java"):
                given = code.members(here)
                missing = code.lost(code.members(today), given)
                used = code.used_of(text, PurePosixPath(other).stem, missing)
                if any(n in fresh or n in given for n in used):
                    return True
            elif fresh & (code.fields(today) - code.fields(here)):
                return True
        return False

    def _still_used(self, name: str) -> bool:
        """Whether the app's own code uses something that the fix has taken away."""
        before, after = self._own(name), self.app.text(name)
        if not before:
            return False
        kind = PurePosixPath(name).stem
        gone = (
            code.lost(code.members(before), code.members(after))
            if name.endswith(".java")
            else (code.exports(before) | code.fields(before))
            - code.exports(after)
            - code.fields(after)
        )
        for other in self._others(self.app, name) if gone else ():
            text = self.app.text(other)
            if self._is_todays(other) or not code.uses(other, text, name):
                continue
            used = _used(other, text, kind, gone)
            if other in self.taken:
                # In a file with changes of both, the starter's own fit already.
                used -= _used(other, self.now.text(other), kind, gone)
            if used:
                return True
        return False

    def _clashes_with_a_class(self, name: str) -> bool:
        """Whether the app has a class of its own that Spring calls by the same name."""
        if MAIN not in name or self.taken[name] is not None:
            return False
        file = name.rpartition("/")[2]
        return MADE_BY_SPRING.search(self.app.text(name)) is not None and any(
            MAIN in other
            and other.endswith(f"/{file}")
            and other != name
            and MADE_BY_SPRING.search(self.app.text(other)) is not None
            for other in self.app.names
        )

    # --- between the screens and the server

    def _answered(self, root: _Files, besides: str = "") -> dict[str, list[str]]:
        """Each address that the server answers, and the classes that do."""
        found: dict[str, list[str]] = {}
        for name in root.ending(".java"):
            if MAIN in name and name != besides:
                for one in code.answers(root.text(name)):
                    found.setdefault(one, []).append(name)
        return found

    def _asks_what_nobody_answers(self, name: str) -> bool:
        """Whether a page or a test calls the server for what this app's hasn't."""
        if MAIN in name:
            return False
        text = self.app.text(name)
        asked = code.asks(text)
        fresh = asked - code.asks(self._own(name))
        today, here = self._answered(self.now), self._answered(self.app)
        words = code.words(text) - code.words(self._own(name))
        for one in asked:
            classes = {
                c for a, of in today.items() if code.is_answer(one, a) for c in of
            }
            if not classes:
                continue
            if one in fresh and not any(code.is_answer(one, a) for a in here):
                return True
            old = [c for c in classes if c in self.left]
            if old and code.is_test(name) and name.endswith(".java"):
                # It checks what the class of today does.
                return True
            if words & self._not_yet_given(one, old, here):
                return True
        return False

    def _not_yet_given(
        self, asked: str, classes: list[str], here: dict[str, list[str]]
    ) -> set[str]:
        """The names in today's answer that the one of the app's older class lacks."""
        given = {
            name
            for answered, of in here.items()
            if code.is_answer(asked, answered)
            for one in of
            for name in code.members(self.app.text(one))
        }
        return {n for c in classes for n in code.members(self.now.text(c))} - given

    def _no_longer_answers(self, name: str) -> bool:
        """Whether something still calls an address that went away with this fix."""
        if MAIN not in name:
            return False
        gone = code.answers(self._own(name)) - code.answers(self.app.text(name))
        gone -= set(self._answered(self.app, besides=name)) if gone else set()
        return bool(gone) and any(
            code.is_answer(asked, answered)
            for other in self.app.ending(*CODE)
            if MAIN not in other
            for asked in code.asks(self.app.text(other))
            for answered in gone
        )

    def _answers_twice(self, name: str) -> bool:
        """Whether another class has the same address. Then the server doesn't start."""
        mine = code.answers(self.app.text(name)) if MAIN in name else frozenset()
        return bool(mine) and bool(mine & set(self._answered(self.app, besides=name)))

    def _opens_to_others(self, name: str) -> bool:
        """Whether a new address would be open to more people than it should.

        Who may call an address stands in one file for all of them. An app that has made
        that file its own doesn't get the line that closes a new address.
        """
        if MAIN not in name:
            return False
        fresh = code.answers(self.app.text(name)) - code.answers(self._own(name))
        rules = [
            n for n in self.now.ending(".java") if code.ACCESS.search(self.now.text(n))
        ]
        return any(
            code.access(self.now.text(rule), one)
            != code.access(self.app.text(rule), one)
            for rule in rules
            for one in fresh
        )

    # --- files that must be there

    def _misses_file(self, name: str) -> bool:
        return self._lacks(name, self.app.text(name))

    def _lacks(self, name: str, text: str) -> bool:
        """Whether a file names a part of the product that isn't there."""
        if name.endswith(".java"):
            return self._lacks_class(name, text)
        return self._lacks_part(name, text)

    def _lacks_class(self, name: str, text: str) -> bool:
        module = name.partition("src/")[0]
        roots = [f"{module}src/{kind}/java/" for kind in ("main", "test")]
        folders = {n.rpartition("/")[0] for n in self.app.names}
        for imported, every in code.JAVA_IMPORT.findall(text):
            parts = imported.split(".")
            # Only the product's own classes: a library's are not files in the app.
            own = tuple(f"{root}{'/'.join(parts[:2])}/" for root in roots)
            if not any(f"{folder}/".startswith(own) for folder in folders):
                continue
            path = "/".join(parts)
            if every and any(f"{root}{path}" in folders for root in roots):
                continue
            if not any(
                self.app.has(f"{root}{'/'.join(parts[:end])}.java")
                for root in roots
                for end in range(len(parts), 1, -1)
            ):
                return True
        return False

    def _lacks_part(self, name: str, text: str) -> bool:
        for wanted, path in code.imports(name, text):
            if not path:
                continue
            places = (path, f"{path}.ts", f"{path}.tsx", f"{path}/index.ts")
            found = next((p for p in places if self.app.has(p)), None)
            if found is None:
                return True
            given = self.app.text(found)
            if not found.endswith(SCREENS) or "export * from" in given:
                continue
            if code.wanted_names(wanted) - code.exports(given):
                return True
        return False


def _used(name: str, text: str, kind: str, names: Collection[str]) -> set[str]:
    """Those of these names of the file `kind` that another one uses."""
    if name.endswith(".java"):
        return code.used_of(text, kind, names)
    return set(names) & code.words(text)


def _package(name: str) -> str:
    """The folder of a file. Java code and its tests share one package."""
    return name.rpartition("/")[0].replace("src/test/java/", "src/main/java/")


def _all_styles(root: _Files) -> frozenset[str]:
    look = root.text(LOOK)
    more = root.text(f"{PARTS}kit.css") if PARTS_LOOK in look else ""
    return code.styles(look) | code.styles(more)


def _screens(root: _Files) -> str:
    """Everything that stands on the screens, and the code around it."""
    names = [n for n in root.ending(".tsx", ".ts") if n.startswith(PAGES)]
    return "\n".join(root.text(n) for n in names if not code.is_test(n))


def _listed(package: str) -> set[str]:
    """The libraries in a list for the screens."""
    try:
        said = json.loads(package or "{}")
    except ValueError:
        return set()
    return {*said.get("dependencies", {}), *said.get("devDependencies", {})}


def _decoded(content: bytes | None) -> str:
    return (content or b"").decode("utf-8", errors="replace")
