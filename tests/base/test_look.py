"""A new app starts with the look of the prototype that a person has approved."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest
from conftest import REPO

from factory.config import load_apps, load_factory
from factory.errors import ConfigError
from factory.look import STARTERS, Look, darker, dress, look_in, look_of
from factory.new_app import KITS, TAKEN, new_app
from factory.starter_update import FIRST, Update, update_app

START = """
const TAGS = [{ title: "Urgent", colour: "#ff0000" }];
kit.app({
  name: "Stockroom", mark: kit.icon("layers", 19), language: "en-GB", colour: "#0F766E",
  who: { admin: { dark: true } },
});
"""
CSS = """
/* Only what this product needs. */
:root { --page: #f3f6f7; --r: 6px; --night: #0c2630; --gold: #f0c65b;
  --font: "Public Sans", system-ui,
    sans-serif; }
.hero { --r: 99px; }
"""
LEFT_OUT = ("node_modules", "target", "dist", "reports", "build", ".gradle")


@pytest.fixture
def home(tmp_path: Path) -> Path:
    home = tmp_path / "factory"
    for name in (".factory", "schemas", "starters"):
        ignored = shutil.ignore_patterns(*LEFT_OUT)
        shutil.copytree(REPO / name, home / name, ignore=ignored)
    shutil.copy(REPO / "roster.yaml", home / "roster.yaml")
    return home


def test_the_look_is_read_from_the_prototype() -> None:
    look = look_of({"3-start.js": START, "look.css": CSS})
    assert (look.colour, look.sign) == ("#0f766e", "layers")
    # "--gold" is the prototype's own, and no part of the kit knows it.
    assert look.own == {
        "--page": "#f3f6f7",
        "--r": "6px",
        "--night": "#0c2630",
        "--font": '"Public Sans", system-ui, sans-serif',
    }


@pytest.mark.parametrize(
    "parts",
    [
        {},
        {"1-data.js": 'const TAGS = [{ colour: "#ff0000" }];'},
        {"3-start.js": 'kit.app({ colour: "red; } body { display: none" })'},
    ],
)
def test_without_a_look_the_app_keeps_its_starters(parts: dict[str, str]) -> None:
    assert not look_of(parts)
    assert look_of(parts).paint("#1d4f91") == "#1d4f91"


@pytest.mark.parametrize(
    "value",
    [
        "url(//example.com/a.png)",
        "a\n url(//example.com)",
        "URL (//example.com/a.png)",
        'image-set("../../../secret.txt" 1x)',
        'src("a.png")',
        "red <script>",
        "rgb(1 2 3",
        "1px) (2px",
        '"red',
        "var(--gold)",
    ],
)
def test_a_value_that_could_do_more_than_a_look_is_left_out(value: str) -> None:
    css = f":root {{ --page: {value}; --r: 4px; }}"
    own = look_of({"3-start.js": START, "look.css": css}).own
    assert own == {"--r": "4px"}


def test_what_a_look_can_be() -> None:
    values = {
        "--main-soft": "color-mix(in oklab, var(--main) 12%, #fff)",
        "--up-1": "0 1px 2px rgb(16 24 40 / .05)",
        "--r": "calc(4px + 2px)",
        "--font": "'Public Sans', \"Segoe UI\", system-ui",
    }
    css = ":root {" + "".join(f"{name}: {v};" for name, v in values.items()) + "}"
    assert look_of({"3-start.js": START, "look.css": css}).own == values


def test_only_what_holds_for_everybody_is_the_look() -> None:
    css = """
    @import "other.css";
    :root { --page: #ffffff; /* --r: 9px; */ --r: 4px }
    /* :root { --page: #ff0000; } */
    @media (prefers-color-scheme: dark) { :root { --page: #0b0f14; } .a { top: 0 } }
    @supports (a: b) { @media print { :root { --r: 0px; } } }
    @layer base { :root { --ink: #111111; } }
    /* A remark that never ends :root { --r: 1px; }
    """
    own = look_of({"3-start.js": START, "look.css": css}).own
    assert own == {"--page": "#ffffff", "--r": "4px", "--ink": "#111111"}


def test_a_colour_deeper_inside_is_not_the_products() -> None:
    chart = """kit.app({ name: "x", tags: [{ colour: "#ff0000" }] });
    draw({ colour: "#00ff00" });"""
    assert not look_of({"3-start.js": chart})
    named = chart.replace(
        'name: "x"', 'who: { a: { colour: "#00f" } }, colour: "#0F766E"'
    )
    assert look_of({"3-start.js": named}).colour == "#0f766e"


@pytest.mark.parametrize("kind", ["web", "page"])
def test_a_new_app_wears_it(home: Path, tmp_path: Path, kind: str) -> None:
    run, new = tmp_path / "run", tmp_path / "new"
    parts = run / "prototype/parts"
    parts.mkdir(parents=True)
    (parts / "3-start.js").write_text(START, encoding="utf-8")
    (parts / "look.css").write_text(CSS, encoding="utf-8")
    new_app(home, "Stock Room", "a/b", "Items", new, kind=kind, look=look_in(run))
    css = (new / "frontend/src/index.css").read_text(encoding="utf-8")
    assert "--color-brand: #0f766e;" in css and "--color-page: #f3f6f7;" in css
    assert "--main: var(--color-brand);" in css
    own = css.partition("--page: var(--color-page);\n")[2].partition("}")[0]
    assert "--r: 6px;" in own and "--page" not in own
    source = new / "frontend/src"
    [signed] = [path for path in source.rglob("product.tsx")]
    text = signed.read_text(encoding="utf-8")
    assert 'export const SIGN: ReactNode = <Icon name="layers" />;' in text
    found = re.search(r'import \{ Icon \} from "(.+)";', text)
    assert found and (signed.parent / f"{found[1]}.tsx").resolve().is_file()
    tab = (new / "frontend/public/favicon.svg").read_text(encoding="utf-8")
    assert '#0f766e"' in tab and tab.count("<path ") == 1
    # The next prototype of this app has to look like it, so its description says so.
    apps = load_apps(load_factory(home), home / ".factory/apps.yaml")
    brand = next(app for app in apps if app.name == "Stock Room").guides["brand.md"]
    assert "`#0F766E`" in brand and "blue" not in brand
    assert "`#F3F6F7`" in brand and "red `#A32020`" in brand


def test_a_later_update_leaves_the_look_alone(home: Path, tmp_path: Path) -> None:
    new, css = tmp_path / "new", "frontend/src/index.css"
    save(home, "The factory")
    look = look_of({"3-start.js": START, "look.css": CSS})
    new_app(home, "Stock Room", "a/b", "Items", new, kind="page", look=look)
    commit = git(home, "rev-parse", "HEAD")
    assert (new / TAKEN).read_text("utf-8") == f"{commit}complete\n"
    save(new, FIRST)
    worn = (new / css).read_bytes()
    with (home / "starters/page" / css).open("ab") as file:
        file.write(b".later { color: red; }\n")
    save(home, "A fix in the file with the colours")
    apps = load_apps(load_factory(home), home / ".factory/apps.yaml")
    app = next(app for app in apps if app.name == "Stock Room")
    assert update_app(home, app, new) == Update(changed=(css,))
    assert (new / css).read_bytes() == worn + b".later { color: red; }\n"


def git(folder: Path, *words: str) -> str:
    settings = ("user.name=t", "user.email=t@t", "core.autocrlf=false")
    command = ["git", "-C", str(folder), *(w for s in settings for w in ("-c", s))]
    done = subprocess.run([*command, *words], check=True, capture_output=True)
    return done.stdout.decode()


def save(folder: Path, message: str) -> None:
    """Commit everything, in a new repository if there is none."""
    git(folder, "init", "-q")
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", message)


def test_an_android_app_gets_the_colours(home: Path, tmp_path: Path) -> None:
    look = look_of({"3-start.js": START, "look.css": CSS})
    new = tmp_path / "new"
    new_app(home, "Stock Room", "a/b", "Items", new, kind="android", look=look)
    [theme] = new.rglob("AppTheme.kt")
    text = theme.read_text(encoding="utf-8")
    assert "primary = Color(0xFF0F766E)" in text
    assert "background = Color(0xFFF3F6F7)" in text


def test_every_starter_still_has_the_colours_that_are_replaced() -> None:
    for kit in KITS.values():
        for name in kit.painted:
            text = (REPO / kit.folder / name).read_text(encoding="utf-8").lower()
            assert STARTERS["--main"][1:] in text, name
    for kind in ("web", "page"):
        css = (REPO / KITS[kind].folder / "frontend/src/index.css").read_text("utf-8")
        assert all(colour in css for colour in STARTERS.values())


def test_a_starter_in_another_form_is_said(home: Path) -> None:
    css = home / "starters/page/frontend/src/index.css"
    css.write_text("@theme {}", encoding="utf-8")
    kit = KITS["page"]
    look = Look("#0f766e")
    with pytest.raises(ConfigError, match=r"index\.css has changed its form"):
        dress(home / kit.folder, look, kit.painted, kit.signed)


def test_white_words_stay_readable_on_the_colour() -> None:
    assert Look("#0f766e").colours()["--main"] == "#0f766e"
    yellow = Look("#fb0").colours()["--main"]
    red, green, blue = (int(yellow[n : n + 2], 16) for n in (1, 3, 5))
    # Still the same yellow, only darker.
    assert red > green > blue and red < 0xBB


def test_the_darker_colour_is_the_one_that_a_browser_mixes() -> None:
    # What Chromium shows for color-mix(in oklab, #3358e0 82%, #000).
    assert darker("#3358e0", 0.82) == "#2542ac"
