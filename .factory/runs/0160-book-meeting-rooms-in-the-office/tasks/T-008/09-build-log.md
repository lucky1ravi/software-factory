# The office manager can add rooms under Manage rooms (T-008)

## Why
The server could already add a room (`POST /api/rooms`, from T-004), but there was no screen for it and no list of rooms for the manager (`GET /api/rooms`). So `AddRoomTest` (REQ-17.a to c) passed before this change too.

## Plan
1. Add `GET /api/rooms` for the manager: rooms in use, bookings to come, and whether one is going on.
2. Serve the address `/rooms` with the app's one page.
3. Add the Manage rooms screen and its menu entry, as in the prototype.
4. Add unit tests for the list and the screen.

## What changed
| File | Change |
| --- | --- |
| `room/RoomController.java` | `GET /api/rooms` |
| `room/RoomsPage.java` (new), `config/SecurityConfig.java` | `/rooms` answers with the page, which holds no data. The calls stay manager-only |
| `features/rooms/ManageRoomsPage.tsx` (new) | List of rooms and the "Add a room" form |
| `App.tsx`, `Layout.tsx`, `api/types.ts` | Route, "Manage rooms" in the manager's menu, type |
| `features/people/NoAccess.tsx` | The staff refusal now names adding rooms too |

## How it was tested
- All backend tests pass, with `AddRoomTest`.
- All 24 screen tests pass and the screen build succeeds. In this work folder, `npm test` sometimes exits with 1 although every test passes: it reads an empty `package.json` above `app/`, which is not part of the app. A copy of the frontend outside this folder exited with 0.
- New unit tests: `RoomControllerTest` (counts at the start and end of a booking, cancelled bookings, removed rooms, who may call) and `ManageRoomsPage.test.tsx` (adding, refusal).
- Not checked: the screen in a real browser, also at 360 and 1366 pixels (REQ-19).

## Risk
Low. The new call only reads. The list has no "Remove" button yet; that is T-009.

## What I noticed
The server's refusal sentences for a room differ a little from the prototype's (for example "There is a room with that name already."). I left them as they were.
