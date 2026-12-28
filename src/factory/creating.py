"""A new product's own app, made when a person asks for it.

The request form can name the app at the start, or a person presses "Create the app"
when the run first needs code. The files and the settings are made here. The
workflow makes the repository, and only then does the run learn about the app.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from factory.errors import NotAllowedError
from factory.new_app import NAME, new_app, slug_of

# The kinds a person can ask for on a run, and how the form says each.
KINDS = {
    "page": "One web page, no server",
    "web": "Web app with sign-in and a database",
    "android": "Android app for phones",
    "any": "Something else: the factory writes the first project",
}
NAME_QUESTION = "New app name"
KIND_QUESTION = "New app kind"
VISIBILITY_QUESTION = "New app visibility"
PRIVATE, PUBLIC = "private", "public"
LONGEST_ABOUT = 150
RULE = "A name has 3 to 40 letters, numbers, spaces or hyphens."


@dataclass(frozen=True)
class Wanted:
    """The app that a person asks for."""

    name: str
    kind: str
    # Public unless a person says otherwise: GitHub then runs its checks free.
    private: bool = False

    @property
    def visibility(self) -> str:
        return PRIVATE if self.private else PUBLIC


def wanted(kind: str, name: str, private: bool = False) -> Wanted:
    """Check what a person wrote."""
    name = " ".join(name.split())
    if kind not in KINDS:
        raise NotAllowedError(f"Which kind of app? Write {', '.join(KINDS)}.")
    if not NAME.fullmatch(name):
        raise NotAllowedError(RULE)
    return Wanted(name, kind, private)


def typed(words: str) -> Wanted:
    """What follows `/new-app`, such as `page Loan Calculator`.

    `private` or `public` may come first.
    """
    first, _, rest = words.strip().partition(" ")
    private = first.lower() == PRIVATE
    if private or first.lower() == PUBLIC:
        first, _, rest = rest.strip().partition(" ")
    return wanted(first, rest, private)


def in_request(request: str) -> Wanted | None:
    """The app that the request form asked for, if it did."""
    name, kind = _answer(request, NAME_QUESTION), _answer(request, KIND_QUESTION)
    if not name or not kind:
        return None
    label = {words: key for key, words in KINDS.items()}
    private = _answer(request, VISIBILITY_QUESTION).lower() == PRIVATE
    try:
        return wanted(label.get(kind, kind), name, private)
    except NotAllowedError:
        return None


def prepare(home: Path, app: Wanted, owner: str, request: str, target: Path) -> str:
    """Make the app's first files in `target`, and add it to the settings.

    Returns the repository that the workflow has to make.
    """
    repo = f"{owner}/{slug_of(app.name)}"
    new_app(home, app.name, repo, _about(request, app.name), target, kind=app.kind)
    return repo


def not_made(repo: str, visibility: str = PRIVATE) -> str:
    """What to do when GitHub wouldn't let the factory make or fill the repository."""
    owner, _, short = repo.partition("/")
    link = f"https://github.com/new?name={short}&owner={owner}&visibility={visibility}"
    return (
        f"**I couldn't set up the repository `{repo}`.** The factory's key for apps, "
        "`APPS_TOKEN`, isn't allowed to yet. Pick one way, then press **Create the "
        "app** again.\n\n"
        f"- **Once for each app:** make an empty {visibility} repository at "
        f"<{link}>, and add it to the repositories of `APPS_TOKEN`. The key needs "
        "Contents, Pull "
        "requests and Workflows set to Read and write.\n"
        "- **Once for all apps:** let `APPS_TOKEN` cover all your repositories, with "
        "Administration, Contents, Pull requests and Workflows set to Read and write. "
        "The factory then makes each repository by itself. Such a key can also delete "
        "repositories, so it belongs only in GitHub's secrets.\n\n"
        "A repository that has other files already is left alone: choose another name. "
        "So is a public one, when the app was asked to be private."
    )


def _about(request: str, name: str) -> str:
    """One line saying what the product is for: the request's title."""
    title = re.match(r"# (.+)", request.strip())
    words = " ".join(title[1].split()) if title else name
    return words[:LONGEST_ABOUT]


def _answer(request: str, question: str) -> str:
    text = request.replace("\r\n", "\n")
    # The form's own sections come after what the person wrote, so the last one counts.
    found = re.findall(rf"^### {question}\n\n(.+)$", text, re.MULTILINE)
    return found[-1].strip() if found else ""
