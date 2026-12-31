"""The look of the approved prototype, for the app that is made after it.

A new product is a copy of a starter, and all starters look alike. What a person
said yes to has colours and a sign of its own, so the copy gets them at once.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from factory.errors import ConfigError

PARTS = "prototype/parts"
KIT = Path(__file__).parent / "kit/kit.css"
HEX = r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})"
# What the prototype says about itself, right at the start of kit.app({ … }).
APP = "kit.app("
COLOUR = re.compile(rf"\bcolour:\s*[\"']({HEX})[\"']")
SIGN = re.compile(r"\bmark:\s*(?:kit\.)?icon\(\s*[\"']([A-Za-z]+)[\"']")
ROOT = re.compile(r":root\s*\{([^{}]*)\}")
VALUE = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+)")
# Nothing that loads a file or ends the rule.
SAFE = re.compile(r"(?!.*\burl\()[\w\s#%.,()'\"/+-]{1,300}")
# The colours that every starter has, by the name of the kit's value they stand for.
STARTERS = {
    "--main": "#1d4f91",
    "--main-2": "#163c6e",
    "--ink": "#17202e",
    "--ink-2": "#586174",
    "--line-2": "#d5d9e2",
    "--page": "#f6f7f9",
    "--bad": "#a32020",
}
# How much of the main colour is in its darker form. kit.css mixes the rest with black.
DARKER = 0.82
# White words on the main colour, such as on a button, need this contrast (WCAG 2.2 AA).
READABLE = 4.5
WORDS = {"blue `#1D4F91`": "`#1D4F91`", "red `#A32020`": "`#A32020`"}


@dataclass(frozen=True)
class Look:
    """What makes one product look different from another."""

    colour: str = ""
    # The name of the picture beside the product's name, such as "layers".
    sign: str = ""
    # The kit's values that this product sets differently, such as "--r".
    own: Mapping[str, str] = field(default_factory=dict)

    def __bool__(self) -> bool:
        return bool(self.colour)

    def colours(self) -> dict[str, str]:
        """The new colour for each one of the starters."""
        main = _readable(_long(self.colour))
        new = {"--main": main}
        for name in STARTERS:
            value = self.own.get(name, "")
            if name != "--main" and re.fullmatch(HEX, value):
                new[name] = _long(value)
        if "--main-2" not in self.own:
            new["--main-2"] = darker(main, DARKER)
        return new

    def paint(self, text: str) -> str:
        """The same text with this product's colours instead of the starter's."""
        if not self:
            return text
        new = {
            STARTERS[name][1:]: colour[1:] for name, colour in self.colours().items()
        }
        for words, plain in WORDS.items():
            if words.partition("#")[2].strip("`").lower() in new:
                text = text.replace(words, plain)
        # All at once, so that no new colour is taken for an old one.
        return re.sub(
            "|".join(new),
            lambda m: (
                new[m[0].lower()].upper() if m[0].isupper() else new[m[0].lower()]
            ),
            text,
            flags=re.IGNORECASE,
        )


# The starter's own look.
PLAIN = Look()


def look_in(folder: Path) -> Look:
    """The look of the prototype in a run's folder. Without one, it is empty."""
    files = sorted((folder / PARTS).glob("*"))
    return look_of(
        {
            path.name: path.read_text(encoding="utf-8", errors="replace")
            for path in files
            if path.suffix in (".js", ".css") and path.is_file()
        }
    )


def look_of(parts: Mapping[str, str]) -> Look:
    """The look that these files of a prototype describe."""
    about = "".join(
        text.partition(APP)[2] for name, text in parts.items() if name.endswith(".js")
    )
    colour, sign = COLOUR.search(about), SIGN.search(about)
    if not colour:
        return PLAIN
    known = {name for name, _ in _values(KIT.read_text(encoding="utf-8"))}
    own = {
        name: value
        for file, text in parts.items()
        if file.endswith(".css")
        for name, value in _values(text)
        if name in known and SAFE.fullmatch(value)
    }
    return Look(colour[1].lower(), sign[1] if sign else "", own)


def dress(app: Path, look: Look, painted: tuple[str, ...], signed: str) -> None:
    """Give a fresh copy of a starter this look."""
    if not look:
        return
    for name in painted:
        path = app / name
        text = path.read_text(encoding="utf-8")
        new = look.paint(text)
        if STARTERS["--main"][1:] not in text.lower():
            raise ConfigError(f"The starter kit's {path.name} has changed its form.")
        if name.endswith(".css"):
            new = _with_own(new, look)
        _write(path, new)
    if signed and look.sign:
        _sign(app, app / signed, look.sign)


def _with_own(css: str, look: Look) -> str:
    """The product's own values, after those that the starter sets."""
    # These are among the colours at the top of the file already.
    done = [n for n in ("--main-2", "--ink", "--page") if n in look.colours()]
    lines = [
        f"    {name}: {value};\n"
        for name, value in look.own.items()
        if name not in ("--main", *done)
    ]
    after = "    --page: var(--color-page);\n"
    if after not in css:
        raise ConfigError("The starter kit's index.css has changed its form.")
    return css.replace(after, after + "".join(lines), 1)


def _sign(app: Path, path: Path, sign: str) -> None:
    """Put the picture beside the name, and into the browser's tab."""
    source = app / "frontend/src"
    drawn = (source / "kit/icons.ts").read_text(encoding="utf-8")
    line = re.search(rf'^  {sign}: "([^"]+)"', drawn, re.MULTILINE)
    if not line:
        return
    text = path.read_text(encoding="utf-8")
    first = 'import type { ReactNode } from "react";\n'
    none = "export const SIGN: ReactNode = undefined;"
    if first not in text or none not in text:
        raise ConfigError(f"The starter kit's {path.name} has changed its form.")
    up = "../" * len(path.parent.relative_to(source).parts) or "./"
    text = text.replace(first, f'{first}import {{ Icon }} from "{up}kit/parts";\n')
    text = text.replace(none, f'export const SIGN: ReactNode = <Icon name="{sign}" />;')
    _write(path, text)
    tab = app / "frontend/public/favicon.svg"
    picture = (
        '<path transform="translate(5.2 5.2) scale(.9)" fill="none" stroke="#fff" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        f'd="{line[1]}"/></svg>'
    )
    _write(tab, tab.read_text(encoding="utf-8").replace("</svg>", picture))


def darker(colour: str, share: float) -> str:
    """The colour mixed with black, as `color-mix(in oklab, …)` does it.

    In that space black takes the same share from everything, and what is there the
    cube root of the light: so each part of the light is multiplied by the share cubed.
    """
    parts = [_light(colour, n) * share**3 for n in range(3)]
    shown = [
        12.92 * p if p <= 0.0031308 else 1.055 * p ** (1 / 2.4) - 0.055 for p in parts
    ]
    return "#" + "".join(f"{round(255 * part):02x}" for part in shown)


def _readable(colour: str) -> str:
    """The colour, or as much darker as white words on it need."""
    share = 1.0
    shown = colour
    while _contrast_with_white(shown) < READABLE:
        share -= 0.02
        shown = darker(colour, share)
    return shown


def _contrast_with_white(colour: str) -> float:
    red, green, blue = (_light(colour, n) for n in range(3))
    return 1.05 / (0.2126 * red + 0.7152 * green + 0.0722 * blue + 0.05)


def _light(colour: str, part: int) -> float:
    """How much light the red, green or blue part of a colour gives, from 0 to 1."""
    value = int(colour[1 + 2 * part : 3 + 2 * part], 16) / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def _long(colour: str) -> str:
    """#abc as #aabbcc."""
    digits = colour[1:].lower()
    return "#" + (digits if len(digits) == 6 else "".join(2 * d for d in digits))


def _values(css: str) -> list[tuple[str, str]]:
    return [
        (name, " ".join(value.split()))
        for block in ROOT.findall(css)
        for name, value in VALUE.findall(block)
    ]


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
