# A new room can have a video screen, and rooms with one say so

## Why
Rooms had no way to record a video screen (REQ-1, REQ-3). This is task T-001.

## Plan
1. Add `V6`: `room.has_screen`, and widen the database's booking length rule to 3 hours.
2. Take and give `screen` in the room and day calls.
3. Add the tick box "Has a video screen" and the "Video screen" tag.
4. Test the new database rule, then run all tests.

## What changed
| File | Change |
| --- | --- |
| `V6__screens_and_longer_bookings.sql` (new) | Adds `has_screen`, "no" for existing rooms. Replaces `booking_check` (name confirmed in the test database) with `booking_length`, 3 hours |
| `RoomController`, `DayController` | `screen` in `GET`/`POST /api/rooms` and both day calls. Missing or null means no screen |
| `ManageRoomsPage`, `RoomCard`, `ScreenTag` (new), `types.ts` | Tick box when adding; "Video screen" on rooms that have one |
| `index.css` | Tick boxes keep a small size |
| `RoomTablesTest`, `ManageRoomsPage.test.tsx` | New rule tests; expected sent data gains `screen` |

## How it was tested
- All backend tests: 116 run, 0 failures. All screen tests: 30 of 30 passed. The type check is clean.
- Added to `RoomTablesTest`: `aBookingMayBeThreeHours`, `aBookingCannotBeLongerThanThreeHours`, `aBookingCannotEndBeforeItStarts`, `aCancelledBookingNeedsAReason`.
- Not checked: how the screens look in a real browser, including at 360 px.

## Risk
Low. The database now accepts 3 hours for anyone, but the app still refuses more than 2 hours for everyone until T-004.

## What I noticed
- `compose.yaml` and `.env.example` were already changed by a person; `LocalRunSettingsTest` passes.
- `README.md` is outside what I may edit. The task list keeps the check that it no longer names `APP_SECRET_KEY` for before the release, as well as removing that line from `ci.yml`.
- `RoomsPage.java` is listed for this task but needed no change.
