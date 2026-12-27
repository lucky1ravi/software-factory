# Security review: give an existing room a screen or take it off (T-002)

## In short
The change is safe: I found no threat. The new call is manager-only, needs today's anti-forgery token, takes only a true or false value, and changes only the screen mark of a room that is in use. I read the code and ran nothing, so the tests are not checked here.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/room/RoomController.java` | A new call `POST /api/rooms/{id}/screen`; the answer record of removal is renamed | None: under the manager-only rule on `/api/rooms/**`, values passed as query parameters, removed rooms left alone |
| `frontend/src/features/rooms/ManageRoomsPage.tsx` | A button that calls the new call, and its messages | None: room names and messages are shown as text, and the server still decides who may change |
| `frontend/src/features/rooms/changeScreen.ts` | Sends the change and, without a clear answer, loads the list again | None: the address holds only the room number from the server's list, and no new data is read or kept |
| `e2e/tour-data.mjs` | Gives one made-up room a screen through the new call | None: uses the app's own API, adds no login or secret |

## Threats
None

## Agreed fixes
None

## Handled well
- `SecurityConfig` allows `/api/rooms/**` only to the manager, so the new call is covered. Keep its path under there.
- One `UPDATE ... WHERE id = :id AND removed_at IS NULL` both checks and changes, so a room removed at the same moment stays as it was.
- The call sets the value sent and never flips it, so sending it twice does no harm.
- A missing value is refused with 400 and changes nothing.
