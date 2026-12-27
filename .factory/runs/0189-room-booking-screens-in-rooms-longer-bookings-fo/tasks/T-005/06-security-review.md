# Security review: say at once that the booking limit is reached (T-005)

## In short
The change is safe: I found no threat. It only changes what the booking box shows and when the page loads the day again, and the server still refuses a fourth booking, counted under a lock on the person. I read the code and ran nothing.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/rooms/BookingDialog.tsx` | At 3 bookings to come, shows a fixed message and turns Book off until something is sent | None: a help on screen only, with no text from a user; the server enforces the limit |
| `frontend/src/features/rooms/RoomsPage.tsx` | Opening the box also loads the day again | None: the same signed-in read the page already makes, started by a click |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| None | The threat model of the design lists no threats |

## Handled well
- `BookingController.book` locks the person, then counts the bookings to come and refuses at the limit. Turning Book off in the box doesn't replace this.
- The count in the box comes from the server's day answer, for the signed-in person only.
