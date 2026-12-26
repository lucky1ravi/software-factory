# Security review: The manager removes a room (T-009)

## In short
The change is safe: I found no threat in it. The new call is for the manager only, the server counts the bookings itself under a lock, and only bookings that haven't started are cancelled. I read the code and ran no tests or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/room/RoomController.java` | A new call, `POST /api/rooms/{id}/remove`, that marks a room as removed and cancels its future bookings | None: `/api/rooms/**` needs the manager role, the SQL uses parameters, and it all runs in one transaction |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | The refusal for a removed room now names it | None: only signed-in people get it, and everyone signed in could see room names |
| `frontend/src/features/rooms/removeRoom.tsx` | A new dialog that confirms a removal and sends the number shown | None: names are shown as plain text, and the server checks the number again |
| `frontend/src/features/rooms/ManageRoomsPage.tsx` | A Remove button for each room, and the result message | None: the page is only a view of a call for the manager |
| `frontend/src/features/rooms/BookingDialog.tsx` | The picked room stays picked when the day is loaded again without it | None: the server still refuses a removed room |
| `frontend/src/components/Button.tsx` | A new button look | None: only layout |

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
| 6 | Not part of this change: it covers adding a person, switching off and new passwords |

## Handled well
- `.requestMatchers("/api/people/**", "/api/rooms/**").hasRole("MANAGER")` in `SecurityConfig.java` covers the new call. Keep new room calls under that path.
- The room is locked before its bookings are counted, and booking locks the same row, so no booking can slip in during a removal.
- A changed number is refused before anything is written.
- A booking cancelled by its owner at the same moment is not overwritten: the removal only picks rows with `cancelled_at IS NULL` and locks them.
- The room is marked as removed and never deleted, so past bookings stay.
