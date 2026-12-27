# Security review: the office manager books up to 3 hours (T-004)

## In short
The change is safe: I found no threat. The server picks the 2 or 3 hour limit from the signed-in person's role, and nothing the page sends can change it. I read the code and ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | The longest booking now depends on the role: 3 hours for the manager, 2 for anyone else | None: the role comes from the session, and `ActiveAccountFilter` ends a session whose role no longer matches the account |
| `frontend/src/features/rooms/BookingDialog.tsx` | The box names the person's own limit | None: only a number in the text, the server still checks |
| `frontend/src/features/rooms/RoomsPage.tsx` | The screen names the person's own limit and passes it to the box | None: only words on the screen, taken from the role the server gave |

## Threats
None

## Agreed fixes
None

## Handled well
- `checkTimes(wanted.start(), wanted.end(), person.role())` uses the role of the signed-in person, never a value from the request. The database allows 3 hours for everyone, so this is the only check that holds staff to 2.
- Any role other than `MANAGER` gets the 2 hour limit, so the check fails towards the stricter side.
- Times must be whole 30 minute steps with no seconds, and the end must be after the start, before the length is compared.
- The locks on the person and the room, the overlap check and the limit of 3 bookings to come are still there.
