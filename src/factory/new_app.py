"""Starts a new product: a copy of the starter kit, and what the factory has to know.

The copy goes into a repository that a person made. The factory gets an entry in
apps.yaml, a map of the app and its look, so that requests about it can be built.
"""

from __future__ import annotations

import re
import shutil
from collections.abc import Sequence
from pathlib import Path

from factory.config import load_apps, load_factory
from factory.errors import ConfigError

STARTER = "starter"
# A product from the starter kit has users, so their data has duties from the first day.
ALWAYS_PACKS = ("personal-data",)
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
    ".terraform",
    "*.tfstate*",
    "staging.tfvars",
    "production.tfvars",
)
# The files of the kit that carry the product's name: how they write it, with {} for it.
NAMED = {
    "backend/src/main/resources/application.yml": "    name: {}\n",
    "frontend/index.html": "<title>{}</title>",
    "README.md": "# {}\n",
}
KIT_NAME = {
    "backend/src/main/resources/application.yml": "product",
    "frontend/index.html": "Product",
    "README.md": "Product",
}
# The files of the AWS setup write it in small letters, as part of resource names.
SHORT_NAMED = {
    "infra/variables.tf": 'default     = "{}"',
    "infra/example.tfvars": 'product           = "{}"',
}
# AWS allows 32 characters for a load balancer, and "-production" takes 11 of them.
MOST_SHORT = 21


def new_app(
    home: Path,
    name: str,
    repo: str,
    about: str,
    target: Path,
    packs: Sequence[str] = (),
) -> None:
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
    packs = tuple(dict.fromkeys((*ALWAYS_PACKS, *packs)))
    known = sorted(path.stem for path in (settings / "packs").glob("*.md"))
    if unknown := [pack for pack in packs if pack not in known]:
        raise ConfigError(
            f"There is no pack named {unknown[0]}. There are: {', '.join(known)}"
        )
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
        _rename(target / file, written, KIT_NAME[file], name)
    short = slug[:MOST_SHORT].rstrip("-")
    for file, written in SHORT_NAMED.items():
        _rename(target / file, written, "product", short)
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
    values["packs"] = ", ".join(packs)
    entry = re.sub(r"\{(name|repo|slug|about|packs)\}", lambda m: values[m[1]], form)
    listed.write_text(f"{before.rstrip()}\n{entry}", encoding="utf-8")


def _rename(path: Path, written: str, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if written.format(old) not in text:
        raise ConfigError(f"The starter kit's {path.name} has changed its form.")
    text = text.replace(written.format(old), written.format(new), 1)
    path.write_text(text, encoding="utf-8")
