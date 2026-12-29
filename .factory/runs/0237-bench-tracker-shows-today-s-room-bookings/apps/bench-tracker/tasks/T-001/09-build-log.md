# Bench Tracker has the page "Today's rooms" (T-001)

## Why
Admins, recruiters and delivery managers couldn't see today's room bookings in Bench Tracker.

## Plan
1. One safe GET to a partner app, and `GET /api/room-bookings/today`.
2. Name the call in `SecurityConfig` for the three roles.
3. Page `#/todays-rooms`, with links in the top bar and on Home.
4. Unit test for the address and key rule; a walk for the page.

## What changed
| File | Change |
| --- | --- |
| `apps/PartnerGet.java` (new) | The call, as agreed: 5 s for the whole answer, no redirect or retry, key only to `https://` or this computer and only if usable |
| `rooms/RoomBookingsController.java` (new) | Passes on the five fields in Room Booking's order. Any failure is 502 `ROOM_BOOKINGS_UNAVAILABLE`; the log gets a fixed reason only |
| `config/SecurityConfig.java` | The call is for admin, recruiter and delivery manager; the rest of `/api/room-bookings/` is refused |
| `features/rooms/TodaysRoomsPage.tsx` (new), `App.tsx`, `Layout.tsx`, `HomePage.tsx`, `types.ts` | The page (table, cards on a phone) and its links. A Member is told the page can't be opened |
| `apps/PartnerGetTest.java` (new) | Unit test: where a key may go and which key is used |
| `e2e/walks.mjs` | New walk for the page. Also corrected the old "Add a person" walk, whose link, field and button names no longer matched the screens |

The person's current state is checked by the existing `ActiveAccountFilter`; no second check was added.

## How it was tested
- Before the change, the Rooms tests failed because the call and page didn't exist.
- All tests: 265 backend (with `PartnerGetTest`) and 142 screen tests pass. The type check and build pass.
- After review: the page now switches to cards at the prototype's 700 px (it was 768 px). The built CSS says `width<=700px`. All 265 backend and 142 screen tests and the build pass. In this box the screen tests ran from a copy, because an empty `package.json` above `app/` makes the run in place exit with an error.
- Not checked: the walks (they run after hand-over), the look in a real browser and at 360 px, and a call to the real Room Booking.

## Risk
- **Don't release before T-002.** Until then Bench Tracker still doesn't start if a Room Booking key is set but shorter than 32 characters, such as `not-set`. The browser's 7-second limit is also T-002's.
- The steps under `before_release` in `08-tasks.yaml` (Terraform, settings, keys) are for a person.
- The walk for the page accepts the list, "No bookings today" or the failure message, so it doesn't show that the link to Room Booking works.

## What I noticed
Nothing else.
