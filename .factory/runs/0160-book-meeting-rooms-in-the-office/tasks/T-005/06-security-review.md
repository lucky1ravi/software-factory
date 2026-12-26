# Security review: Never two bookings of a room at the same time (T-005)

## In short
I found no High or Medium hole in this change: the person comes from the session, the queries use parameters, and the locks and the database rule stop overlaps. One older, small point remains: a booking that the database refuses for another reason can put its title into the log. I read the code and ran neither the app nor its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | Booking runs in one transaction with locks, returns the caller's own identical booking, and refuses a taken time with the room and the times | 1 |
| `backend/src/main/java/com/wissen/product/booking/DayController.java` | The time formatter is now shared inside the package | None: only its visibility changes |

## Threats

### 1. Low: A booking title can end up in the log
- Where: `backend/src/main/java/com/wissen/product/booking/BookingController.java`
- Line: `throw refusal;`
- Kind: See data
- How: This is old. A signed-in person sends a booking longer than 2 hours directly to the call, which the app doesn't check yet, so the database refuses it and the app answers with an error. The database's message usually quotes the whole row, so our own team could read the title in the log, against the data design.
- Fix: T-006 already adds the 2 hour check before the insert, which closes this path. Nothing more is needed in T-005.
- Test: Given a booking of 2 hours 30 minutes with a title, when it is sent, then the answer is 400 and no log line holds the title.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |
| 5 | Not part of this change |
| 6 | Not part of this change |

## Handled well
- The person is taken from the session, and the search for the same booking is limited to that person, so nobody gets another's booking number.
- The person is locked before the room, and what is there is read after both locks.
- A refusal by `booking_no_overlap` is answered with a fixed sentence, without the database's own message.
- The "taken" message names only the room and the times, not who booked or the title.
- The book button is off while the call runs (`BookingDialog.tsx`, unchanged).
