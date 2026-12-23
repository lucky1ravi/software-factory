"""Starts a new product: a copy of the starter kit, and what the factory has to know.

The copy goes into a repository that a person made. The factory gets an entry in
apps.yaml, a map of the app and its look, so that requests about it can be built.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from factory.config import load_apps, load_factory
from factory.errors import ConfigError

STARTER = "starter"
NAME = re.compile(r"[A-Za-z][A-Za-z0-9 -]{1,38}[A-Za-z0-9]")
REPO = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+")
# What the factory keeps for itself, and what never belongs in a new copy.
NOT_COPIED = (
    "MAP.md",
    "BRAND.md",
    "FACTORY.yaml",
    "node_modules",
    "target",
    "dist",
    "reports",
    ".env",
)
# The files of the kit that carry the product's name, and how they write it.
NAMED = {
    "backend/src/main/resources/application.yml": "    name: product\n",
    "frontend/index.html": "<title>Product</title>",
    "README.md": "# Product\n",
}


def new_app(home: Path, name: str, repo: str, about: str, target: Path) -> None:
    """Copy the starter kit into `target`, and add the app to the factory's settings."""
    name, about = name.strip(), " ".join(about.split())
    if not NAME.fullmatch(name):
        raise ConfigError("A name has 3 to 40 letters, numbers, spaces or hyphens.")
    if not REPO.fullmatch(repo):
        raise ConfigError("Write the repository as owner/name.")
    if not about:
        raise ConfigError("Say in one line what the product is for.")
    if target.exists() and any(target.iterdir()):
        raise ConfigError(f"{target} isn't empty.")
    settings = home / ".factory"
    apps = load_apps(load_factory(home), settings / "apps.yaml")
    slug = name.lower().replace(" ", "-")
    taken = {app.name.lower().replace(" ", "-") for app in apps}
    if slug in taken or any(app.repo == repo for app in apps):
        raise ConfigError(
            f"There is an app with this name or repository already: {name}"
        )
    starter = home / STARTER
    shutil.copytree(
        starter,
        target,
        ignore=shutil.ignore_patterns(*NOT_COPIED),
        dirs_exist_ok=True,
    )
    for file, written in NAMED.items():
        _rename(target / file, written, name)
    for folder, source in (("maps", "MAP.md"), ("brands", "BRAND.md")):
        text = (starter / source).read_text(encoding="utf-8").replace("Product", name)
        (settings / folder).mkdir(exist_ok=True)
        (settings / folder / f"{slug}.md").write_text(text, encoding="utf-8")
    listed = settings / "apps.yaml"
    before = listed.read_text(encoding="utf-8")
    # A quoted line can hold any words without breaking the file.
    quoted = "'" + about.replace("'", "''") + "'"
    form = (starter / "FACTORY.yaml").read_text(encoding="utf-8")
    values = {"name": name, "repo": repo, "slug": slug, "about": quoted}
    entry = re.sub(r"\{(name|repo|slug|about)\}", lambda m: values[m[1]], form)
    listed.write_text(f"{before.rstrip()}\n{entry}", encoding="utf-8")


def _rename(path: Path, written: str, name: str) -> None:
    text = path.read_text(encoding="utf-8")
    if written not in text:
        raise ConfigError(f"The starter kit's {path.name} has changed its form.")
    new = written.replace("product" if "name:" in written else "Product", name)
    path.write_text(text.replace(written, new, 1), encoding="utf-8")
