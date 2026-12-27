# The Rooms screen can show only rooms with a screen

## Why
T-003 (REQ-5, REQ-6): rooms already said "Video screen", but there was no way to hide the others.

## Plan
1. Keep the tick as state of the Rooms screen, off at the start.
2. Put it beside Day, also while loading and after a failed load.
3. Filter only the room list, and add "No rooms with a screen". The booking box keeps all rooms.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/features/rooms/RoomsPage.tsx` | "Only rooms with a screen" tick, the filtered list and the empty message. The tick is not in the address or browser storage, and ticking calls no server. |

`index.css` needed no change: its tick box rule from T-001 already keeps the box small.

## How it was tested
- Before the change, all 8 tests in `req5-only-with-screen` and `req6-how-long` failed, as there was no tick box.
- Screen tests after the change: 46 of 46 pass, in 12 files.
- Backend tests (`mvn test`): exit 0.
- Type check (`tsc --noEmit`): passes.
- The all-tests command ends with exit 1 here, although every test passes. An empty `package.json` in the work folder, one level above `app/` and not part of this change, makes Vitest print "Invalid package config".
- Not run: the production build (`npm run build`), which this session refused with the output folder I gave it.
- Not checked: the look at 360 px in a real browser (REQ-5.f), which the task list keeps for a person. No unit tests added; the acceptance tests cover the new logic.

## The hidden test for REQ-9.b
It came back as failing; I can't see it, and I changed no code for it. `compose.yaml` and `.env.example` name neither setting. A search of `app/` finds the names in these other places:

- `README.md`, step 1: names `APP_SECRET_KEY`. This is most likely what the test waits for. I may not edit this file; the task list leaves it to the document update at the end, with a check before release.
- `.github/workflows/ci.yml`, line 35: writes `APP_SECRET_KEY` into the pipeline's `.env`. A person removes it before release (task list).
- `infra/`: the AWS setup, not a local-run file.

**Before release:** in `README.md`, delete the sentence "`compose.yaml` still asks for `APP_SECRET_KEY`, although the app no longer uses it.", and do the `ci.yml` step. Until the README is changed, REQ-9.b is not fully met.

Run again this time: backend tests exit 0; screen tests 46 of 46 pass (exit 1 for the reason above).

## Risk
Low. One thing to know: with the tick on, the room picker in the booking box still lists all rooms, as the task asks. Someone who picks a room without a screen there sees "Booked …", but that room's card stays hidden until they untick.

## What I noticed
Nothing.
