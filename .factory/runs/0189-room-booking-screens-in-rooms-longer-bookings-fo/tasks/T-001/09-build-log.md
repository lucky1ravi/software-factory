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
- After the hidden REQ-9.b test failed, I ran all tests again. Backend: passed. Screen tests: 30 of 30 passed.
- Here the screen test command still ends with an error code: the closed box puts an empty `package.json` in the start folder, which the test tool can't read. It is not part of the app.
- Added to `RoomTablesTest`: `aBookingMayBeThreeHours`, `aBookingCannotBeLongerThanThreeHours`, `aBookingCannotEndBeforeItStarts`, `aCancelledBookingNeedsAReason`.
- Not checked: how the screens look in a real browser, including at 360 px.

## The hidden REQ-9.b test
I found no fault that I can correct. `compose.yaml` and `.env.example` name neither setting. I think the test also searches `README.md`, which the design counts as a local-run file: its step 1 still says that `compose.yaml` asks for `APP_SECRET_KEY`, which is no longer true. I can't see the hidden test, so this is not confirmed.

It waits for that last sentence of step 1 to be removed: "`compose.yaml` still asks for `APP_SECRET_KEY`, although the app no longer uses it." I may not edit `README.md`. The task list keeps this check for a person before the release, in case the document update at the end has not removed it.

## Risk
Low. The database now accepts 3 hours for anyone, but the app still refuses more than 2 hours for everyone until T-004.

## What I noticed
- `compose.yaml` and `.env.example` were already changed by a person; `LocalRunSettingsTest` passes.
- Before the release, the line that makes `APP_SECRET_KEY` in `ci.yml` is also to be removed by a person.
- `RoomsPage.java` is listed for this task but needed no change.
