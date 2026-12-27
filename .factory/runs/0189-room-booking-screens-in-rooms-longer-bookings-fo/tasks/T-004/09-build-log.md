# The office manager books up to 3 hours

## Why
The request changed a rule: the office manager may book 3 hours at once, staff stay at 2. The server and both screen texts had 2 hours for everyone.

## Plan
1. `BookingController`: 3 hours for the manager, 2 for staff, chosen by the signed-in role.
2. Rooms screen and booking box name the person's own limit.
3. After the return for REQ-9.b: leave the earlier hidden test file as it is, as answered, and run all tests again.

## What changed
| File | Change |
| --- | --- |
| `BookingController.java` | The limit depends on `SignedInUser.role()`, never on what the page sends. Overlap check, locks, identical-booking check and limit of 3 bookings are unchanged |
| `RoomsPage.tsx`, `BookingDialog.tsx` | Show 3 hours to the manager, 2 to staff |
| `RoomsPage.test.tsx` | Unit test for both texts, staff and manager |

No code changed after the return.

## How it was tested
- All backend tests: 130 run, 129 pass, **1 fails**. `ManagerThreeHoursTest` and `LongestBookingTest` pass.
- All screen tests: 49 pass, with the unit test `names the limit of … on the screen and in the booking box`.

**The one failure** is the old copy, in this folder, of `heldout/BookingRulesHeldOutTest.req_9_b_the_manager_cannot_book_longer_either`. It is an earlier feature's REQ-9.b: it expects the manager's 2.5-hour booking to be refused, which REQ-7 now allows. The answer of 27 December says the factory puts in the new version itself, so I left the file as it is. The new version is not in this folder, so I did not run it here.

## Risk
Low. The database now takes 3 hours from anyone, so only `BookingController` holds staff to 2; `req_7_c` checks that.

## What I noticed
`README.md` line 19 still says that one booking is at most 2 hours, for the office manager too. It is outside the files I may change.
