"""Who looks after each product, and which team they are in.

Kept in one small file on a branch of its own, so that saving it never gets in the way
of the factory saving its records.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field

OWNERS_BRANCH = "factory-owners"
OWNERS_FILE = "owners.json"
# A GitHub login.
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")
TEAM = re.compile(r"[^\W_](?:[\w &.-]{0,39})")
MOST_MEMBERS = 100


class OwnersError(ValueError):
    """What was given, or what is saved, can't be used."""


@dataclass
class Owners:
    teams: dict[str, list[str]] = field(default_factory=dict)
    # For each product: {"owner": login or "", "team": name or ""}.
    products: dict[str, dict[str, str]] = field(default_factory=dict)

    def of(self, login: str) -> list[str]:
        """The products that are this person's: their own, and their teams'."""
        me = login.casefold()
        teams = {
            name
            for name, members in self.teams.items()
            if me in {m.casefold() for m in members}
        }
        return sorted(
            name
            for name, one in self.products.items()
            if one["owner"].casefold() == me or one["team"] in teams
        )

    def set_team(self, name: str, members: Iterable[str]) -> None:
        name = name.strip()
        if not TEAM.fullmatch(name):
            raise OwnersError("A team's name is 1 to 40 letters, numbers and spaces.")
        found: dict[str, str] = {}
        for member in members:
            login = _login(member)
            if login:
                found.setdefault(login.casefold(), login)
        if len(found) > MOST_MEMBERS:
            raise OwnersError(f"A team has at most {MOST_MEMBERS} members.")
        self.teams[name] = sorted(found.values(), key=str.casefold)

    def remove_team(self, name: str) -> None:
        self.teams.pop(name, None)
        for product, one in list(self.products.items()):
            if one["team"] == name:
                self.set_product(product, one["owner"], "")

    def set_product(self, product: str, owner: str, team: str) -> None:
        if team and team not in self.teams:
            raise OwnersError("There is no such team.")
        owner = _login(owner)
        if owner or team:
            self.products[product] = {"owner": owner, "team": team}
        else:
            self.products.pop(product, None)

    def to_json(self) -> bytes:
        data = {"teams": self.teams, "products": self.products}
        return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()


def _login(text: str) -> str:
    login = text.strip().removeprefix("@")
    if login and not LOGIN.fullmatch(login):
        raise OwnersError(f"{login[:40]!r} is not a GitHub user name.")
    return login


def read_owners(data: bytes) -> Owners:
    try:
        found = json.loads(data)
        return Owners(
            {
                str(n): [str(m) for m in members]
                for n, members in found["teams"].items()
            },
            {
                str(n): {"owner": str(one["owner"]), "team": str(one["team"])}
                for n, one in found["products"].items()
            },
        )
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise OwnersError("The saved owners and teams can't be read.") from error
