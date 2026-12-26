# Security review: Office limits on length and days (T-006)

## In short
The change is safe: I found no threat. The server checks the 2 hour limit, started times and the 14 days for staff and manager alike, using its own clock, and reads that clock after the locks. I read the code; I did not run the app or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | Booking now refuses more than 2 hours, a day outside today to 14 days ahead, and a start that has passed | None: checked on the server before the only insert of a booking |
| `backend/src/main/java/com/wissen/product/booking/DayController.java` | The day call refuses days outside the range, so names and titles of other days can't be read through it. It also returns the first open start | None: sign-in is still required, and the new value holds nothing private |
| `frontend/src/api/types.ts` | One new field in the day's type | None: only a type |
| `frontend/src/features/rooms/BookingDialog.tsx` | Offers only days and starts that are still open | None: convenience only, the server enforces the rules |
| `frontend/src/features/rooms/RoomCard.tsx` | Shows the time already past as not bookable | None: only numbers and fixed text, shown as plain text |
| `frontend/src/features/rooms/RoomsPage.tsx` | Shows the limits, and goes back to today when a day is refused | None: no text from a user is newly shown |

## Threats

None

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
- `checkStillToCome` runs on the server, after the locks, with the server's clock in India time. The device's date plays no part.
- The repeat-press answer that comes before the date check returns only the caller's own existing booking and saves nothing.
- `checkDay` is one rule shared by reading a day and booking, so the two can't drift apart.
- The database still refuses a booking longer than 2 hours.
