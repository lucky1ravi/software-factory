# My bookings, cancelling, and at most 3 bookings to come (T-007)

## Why
There was no way to see or cancel your own bookings, and no limit on how many you could hold.

## Plan
1. Count the limit of 3 in the booking call, after the locks on person and room.
2. Add the My bookings call and the cancel call (lock, owner or manager, already cancelled, started).
3. Add the My bookings screen, and the manager's cancel buttons on the day view.

## What changed
| File | Change |
| --- | --- |
| `BookingController.java` | Refuses a fourth booking to come (not cancelled, not ended), for the manager too |
| `MyBookingsController.java` (new) | `GET /api/my-bookings` for the signed-in person; `POST /api/bookings/{id}/cancel`, reason `owner` or `manager` |
| `MyBookingsPage.java` (new), `SecurityConfig.java` | The address `/my-bookings` serves the app |
| `DayController.java` | Also returns how many bookings you have to come, and whether each one has started (as the design says) |
| `features/bookings/` (new), `App.tsx`, `Layout.tsx`, `types.ts` | My bookings screen and menu item; cancel button and answer |
| `Layout.tsx` (after review) | At 760 px and below the menu has its own full-width row, items side by side, as in the prototype |
| `RoomsPage.tsx`, `RoomCard.tsx`, `BookingDialog.tsx`, `Button.tsx` | Manager's cancel buttons (on all bookings, as in the prototype); the "3 to come" texts. A lost booking now says "Check My bookings", as the design says |

## How it was tested
- Back end: `mvn test`, 63 tests, 0 failures. Front end: `npm test`, 22 of 22 pass, and `tsc` is clean.
- Here `npm test` still ends with exit code 1. It reports that it can't read an empty `package.json` in the folder above `app/`, which looks like a placeholder of the build box.
- New own tests: cancelling up to the second of the start; an ended booking stops counting and leaves the list the next day (set clock); the My bookings screen (2); the manager's and staff's day view (2).
- Changed two earlier own tests. The 50-round overlap test now cancels each round's booking, so no one reaches the new limit. The lost-connection screen test expects the new wording.
- The narrow menu: the front end builds and the built CSS has the rule for widths below 761 px. Back end and front end tests were run again after it, with the same results.
- **Not checked:** how it looks, and REQ-19.a (no sideways scrolling at 360 pixels). The box doesn't let a browser start. By estimate all four manager items fit in one row, but somebody should look on a phone.

## Risk
Low. Cancelling can't be undone in the app, and there is no confirm step, as in the prototype. The row is kept with time and reason.

## What I noticed
Nothing.
