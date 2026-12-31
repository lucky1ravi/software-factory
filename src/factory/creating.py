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
from factory.look import look_in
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
# GitHub runs a public repository's checks free, so they never stop over billing.
ALWAYS_PUBLIC = (
    "Every new app is public: anyone can read its code. Leave out `private`, and "
    "keep anything confidential out of it."
)
RULE = "A name has 3 to 40 letters, numbers, spaces or hyphens."


@dataclass(frozen=True)
class Wanted:
    """The app that a person asks for."""

    name: str
    kind: str


def wanted(kind: str, name: str) -> Wanted:
    """Check what a person wrote."""
    name = " ".join(name.split())
    if kind not in KINDS:
        raise NotAllowedError(f"Which kind of app? Write {', '.join(KINDS)}.")
    if not NAME.fullmatch(name):
        raise NotAllowedError(RULE)
    return Wanted(name, kind)


def typed(words: str) -> Wanted:
    """What follows `/new-app`, such as `page Loan Calculator`.

    `public` may come first. `private` is refused rather than ignored, so that
    nobody's work is shown to everyone against what they wrote.
    """
    first, _, rest = words.strip().partition(" ")
    if first.lower() == PRIVATE:
        raise NotAllowedError(ALWAYS_PUBLIC)
    if first.lower() == PUBLIC:
        first, _, rest = rest.strip().partition(" ")
    return wanted(first, rest)


def in_request(request: str) -> Wanted | None:
    """The app that the request form asked for, if it did."""
    name, kind = _answer(request, NAME_QUESTION), _answer(request, KIND_QUESTION)
    if not name or not kind:
        return None
    label = {words: key for key, words in KINDS.items()}
    # An older request that asked for a private app is left for a person to decide.
    if _answer(request, VISIBILITY_QUESTION).lower() == PRIVATE:
        return None
    try:
        return wanted(label.get(kind, kind), name)
    except NotAllowedError:
        return None


def prepare(home: Path, app: Wanted, owner: str, run_folder: Path, target: Path) -> str:
    """Make the app's first files in `target`, and add it to the settings.

    It gets the look of the prototype that a person has approved in this run. Returns
    the repository that the workflow has to make.
    """
    repo = f"{owner}/{slug_of(app.name)}"
    request = (run_folder / "00-request.md").read_text(encoding="utf-8")
    about = _about(request, app.name)
    look = look_in(run_folder)
    new_app(home, app.name, repo, about, target, kind=app.kind, look=look)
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
