# The office manager can give a room a screen or take it off

## Why
Task T-002. A screen could only be set when a room was added (T-001), so rooms that existed before could never get one.

## Plan
1. Add `POST /api/rooms/{id}/screen`: set the value sent, only on a room in use.
2. Add "Add screen" / "Take screen off" to each room on Manage rooms.
3. Handle refusals and unclear failures as the design says.
4. Give one tour room a screen.

## What changed
| File | Change |
| --- | --- |
| `RoomController.java` | New call: 200 with a message, 400 without a value, 404, or 409 "<name> has been removed." The answer record `Removed` is now `Done`, as both calls use it. |
| `ManageRoomsPage.tsx` | The new button. A new action clears the last finished message. The add-room call moved up into the page for that. |
| `changeScreen.ts` (new) | The screen change. A refusal says "Not saved." with the reason. After any other failure it loads the list again and says saved only if the list has the wanted value. The tag always comes from the list. |
| `ManageRoomsPage.test.tsx` | One new test. |
| `e2e/tour-data.mjs` | One room gets a screen. |

The call is under `/api/rooms/**`, so today's rule (manager only, anti-forgery token) covers it without a change. It never touches bookings.

## How it was tested
- All backend tests passed (121, none failed or skipped), including `ChangeScreenTest` and `ScreenShownTest`.
- All screen tests passed (37 of 37), and the type check passed.
- New unit test: "says saved when the answer got lost but the list has the change, until the next action".
- In this work folder, `npm test` ends with an error although all 37 pass: an empty `package.json` stands above `app/`, outside the app. On a copy of `app/frontend` elsewhere it ends cleanly.
- Not run: the tour with `tour-data.mjs`, and no check in a real browser.

## The hidden test for REQ-9.b
It came back as failing. I can't see it; what it most likely waits for is `app/README.md`, which the design counts as a local-run file and whose step 1 still names `APP_SECRET_KEY`. `compose.yaml` and `.env.example` name neither setting, and `LocalRunSettingsTest` passes (run again now). REQ-9 is not part of T-002, and I may not change `README.md`, so no code changed.

**For a person, before the release** (already in the task list, unless the document update at the end does it): in `app/README.md`, step 1, delete the sentence "`compose.yaml` still asks for `APP_SECRET_KEY`, although the app no longer uses it."

## Risk
Low. It is one update of one column. The layout of the second button on a narrow phone has not been seen; the buttons wrap.

## What I noticed
Nothing.
