# Security review: Today's rooms in Bench Tracker (T-001)

## In short
I found no security hole in this change. The server names the new call for admins, recruiters and delivery managers only, the existing account check runs before it, and the key goes only in the `Authorization` header to an encrypted or own-computer address. This comes from reading the code; I ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/apps/PartnerGet.java` | Sends the key to Room Booking, with no redirect, a 5 second limit on the whole answer and fixed failure words | None: only HTTPS or one's own computer, the key is checked before use, nothing of the call is quoted |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | Names `GET /api/room-bookings/today` for three roles and refuses all else under `/api/room-bookings/` | None: other methods and paths are refused |
| `backend/src/main/java/com/wissen/product/rooms/RoomBookingsController.java` | New call that passes on five text fields of Room Booking's answer | None: the caller sends nothing that is used, and logs and errors hold fixed texts |
| `e2e/walks.mjs` | Nothing, only test walks with invented data | None: not part of the app |
| `frontend/src/App.tsx` | New page address; a Member gets "You can't open this page" | None: the server also checks the role |
| `frontend/src/api/types.ts` | Nothing, only a type | None: no behaviour |
| `frontend/src/components/Layout.tsx` | Link in the top bar, not for Members | None: a link only |
| `frontend/src/features/home/HomePage.tsx` | Link on Home, not for Members | None: a link only |
| `frontend/src/features/rooms/TodaysRoomsPage.tsx` | Shows names and titles | None: shown as plain text, nothing kept after leaving, no old list after a failure |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change: Low, accepted with no fix for now |
| 2 | Not part of this change: Low, accepted with no fix for now |

## Handled well
- `ActiveAccountFilter` reads the account from the database at every request, and deactivation, password, authenticator, role and email changes raise the reset count or change what it compares. A session on the other copy therefore gets nothing.
- `PartnerGet` follows no redirect and keeps no cookie, so the key goes only to the set address.
- The controller copies only the five named fields, so anything extra that Room Booking sends never reaches the browser.
- Failures log a fixed word, without the exception, its cause or the answer body.
- Room Booking's refusal becomes a 502, so its error text stays on the server.
