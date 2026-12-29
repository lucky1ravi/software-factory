# "Today's rooms" says when the bookings can't be loaded, and the app starts without the key

## Why
T-001 already showed the message for most failures. Still missing: a partner key such as "not-set" stopped the app at start; an answer breaking the agreed lengths or time form was shown; the page had no 7 second limit, and offline it could stay on "Loading…".

## Plan
1. `AppLinks`: leave out a partner without a usable key instead of stopping the start.
2. Server: treat an answer that breaks `05-contract.md` as unreadable.
3. Page: give up after 7 s, and show the message without a connection too.

## What changed
| File | Change |
| --- | --- |
| `apps/AppLinks.java` | A partner with a missing or unusable key (under 32 visible ASCII characters, or with spaces) is left out with a warning naming only the partner. A usable key without an address, and a short caller key, still stop the start. |
| `apps/PartnerGet.java` | Its key pattern is shared with `AppLinks`. |
| `rooms/RoomBookingsController.java` | Room 1–50 characters, title and name 1–100, times `HH:mm`; otherwise 502 and no list. |
| `TodaysRoomsPage.tsx`, `api/client.ts` | 7 second limit; asks even when the browser says it is offline. |

## How it was tested
- All back-end tests pass. All 150 screen tests pass, and the front-end build succeeds.
- In this work folder `npm test` exits 1 although every test passes: Vitest reads an empty `package.json` above `app/`, which is not part of the app. From a copy of the front end without it, it exits 0.
- New unit tests: `AppLinksTest`, `RoomBookingsControllerTest`, `TodaysRoomsPage.test.tsx`.
- The browser walk "Look at today's rooms" was already there; I did not run it. No check against a real Room Booking or at 360 px.

## Risk
Low. A mistyped key no longer stops the start: the page shows the message, and the start log has "isn't called: it has no usable key". If Room Booking ever sends a value outside the agreement, the whole list is refused and the log says "unreadable".

Before release: the steps under `before_release` in `08-tasks.yaml` are for a person.

## What I noticed
- `PartnerApps.client()`, which the rooms page doesn't use, sends a key to any address, also unencrypted.
