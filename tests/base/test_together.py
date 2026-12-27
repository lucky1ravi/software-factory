"""The apps of one request, run together: the set-up, the contract and the judging."""

import json
from collections.abc import Mapping

import pytest

from factory import together
from factory.errors import ConfigError

CONTRACT = """# Contract

## Calls

### GET /api/apps/bookings/{id}

Offered by: Room Booking
Used by: Front Desk

```json
{"request": {"id": 7},
 "answer": {"id": 7, "room": {"name": "Blue"}, "people": [{"name": "A"}]}}
```

### POST /api/apps/visitors

- **Offered by:** Front Desk
- **Used by:** Room Booking

```json
{"request": {"name": "Asha"}, "answer": {"visitor": 1}}
```

### A shared table of rooms

Offered by: Room Booking

## Old callers keep working

Nothing changes for them.
"""
APPS = {"Room Booking": together.address(0), "Front Desk": together.address(1)}
KEYS = together.keys_for(["roombooking", "frontdesk"])


Answers = Mapping[str, tuple[int, object]]


def stand_in(answers: Answers, seen: list[tuple[str, str]]) -> together.Send:
    def send(
        method: str, url: str, headers: Mapping[str, str], _: bytes | None
    ) -> tuple[int, bytes]:
        seen.append((f"{method} {url}", headers["Authorization"]))
        for start, (status, said) in answers.items():
            if url.endswith(start):
                return status, json.dumps(said).encode()
        return 404, b""

    return send


def outcomes(
    answers: Answers,
) -> tuple[dict[str, together.Result], list[tuple[str, str]]]:
    seen: list[tuple[str, str]] = []
    found = together.check(APPS, KEYS, CONTRACT, stand_in(answers, seen))
    return {result.what: result for result in found}, seen


def test_each_call_goes_to_the_app_that_offers_it_with_the_users_key() -> None:
    found, seen = outcomes(
        {
            "18080/api/apps/ping": (200, {"app": "frontdesk"}),
            "18081/api/apps/ping": (200, {"app": "roombooking"}),
            "/api/apps/bookings/7": (
                200,
                {"id": 7, "room": {"name": "Red", "floor": 1}, "people": []},
            ),
            "/api/apps/visitors": (201, {"visitor": 3}),
        }
    )
    assert [r.outcome for r in found.values()].count("passed") == 4
    assert found["A shared table of rooms"].outcome == "not tried"
    keys = dict(seen)
    assert keys[f"GET {together.address(0)}/api/apps/bookings/7"] == (
        f"Bearer {KEYS[('frontdesk', 'roombooking')]}"
    )


def test_a_field_spelled_differently_fails_the_call() -> None:
    found, _ = outcomes(
        {
            "/api/apps/bookings/7": (
                200,
                {"id": 7, "room": {"title": "Blue"}, "people": [{}]},
            )
        }
    )
    result = found["GET /api/apps/bookings/{id}"]
    assert result.outcome == "failed"
    assert result.why == "The answer lacks: people.name, room.name."


@pytest.mark.parametrize(
    ("status", "call", "outcome"),
    [
        (404, "GET /api/apps/bookings/{id}", "not tried"),
        (404, "POST /api/apps/visitors", "failed"),
        (409, "POST /api/apps/visitors", "not tried"),
        (400, "POST /api/apps/visitors", "failed"),
        (401, "POST /api/apps/visitors", "failed"),
        (500, "GET /api/apps/bookings/{id}", "failed"),
    ],
)
def test_a_refusal_is_judged_by_what_it_says(
    status: int, call: str, outcome: str
) -> None:
    answers: Answers = {
        "/api/apps/bookings/7": (status, {}),
        "/api/apps/visitors": (status, {}),
    }
    assert outcomes(answers)[0][call].outcome == outcome


def test_an_app_without_the_addresses_is_told_what_to_do() -> None:
    found, _ = outcomes({})
    assert "Get starter fixes" in found["Front Desk signs in to Room Booking"].why


def test_each_app_is_given_the_keys_of_the_others_and_only_local_ports() -> None:
    setup = together.compose(["roombooking", "frontdesk"], KEYS)["services"]
    rooms = setup["app-roombooking"]["environment"]
    desk = setup["app-frontdesk"]["environment"]
    assert (
        rooms["PRODUCT_APPS_CALLERS_FRONTDESK_KEY"]
        == desk["PRODUCT_APPS_PARTNERS_ROOMBOOKING_KEY"]
    )
    assert (
        desk["PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL"] == "http://app-roombooking:8080"
    )
    assert setup["app-frontdesk"]["ports"] == ["127.0.0.1:18081:8080"]
    assert len(set(KEYS.values())) == 2


def test_only_apps_on_this_computer_are_called() -> None:
    with pytest.raises(ConfigError):
        together.send("GET", "http://example.com/api/apps/ping", {}, None)


def test_the_report_counts_what_happened() -> None:
    text = together.report([together.Result("a | b", "failed", "why")])
    assert "0 passed, 1 failed, 0 not tried." in text
    assert "| a / b | failed | why |" in text
