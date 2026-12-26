# The office manager can remove a room (T-009)

## Why
There was no call and no button to remove a room (REQ-18), so its bookings could not be cancelled with it (REQ-16.b).

## Plan
1. Add `POST /api/rooms/{id}/remove`: lock the room, lock its bookings to come, compare the confirmed number.
2. Cancel those bookings as `room_removed` and mark the room as removed, in one transaction.
3. Add a Remove button and a confirm dialog to Manage rooms, as in the prototype.

## What changed
| File | Change |
| --- | --- |
| `room/RoomController.java` | The remove call. A changed number gets 409 with the new number, a second removal 409 "is removed already", an unknown room 404. Only the manager gets there (existing rule). |
| `rooms/removeRoom.tsx` (new) | The confirm dialog. After a refusal it shows the new number. After a lost connection it says that the removal is not certain. |
| `rooms/ManageRoomsPage.tsx` | Remove button for each room, and the answer at the top of the page. |
| `components/Button.tsx` | A filled red look for the "Yes, remove" button. |

Bookings that have started or ended are not cancelled, and the room's row stays. My bookings already showed the room's name and the reason, so it needed no change.

## How it was tested
- All backend tests: 83 run, none failed or skipped. This includes `RemoveRoomTest` and `ShowCancellationsTest`, of which 5 tests failed before the change.
- All frontend tests: 25 passed. The type check and the build pass.
- New unit tests: `removingCancelsOnlyTheBookingsThatHaveNotStarted` (set clock; a booking starting now stays) and "asks again with the new number, and then removes the room".
- Not checked: the screen in a real browser, so REQ-19.b (no sideways scrolling at 1366 pixels) needs a person's look.

## Risk
Low. A removal can't be undone, but it needs the confirmed number. The cancelled rows keep the time and the reason.

## What I noticed
The "… is added. Everyone can book it now." message under "Add a room" stays on screen if that same room is removed right afterwards.
