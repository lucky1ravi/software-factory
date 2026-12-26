# Security review: My bookings, cancelling, and at most 3 to come (T-007)

## In short
I found no security hole in this change. The server takes the person from the session, checks owner or manager before it cancels, and counts the limit of 3 under the lock on the person. I read the code and did not run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | The limit of 3 bookings to come, counted after the lock on the person | None: two calls at once are handled one after the other |
| `backend/src/main/java/com/wissen/product/booking/DayController.java` | The day answer adds "started" and the caller's own number of bookings to come | None: the number is only the caller's own |
| `backend/src/main/java/com/wissen/product/booking/MyBookingsController.java` | New calls that list own bookings and cancel a booking | None: person from the session, owner or manager checked on the server, protection against forged calls applies |
| `backend/src/main/java/com/wissen/product/booking/MyBookingsPage.java` | New page address `/my-bookings` | None: it only forwards to the empty app page |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `/my-bookings` is open to everyone | None: the exact address only, and it holds no data |
| `frontend/src/App.tsx` | Picks the new screen; the manager gets cancel buttons | None: the server decides who may cancel |
| `frontend/src/api/types.ts` | Types for the new data | None: no behaviour |
| `frontend/src/components/Button.tsx` | A second look for buttons | None: only the look |
| `frontend/src/components/Layout.tsx` | A menu link and the layout for phones | None: fixed addresses |
| `frontend/src/features/bookings/MyBookingsPage.tsx` | Shows own bookings | None: titles and room names are shown as plain text, and the data is not kept after leaving |
| `frontend/src/features/bookings/cancel.tsx` | Sends the cancel call and shows the answer | None: the address is built from a number, the message is plain text |
| `frontend/src/features/rooms/BookingDialog.tsx` | Shows how many bookings are to come | None: only the caller's own number |
| `frontend/src/features/rooms/RoomCard.tsx` | A cancel button for the manager | None: the server checks the role again |
| `frontend/src/features/rooms/RoomsPage.tsx` | Passes the cancel action to the manager's view | None: the server checks the role again |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (nothing was agreed for now) |
| 2 | Not part of this change (nothing was agreed for now) |
| 3 | Not part of this change (nothing was agreed for now) |
| 4 | The new page starts no sign-in state, and `.requestCache(cache -> cache.disable())` in `SecurityConfig.java` is kept |
| 5 | Not part of this change |
| 6 | Not part of this change (it covers account actions) |

## Handled well
- The list of own bookings finds the person from the session, never from the call.
- The cancel call locks the booking, then checks owner or manager before it says anything about the booking.
- The clock is read after the lock, so waiting can't let someone cancel a booking that has started.
- The limit of 3 is counted on the server under the lock on the person.
- A 401 from any new call loads the page anew, which drops all data.
