# Security review: screen mark when adding a room (T-001)

## In short
The change is safe: I found no threat. Only the office manager can set the screen mark, and staff are still held to 2 hours by the app, although the database now allows 3. I read the code and ran nothing.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/room/RoomController.java` | `POST /api/rooms` takes `screen`, and both room calls give it back | None: still under the manager-only rule on `/api/rooms/**` with the anti-forgery token, and the value is a boolean passed as a query parameter |
| `backend/src/main/java/com/wissen/product/booking/DayController.java` | Each room of a day also says whether it has a screen | None: not personal data, and only signed-in people reach the call |
| `backend/src/main/resources/db/migration/V6__screens_and_longer_bookings.sql` | New column, and the database's length limit goes from 2 to 3 hours | None: `LONGEST_BOOKING` in `BookingController` still refuses over 2 hours for everyone, and the app's login gets no new rights |
| `frontend/src/api/types.ts` | A type gains `screen` | None: types only |
| `frontend/src/features/rooms/ManageRoomsPage.tsx` | A tick box when adding a room, and the tag in the list | None: sends only true or false, and shows fixed text |
| `frontend/src/features/rooms/RoomCard.tsx` | Shows the tag | None: fixed text |
| `frontend/src/features/rooms/ScreenTag.tsx` | New tag "Video screen" | None: no text from a user |
| `frontend/src/index.css` | Size of tick boxes | None: only the layout |

## Threats
None

## Agreed fixes
None

## Handled well
- `SecurityConfig` allows `/api/rooms/**` to the manager only. Keep every room change under that path.
- `BookingController` still refuses over 2 hours for everyone. The database no longer does, so when T-004 adds 3 hours it must choose by `SignedInUser.role()`.
- The new value goes into the insert as a named query parameter.
- The overlap rule, the rule for cancelled bookings and the app's rights in the database stay as they were.
