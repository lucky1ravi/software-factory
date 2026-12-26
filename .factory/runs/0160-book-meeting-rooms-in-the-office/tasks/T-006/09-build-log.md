# Bookings are now limited to 2 hours, to times not yet started and to 14 days ahead

## Why
T-006: the server accepted any day, also a past one. A booking over 2 hours was stopped only by the database, as an error instead of a reason.

## Plan
1. Server: refuse more than 2 hours, a started time and days outside today to 14 ahead, with the clock read after the locks.
2. Server: `GET /api/days` refuses days outside that range and names today's first open start.
3. Screens: offer no started time, and say the limits.
4. Own tests with a set clock, then run everything.

## What changed
| File | Change |
| --- | --- |
| `BookingController.java` | The three limits, each with its reason, the same for the manager. A repeated Book still gets the booking that is there |
| `DayController.java` | 400 outside today to 14 days ahead. New field `firstStart`, as in the design |
| `RoomsPage.tsx`, `RoomCard.tsx` | Started time is greyed as "Before 10:30", the limits are written out, and an old address goes to today |
| `BookingDialog.tsx` | For today, only times not yet started. Today is left out when none is left |

## How it was tested
- All backend tests pass, `LongestBookingTest` and `DaysToBookTest` included (both failed before).
- All 18 screen tests pass and the type check is clean. In this work folder `npm test` exits 1, because an empty `package.json` above `app/` can't be read. From a copy of `frontend/` elsewhere it exits 0.
- New in `BookingControllerTest`: at 10:15 a 10:00 start is refused, the last day is the 14th, the time is read after the locks, and the first open start. Its clock is now set, because its fixed day in 2030 is beyond 14 days.
- New in `RoomsPage.test.tsx`: no started time offered, none left today, old address.
- Not checked: the look in a real browser.

## Risk
Low. A page left open can still show a time that has started since. The server refuses it with the reason, and the screen then loads the day again.

## What I noticed
Nothing.
