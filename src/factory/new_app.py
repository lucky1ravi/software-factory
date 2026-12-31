"""Starts a new product: a copy of the starter kit, and what the factory has to know.

The copy goes into a repository that a person made. The factory gets an entry in
apps.yaml, a map of the app and its look, so that requests about it can be built.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml

from factory.config import App, app_from, load_apps, load_factory
from factory.errors import ConfigError
from factory.look import PLAIN, Look, dress


@dataclass(frozen=True)
class Kit:
    """One of the starts that a new app can be made from."""

    folder: str
    # Duties that every app from this kit has from the first day.
    packs: tuple[str, ...]
    # What carries the product's name: how a file writes it, and the kit's own word.
    named: Mapping[str, tuple[str, str]]
    # The same, in small letters and cut short, as part of a resource's name.
    short_named: Mapping[str, str]
    # What describes the app to the factory: its folder there, and the kit's file.
    guides: tuple[tuple[str, str], ...]
    # The files with the starter's colours, and the one with the sign beside its name.
    painted: tuple[str, ...] = ()
    signed: str = ""


KITS = {
    "web": Kit(
        "starters/web",
        ("personal-data",),
        {
            "backend/src/main/resources/application.yml": (
                "    name: {}\n",
                "product",
            ),
            "frontend/index.html": ("<title>{}</title>", "Product"),
            "README.md": ("# {}\n", "Product"),
        },
        {
            "infra/variables.tf": 'default     = "{}"',
            "infra/example.tfvars": 'product           = "{}"',
        },
        (("maps", "MAP.md"), ("brands", "BRAND.md")),
        ("frontend/src/index.css", "frontend/public/favicon.svg"),
        "frontend/src/components/product.tsx",
    ),
    "page": Kit(
        "starters/page",
        ("personal-data",),
        {
            # The page takes its name from its title.
            "frontend/index.html": ("<title>{}</title>", "Product"),
            "README.md": ("# {}\n", "Product"),
        },
        {
            "infra/variables.tf": 'default     = "{}"',
            "infra/example.tfvars": 'product        = "{}"',
        },
        (("maps", "MAP.md"), ("brands", "BRAND.md")),
        ("frontend/src/index.css", "frontend/public/favicon.svg"),
        "frontend/src/product.tsx",
    ),
    "android": Kit(
        "starters/android",
        ("personal-data",),
        {
            "app/src/main/res/values/strings.xml": (
                '<string name="app_name">{}</string>',
                "Product",
            ),
            "README.md": ("# {}\n", "Product"),
        },
        {},
        (("maps", "MAP.md"), ("brands", "BRAND.md")),
        ("app/src/main/java/com/example/product/AppTheme.kt",),
    ),
    # Only the frame's place. An agent writes the project in the first run.
    "any": Kit(
        "starters/any",
        ("personal-data",),
        {"README.md": ("# {}\n", "Product")},
        {
            "infra/variables.tf": 'default     = "{}"',
            "infra/example.tfvars": 'product        = "{}"',
        },
        (("maps", "MAP.md"), ("brands", "BRAND.md")),
    ),
    "agent": Kit(
        "starters/agent",
        ("ai-agent", "personal-data"),
        {"README.md": ("# {}\n", "Product")},
        {},
        (("maps", "MAP.md"),),
    ),
}
NAME = re.compile(r"[A-Za-z][A-Za-z0-9 -]{1,38}[A-Za-z0-9]")
REPO = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+")
# What the factory keeps for itself, and what never belongs in a new copy.
NOT_COPIED = (
    "ABOUT.yaml",
    "MAP.md",
    "BRAND.md",
    "FACTORY.yaml",
    "node_modules",
    "target",
    "build",
    ".gradle",
    ".kotlin",
    "local.properties",
    "dist",
    "reports",
    "test-results",
    "playwright-report",
    ".venv",
    "__pycache__",
    ".*_cache",
    "record.jsonl",
    ".env",
    ".terraform",
    "*.tfstate*",
    "staging.tfvars",
    "production.tfvars",
)
# The app's note of the factory's commit that its starter files were last taken from.
# The second line says that no fix was left out until then.
TAKEN = ".starter"
COMPLETE = "complete"
# AWS allows 32 characters for a load balancer, and "-production" takes 11 of them.
MOST_SHORT = 21


def new_app(
    home: Path,
    name: str,
    repo: str,
    about: str,
    target: Path,
    packs: Sequence[str] = (),
    kind: str = "web",
    look: Look = PLAIN,
) -> None:
    """Copy a starter kit into `target`, and add the app to the factory's settings."""
    name, about = name.strip(), " ".join(about.split())
    if not NAME.fullmatch(name):
        raise ConfigError("A name has 3 to 40 letters, numbers, spaces or hyphens.")
    if not REPO.fullmatch(repo):
        raise ConfigError("Write the repository as owner/name.")
    if not about:
        raise ConfigError("Say in one line what the product is for.")
    if target.exists() and any(target.iterdir()):
        raise ConfigError(f"{target} isn't empty.")
    if kind not in KITS:
        raise ConfigError(f"There is no kit named {kind}. There are: {', '.join(KITS)}")
    kit = KITS[kind]
    settings = home / ".factory"
    packs = tuple(dict.fromkeys((*kit.packs, *packs)))
    known = sorted(path.stem for path in (settings / "packs").glob("*.md"))
    if unknown := [pack for pack in packs if pack not in known]:
        raise ConfigError(
            f"There is no pack named {unknown[0]}. There are: {', '.join(known)}"
        )
    apps = load_apps(load_factory(home), settings / "apps.yaml")
    slug = slug_of(name)
    taken = {app.name.lower().replace(" ", "-") for app in apps}
    if slug in taken or any(app.repo == repo for app in apps):
        raise ConfigError(
            f"There is an app with this name or repository already: {name}"
        )
    starter = home / kit.folder
    copy_kit(starter, kit, name, target)
    dress(target, look, kit.painted, kit.signed)
    # So a later update knows this look as the app's own, and leaves it alone.
    if commit := _last_commit(home, kit.folder):
        note = f"{commit}\n{COMPLETE}\n"
        (target / TAKEN).write_text(note, encoding="utf-8", newline="\n")
    for folder, source in kit.guides:
        text = (starter / source).read_text(encoding="utf-8").replace("Product", name)
        text = look.paint(text)
        (settings / folder).mkdir(exist_ok=True)
        (settings / folder / f"{slug}.md").write_text(text, encoding="utf-8")
    listed = settings / "apps.yaml"
    before = listed.read_text(encoding="utf-8")
    # A quoted line can hold any words without breaking the file.
    entry = _entry(starter, name, repo, about, packs)
    listed.write_text(f"{before.rstrip()}\n{entry}", encoding="utf-8")


def _last_commit(home: Path, folder: str) -> str:
    """The factory's commit that has this folder as it is. Empty without a history."""
    command = ["git", "-C", str(home), "log", "-1", "--format=%H", "--", folder]
    done = subprocess.run(command, capture_output=True)
    return "" if done.returncode else done.stdout.decode().strip()


def copy_kit(starter: Path, kit: Kit, name: str, target: Path) -> None:
    """The kit's files as an app of this name gets them."""
    shutil.copytree(
        starter,
        target,
        ignore=shutil.ignore_patterns(*NOT_COPIED),
        dirs_exist_ok=True,
    )
    for file, (written, old) in kit.named.items():
        _rename(target / file, written, old, name)
    short = slug_of(name)[:MOST_SHORT].rstrip("-")
    for file, written in kit.short_named.items():
        _rename(target / file, written, "product", short)


def trial_app(home: Path, kind: str = "any", name: str = "Trial project") -> App:
    """An app that is only a copy of a starter kit, for trying an agent on it."""
    kit = KITS[kind]
    text = _entry(home / kit.folder, name, "example/trial", "A trial", ())
    entry = yaml.safe_load(text)[0]
    # A trial has no map and no look of its own: nobody added it to the settings.
    del entry["map"], entry["brand"]
    return app_from(entry, home / ".factory")


def first_map(home: Path, kind: str, name: str) -> str:
    """What the map of a new app says, before anything of its own is built."""
    path = home / KITS[kind].folder / "MAP.md"
    return path.read_text(encoding="utf-8").replace("Product", name)


def _entry(
    starter: Path, name: str, repo: str, about: str, packs: Sequence[str]
) -> str:
    """The app's lines for apps.yaml, from the kit's form."""
    # A quoted line can hold any words without breaking the file.
    quoted = "'" + about.replace("'", "''") + "'"
    form = (starter / "FACTORY.yaml").read_text(encoding="utf-8")
    values = {"name": name, "repo": repo, "slug": slug_of(name), "about": quoted}
    values["packs"] = ", ".join(packs)
    return re.sub(r"\{(name|repo|slug|about|packs)\}", lambda m: values[m[1]], form)


def slug_of(name: str) -> str:
    """The short form of an app's name, as files and repositories use it."""
    return "-".join(name.strip().lower().split())


def _rename(path: Path, written: str, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if written.format(old) not in text:
        raise ConfigError(f"The starter kit's {path.name} has changed its form.")
    text = text.replace(written.format(old), written.format(new), 1)
    path.write_text(text, encoding="utf-8", newline="\n")
