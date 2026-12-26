# A room can't be booked twice for the same time (T-005)

## Why
Booking saved straight away, without looking for a clash. The database rule refused the overlap, but the person got an error instead of "taken", also after pressing Book twice (REQ-8).

## Plan
1. Lock the person, then the room, in one transaction.
2. Return the booking if this person already has exactly this one.
3. Otherwise refuse a taken time, and answer the database's own refusal as "taken" too.
4. Test 20 calls at once, 50 times.

## What changed
| File | Change |
| --- | --- |
| `booking/BookingController.java` | The locks, the check for the same booking, and 409 "That time is taken: Tulsi is booked 11:00–12:00." |
| `booking/DayController.java` | Its time format is now used by both |
| `booking/BookingControllerTest.java` | New unit tests |

The screens are unchanged: the Book button was already off while the call runs, and a 409 already shows its sentence followed by "Nothing was booked."

## How it was tested
- `NoOverlapTest` failed before in 3 of its 4 tests (the database's refusal came out as an error).
- After: all 41 backend tests and all 15 screen tests pass.
- New: `ofTwentyCallsAtTheSameMomentExactlyOneIsBookedFiftyTimesOver`, `theSameBookingAgainIsAnsweredWithTheOneThatIsThere`, `aRefusalByTheDatabasesOwnGuardReadsAsTaken`.
- Not checked in a real browser.

## Risk
Low. Bookings of one room now wait for each other, which is short. Later changes must lock in the same order (person, then room), or two calls could block each other.

## What I noticed
Nothing.
