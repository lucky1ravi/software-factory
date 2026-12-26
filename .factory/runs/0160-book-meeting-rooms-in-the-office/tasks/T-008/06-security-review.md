# Security review: The manager adds rooms (T-008)

## In short
The change is safe: I found no new threat. The server allows only the office manager to list and add rooms, and the new `/rooms` page address returns the app's page with no data in it. I read the code and ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | The page address `/rooms` is open to everyone; the manager-only rule for `/api/rooms/**` stays | None: the page holds no data |
| `backend/src/main/java/com/wissen/product/room/RoomController.java` | A new call `GET /api/rooms` with rooms and booking counts | None: manager only, no input from the caller, fixed query with a bound time, no names or titles of bookings |
| `backend/src/main/java/com/wissen/product/room/RoomsPage.java` | `GET /rooms` forwards to the app's page | None: fixed target, nothing from the caller |
| `frontend/src/App.tsx` | Shows Manage rooms to the manager and the refusal page to staff | None: the server enforces the role on every call |
| `frontend/src/api/types.ts` | Only a type | None: no behaviour |
| `frontend/src/components/Layout.tsx` | A link for the manager | None: the link gives no rights |
| `frontend/src/features/people/NoAccess.tsx` | Only the text of the refusal | None: no data |
| `frontend/src/features/rooms/ManageRoomsPage.tsx` | The list of rooms and the form that adds one | None: names are shown as plain text, and the post carries the token against forged calls |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not changed here; `requestCache(cache -> cache.disable())` and the token in its own cookie are still in `SecurityConfig.java` |
| 5 | Not part of this change |
| 6 | Not part of this change |

## Handled well
- `/api/people/**` and `/api/rooms/**` need the manager role in `SecurityConfig.java`, which covers both reading and adding rooms.
- `ActiveAccountFilter` compares the session's role and password version with the account on each call.
- The room name and size are checked on the server, and the database allows each name only once among rooms in use.
- All values go into the queries as parameters.
