# People can book a room and see who booked (T-004)

## Why
The rooms screen showed every room as free, and there was no way to book or to add a room.

## Plan
1. `POST /api/rooms` for the manager, with name and size checks.
2. `POST /api/bookings` with the title and time checks, in India time.
3. The day call returns each room's bookings; a `Clock` bean that tests can set.
4. Screen: free and booked times, a booking dialog, honest messages.

## What changed
| File | Change |
| --- | --- |
| `booking/BookingController.java` (new) | Books a room: title, 30 minute steps, 08:00 to 20:00, end after start, room in use |
| `booking/DayController.java` | Each room comes with its bookings, with title, name and "mine" |
| `room/RoomController.java` (new) | Adds a room (manager only). No screen until T-008 |
| `config/SecurityConfig.java`, `TimeConfig.java` | `/api/rooms` for the manager; the office time zone and a clock |
| `web/Input.java`, `account/PeopleController.java` | The text check moved, so rooms use it too |
| `features/rooms/*`, `api/types.ts` | Booked and free times, the Book button and dialog, messages |
| `e2e/tour-data.mjs` | Two sample bookings for tomorrow, and a picture of that day |

## How it was tested
- All backend tests pass, including `BookARoomTest`, `WhoBookedTest`, `RoomsForADayTest` and `OfficeTimeTest`.
- All 15 screen tests pass, and the type check is clean. Four are new, in `RoomsPage.test.tsx`: "booked" only after the answer with the title as plain text, lost connection, lost connection while the day reload stalls, and refusal. I added `bookings` to that file's sample room.
- In this sandbox, `npm test` in `app/` exits with an error although the tests pass: an empty `package.json` lies above the app. From a copy elsewhere it exits cleanly.
- Not checked: how the screens look. There is no browser here, so the screen tour could not run.

## Corrected after review
- A lost connection is now said when the booking call gives up, without waiting for the day to load again. The new test failed before the fix.
- A long room name without spaces now wraps in the "Book" button too. Worked out from the CSS, not looked at in a browser.

## Risk
Until the next tasks are in, this is not ready for use:
- A taken time or more than 2 hours is stopped by the database, but answers with a general error (T-005, T-006).
- Past days and times that have started can be booked, and very distant dates are not refused cleanly (T-006).
- No limit of 3 bookings yet (T-007).

## What I noticed
- The lost-connection message says to check the day's bookings. T-007 adds "My bookings", which the prototype names there.
- The hints about 2 hours, 14 days and 3 bookings are left for the tasks that enforce them.
