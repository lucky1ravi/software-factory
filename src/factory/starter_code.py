"""What a file of code gives to others and uses of them, read without a compiler.

It's good enough to see that two files don't fit together any more. Where it can't be
certain, it rather says "used" than "not used".
"""

from __future__ import annotations

import posixpath
import re
from collections import Counter
from collections.abc import Collection, Iterator
from functools import cache
from pathlib import PurePosixPath

import yaml

SCREENS = (".ts", ".tsx", ".mjs")
CODE = (".java", *SCREENS)
WORD = re.compile(r"\w+")
# Quoted text and remarks in one go, because each can look like the other inside.
ASIDE = re.compile(
    r'"""[\s\S]*?"""|"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\]|\\.)*`'
    r"|//[^\n]*|/\*[\s\S]*?\*/"
)
QUOTES = "\"'`"

JAVA_IMPORT = re.compile(r"^import\s+(?:static\s+)?([\w.]+?)(\.\*)?;", re.MULTILINE)
NOT_BODY = re.compile(r"^(?:import|package)\b[^;]*;", re.MULTILINE)
ANNOTATION = re.compile(
    r"@(?!interface\b)[\w.]+(?:\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?"
)
GENERIC = re.compile(r"<[^<>()]*>")
TYPE = re.compile(r"\b(class|interface|enum|record)\s+(\w+)")
CALL = re.compile(r"(\w+|[)\]>])\s*(?:\.|::)\s*(?=(\w+))")

SCREEN_IMPORT = re.compile(
    r"""^import\s+(?:type\s+)?([^;'"]*?)\s*from\s+["']([^"']+)["']""", re.MULTILINE
)
EXPORTED = re.compile(
    r"\bexport\s+(?:default\s+)?(?:async\s+)?(?:abstract\s+)?"
    r"(?:function|const|let|class|interface|type|enum)\s+(\w+)"
)
EXPORTED_LIST = re.compile(r"\bexport\s+(?:type\s+)?\{([^}]*)\}")
FIELD = re.compile(r"(\w+)\??\s*[:(]")
TYPES = re.compile(r"\binterface\s+\w+[^{]*(?=\{)|\btype\s+\w+[^=;{]*=")
TAKES = re.compile(r"\bfunction\s+\w+\s*(?:<[^()]*?>)?(?=\()")
STYLE = re.compile(r"\.([a-z][\w-]*)")

MAPPED = re.compile(r"@(Get|Post|Put|Delete|Patch|Request)Mapping(?:\s*\(([^)]*)\))?")
ASKED = re.compile(r"""["'`](/api/[^"'`\s]*)""")
ACCESS = re.compile(r"\.requestMatchers\(([^)]*)\)\s*\.(\w+\([^)]*\))")
QUOTED = re.compile(r"""["'`]([^"'`\n]*)["'`]""")
ROUTE = re.compile(r"""\bpath=["']([^"'*:]+)["']""")
LINK = re.compile(r"""["'`]#?(/[a-z][\w-]*)["'`/?]""")
PATTERN = re.compile(r"(?<=[\s(,:])/((?:[^/\\\n]|\\.)+)/[a-z]*(?=[\s),;}.])")

# A name that a screen's file gives, or a bracket. `[a, setA] = …` gives two names.
NAMED = re.compile(
    r"([{}])|(?<!as )(?<!\()\b(const|let|function|class|enum|type|interface)\s+(\w+)"
    r"|\b(?:const|let)\s*[\[{]([^=;]*)[\]}]\s*(?::[^=;]*)?="
)
BLOCK = re.compile(r'^(\w+(?: +"[^"]+")+) *\{', re.MULTILINE)

TABLE = re.compile(
    r"\bcreate\s+table\s+(?:if\s+not\s+exists\s+)?(?:\w+\.)?(\w+)", re.IGNORECASE
)
COLUMN = re.compile(
    r"\badd\s+(?:column\s+)?(?:if\s+not\s+exists\s+)?(?!constraint\b|primary\b)(\w+)",
    re.IGNORECASE,
)


@cache
def plain(text: str) -> str:
    """The code alone: every quoted text is empty, and the remarks are gone."""
    return ASIDE.sub(lambda m: '""' if m[0][0] in QUOTES else " ", text)


@cache
def words(text: str) -> frozenset[str]:
    """The words of the code, without those in quotes and remarks."""
    return frozenset(WORD.findall(plain(text)))


@cache
def quoted_words(text: str) -> frozenset[str]:
    """The words in quotes, such as the names of styles."""
    return frozenset(word for one in QUOTED.findall(text) for word in one.split())


# --- Java


@cache
def members(text: str) -> dict[str, frozenset[int]]:
    """What a class gives to others, by name, and how many things each one takes.

    With it come its inner classes and theirs. What is private is left out.
    """
    found: dict[str, set[int]] = {}
    getters = re.search(r"@(?:Getter|Data)\b", text) is not None
    code = NOT_BODY.sub("", ANNOTATION.sub(" ", plain(text)))
    depth, constants = 0, False
    for head, sign in re.findall(r"([^{};]*)([{};])", code):
        if depth:
            depth += {"{": 1, "}": -1}.get(sign, 0)
            continue
        while GENERIC.search(head):
            head = GENERIC.sub(" ", head)
        kind = TYPE.search(head)
        for name, takes in _given(head, kind, constants, getters):
            found.setdefault(name, set()).add(takes)
        depth = int(sign == "{" and not kind)
        constants = kind is not None and kind[1] == "enum"
    return {name: frozenset(takes) for name, takes in found.items()}


def _given(
    head: str, kind: re.Match[str] | None, constants: bool, getters: bool
) -> Iterator[tuple[str, int]]:
    """The names that one declaration gives, and how many things each takes."""
    before, is_set, _ = head.partition("=")
    if constants:
        yield from ((name, 0) for name in re.findall(r"\b[A-Z][A-Z0-9_]*\b", head))
    elif re.search(r"\bprivate\b", before):
        field = re.search(r"(\w+)\s*$", before)
        if getters and field and "(" not in before:
            name = field[1][0].upper() + field[1][1:]
            yield from ((f"get{name}", 0), (f"is{name}", 0))
    elif kind:
        parts = _parts(before) if kind[1] == "record" else []
        yield kind[2], len(parts)
        yield from ((part.split()[-1], 0) for part in parts if part.split())
    elif "(" in before and (method := re.search(r"(\w+)\s*\(", before)):
        yield method[1], len(_parts(before))
    elif field := re.search(r"(\w+)\s*$", before if is_set else head):
        yield field[1], 0


def _parts(head: str) -> list[str]:
    """What stands between the brackets of a declaration, one by one."""
    inside = head.partition("(")[2].rpartition(")")[0]
    return inside.split(",") if inside.strip() else []


def lost(
    before: dict[str, frozenset[int]], after: dict[str, frozenset[int]]
) -> set[str]:
    """The names that no longer do, at least not with as many things as before."""
    return {n for n, takes in before.items() if not takes <= after.get(n, frozenset())}


def used_of(text: str, kind: str, names: Collection[str]) -> set[str]:
    """Those of these names of the class `kind` that the code uses, or may use."""
    code = plain(text)
    # An inner class, such as `Line` of `Accounts`, may be imported by its own name.
    brought = {n for n in names if re.search(rf"\b{kind}\.{n}\s*;", code)}
    code = NOT_BODY.sub("", code)
    kinds = {kind, *(n for n in names if n[0].isupper())}
    found = brought | {n for n in names if re.search(rf"\bnew\s+{n}\b", code)}
    if re.search(rf"\b(?:extends|implements)\b[^{{;]*\b{kind}\b", code):
        found |= {n for n in names if re.search(rf"(?<![.\w]){n}\s*\(", code)}
    return found | {
        word
        for holder, word in CALL.findall(code)
        if word in names and word not in found and _may_hold(code, holder, kinds)
    }


def _may_hold(code: str, holder: str, kinds: set[str]) -> bool:
    """Whether `holder` in `holder.name()` can be one of these classes."""
    if holder == "this":
        return False
    if not WORD.fullmatch(holder):
        # What another call gave back.
        return True
    if holder[0].isupper():
        return holder in kinds
    said = re.findall(
        rf"\b([A-Z]\w*)((?:\s*<[^;={{}}()]*>)?)(?:\s*\.\.\.|\s*\[\s*\])*\s+{holder}\b",
        code,
    )
    return not said or any(
        kind in kinds or kinds & set(WORD.findall(inner)) for kind, inner in said
    )


# --- screens


def imports(name: str, text: str) -> list[tuple[str, str]]:
    """What a screen's file brings in, and from which file, as the app's path of it.

    A library's name has no path, so it stays as it is written.
    """
    folder = posixpath.dirname(name)
    return [
        (
            wanted,
            posixpath.normpath(posixpath.join(folder, path)) if path[0] == "." else "",
        )
        for wanted, path in SCREEN_IMPORT.findall(text)
    ]


def libraries(text: str) -> set[str]:
    """The packages of others that a screen's file needs, such as "react-dom"."""
    found = {path for _, path in SCREEN_IMPORT.findall(text) if path[0] not in "./"}
    return {"/".join(path.split("/")[: 2 if path[0] == "@" else 1]) for path in found}


def wanted_names(wanted: str) -> set[str]:
    """The names in `{ one, type Two as Three }`."""
    braces = re.search(r"\{([^}]*)\}", wanted)
    parts = (part.strip() for part in (braces[1] if braces else "").split(","))
    return {part.removeprefix("type ").split(" as ")[0].strip() for part in parts} - {
        ""
    }


@cache
def exports(text: str) -> frozenset[str]:
    """The names that others can import from a screen's file."""
    named = {
        part.split(" as ")[-1].strip().removeprefix("type ")
        for one in EXPORTED_LIST.findall(text)
        for part in one.split(",")
    }
    return frozenset({*EXPORTED.findall(text), *named} - {""})


@cache
def fields(text: str) -> frozenset[str]:
    """What the parts in a screen's file take, what their data has, what hooks give."""
    code = plain(text)
    found: set[str] = set()
    for one in TYPES.finditer(code):
        found.update(FIELD.findall(_statement(code, one.end())))
    for one in TAKES.finditer(code):
        given = _inside(code, one.end())
        for type_ in re.finditer(r":\s*(?=\{)", given):
            found.update(FIELD.findall(_inside(given, type_.end())))
    if re.search(r"\bexport\s+function\s+use[A-Z]", code):
        for one in re.finditer(r"\breturn\s*(?=\{)", code):
            found.update(WORD.findall(_inside(code, one.end())))
    return frozenset(found)


def _inside(code: str, at: int) -> str:
    """What stands in the brackets that open here."""
    depth = 0
    for end in range(at, len(code)):
        depth += (code[end] in "{([") - (code[end] in "})]")
        if not depth:
            return code[at + 1 : end]
    return code[at + 1 :]


def _statement(code: str, at: int) -> str:
    """What follows, up to the end of the statement or of its brackets."""
    depth = 0
    for end in range(at, len(code)):
        depth += (code[end] in "{([") - (code[end] in "})]")
        if depth < 0 or (not depth and code[end] in ";}"):
            return code[at:end]
    return code[at:]


def uses(name: str, text: str, other: str) -> bool:
    """Whether a file names another one: a class, or a file that it imports."""
    if name.endswith(".java"):
        return other.endswith(".java") and PurePosixPath(other).stem in words(text)
    bare = re.sub(r"(/index)?\.\w+$", "", other)
    return any(path in (other, bare) for _, path in imports(name, text) if path)


def is_test(name: str) -> bool:
    """Whether the file only tests others."""
    return ".test." in name or "/src/test/" in name


# --- the addresses of the server


@cache
def answers(text: str) -> frozenset[str]:
    """What a class of the server answers, such as "GET /api/team/{}"."""
    code = re.sub(r"/\*[\s\S]*?\*/", " ", text)
    mapped = list(MAPPED.finditer(code))
    start = re.search(r"\bclass\s+\w+", code)
    at = start.start() if start else 0
    top = next((_paths(m[2])[0] for m in mapped if m.start() < at), "")
    return frozenset(
        f"{m[1].upper()} {address(top + path)}"
        for m in mapped
        if m.start() >= at
        for path in _paths(m[2])
    )


def _paths(said: str | None) -> list[str]:
    found = [path for path in QUOTED.findall(said or "") if path.startswith("/")]
    return found or [""]


@cache
def asks(text: str) -> frozenset[str]:
    """The addresses of the server that this code calls, such as "/api/team/{}"."""
    joined = re.sub(r'"\s*\+\s*[^"+;,]+?\s*\+\s*"', "{}", text)
    joined = re.sub(r'(/)"\s*\+\s*[\w.()]+', r'\1{}"', joined)
    return frozenset(address(one) for one in ASKED.findall(joined))


def address(path: str) -> str:
    """An address without what differs from call to call."""
    bare = re.sub(r"\$?\{[^{}]*\}", "{}", path)
    return re.split(r"[?#]", bare)[0].rstrip("/")


def is_answer(asked: str, answered: str) -> bool:
    """Whether a class that answers "GET /api/team/{}" is meant by "/api/team/7"."""
    one, other = asked.split("/"), answered.rpartition(" ")[2].split("/")
    return len(one) == len(other) and all(
        a == b or "{}" in (a, b) for a, b in zip(one, other, strict=True)
    )


def access(text: str, answered: str) -> str:
    """What a security setting wants from whoever calls this address."""
    path = answered.rpartition(" ")[2]
    for patterns, wants in ACCESS.findall(text):
        for pattern in QUOTED.findall(patterns):
            like = re.escape(pattern).replace(r"/\*\*", "(?:/.*)?")
            if re.fullmatch(like.replace(r"\*", "[^/]*"), path):
                return " ".join(wants.split())
    return ""


# --- the same thing twice


@cache
def twice(name: str, text: str) -> frozenset[str]:
    """What a file says a second time at the same place, which no tool takes."""
    if name.endswith(".java"):
        said = _declared(text)
    elif name.endswith(SCREENS):
        said = _named(text)
    elif name.endswith((".yml", ".yaml")):
        said = _keys(text)
    else:
        blocks = BLOCK.findall(text) if name.endswith(".tf") else []
        said = ((0, block) for block in blocks)
    return frozenset(one for (_, one), times in Counter(said).items() if times > 1)


def _declared(text: str) -> Iterator[tuple[object, str]]:
    """Each class, field and method of a class, by what it takes."""
    code = NOT_BODY.sub("", ANNOTATION.sub(" ", plain(text)))
    around: list[str] = []
    for head, sign in re.findall(r"([^{};]*)([{};])", code):
        kind = None
        # Inside a method, the same name can stand in two places.
        if "" not in around:
            while GENERIC.search(head):
                head = GENERIC.sub(" ", head)
            kind, before = TYPE.search(head), head.partition("=")[0]
            if kind:
                yield tuple(around), kind[2]
            elif method := re.search(r"(\w+)\s*\(", before):
                takes = [part.split()[:-1] for part in _parts(before)]
                types = (" ".join(t for t in one if t != "final") for one in takes)
                yield tuple(around), f"{method[1]}({', '.join(types)})"
            elif field := re.search(r"\b(?!static\b)(\w+)\s*$", before):
                yield tuple(around), field[1]
        if sign == "{":
            around.append(kind[2] if kind else "")
        elif sign == "}" and around:
            around.pop()


def _named(text: str) -> Iterator[tuple[object, str]]:
    """Each name that a screen's file brings in or gives, by its block."""
    for wanted, _ in SCREEN_IMPORT.findall(text):
        parts = (one.split() for one in re.sub(r"[{}]", " ", wanted).split(","))
        yield from ((0, part[-1]) for part in parts if part)
    blocks, opened = [0], 0
    for one in NAMED.finditer(plain(SCREEN_IMPORT.sub("", text))):
        sign, how, name, several = one.groups()
        if sign == "{":
            opened += 1
            blocks.append(opened)
        elif sign and len(blocks) > 1:
            blocks.pop()
        elif name:
            # A type and a value can share a name.
            is_type = how in ("type", "interface")
            yield blocks[-1], f"type {name}" if is_type else name
        elif several:
            names = re.findall(r"(\w+)\s*(?:,|$)", several)
            yield from ((blocks[-1], each) for each in names)


def _keys(text: str) -> Iterator[tuple[object, str]]:
    """Each key of a list of settings, by what it stands under."""
    try:
        nodes = list(yaml.compose_all(text, yaml.SafeLoader))
    except yaml.YAMLError:
        yield from [(0, "not readable")] * 2
        return
    for at, node in enumerate(nodes):
        if isinstance(node, yaml.SequenceNode):
            nodes += node.value
        elif isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                yield at, str(key.value)
                nodes.append(value)


# --- pages, styles, words on the screens and tables


@cache
def pages(text: str) -> frozenset[str]:
    """The pages that an app shows, such as "/profile"."""
    return frozenset(f"/{path.strip('/')}" for path in ROUTE.findall(text))


@cache
def links(text: str) -> frozenset[str]:
    """The pages that a screen leads to."""
    return frozenset(LINK.findall(text))


@cache
def styles(css: str) -> frozenset[str]:
    """The names of the styles in a style sheet."""
    return frozenset(STYLE.findall(re.sub(r"/\*[\s\S]*?\*/", " ", css)))


@cache
def phrases(text: str) -> frozenset[str]:
    """What a browser test looks for on the screens, such as "Add a person"."""
    code = re.sub(r"/\*[\s\S]*?\*/|(?<!:)//[^\n]*", " ", text)
    patterns = (re.sub(r"[\^$]|\\b|/i$", "", one) for one in PATTERN.findall(code))
    found = (one.strip() for one in (*QUOTED.findall(code), *patterns))
    return frozenset(one for one in found if re.fullmatch(r"[A-Z][\w' ]{3,}", one))


@cache
def tables(sql: str) -> frozenset[str]:
    """The tables and columns that a step of the database adds."""
    return frozenset((*TABLE.findall(sql), *COLUMN.findall(sql)))


@cache
def new_tables(sql: str) -> frozenset[str]:
    """The tables that a step of the database makes."""
    return frozenset(name.lower() for name in TABLE.findall(sql))
