# Security review: Say when today's bookings can't be loaded (T-002)

## In short
I found no security hole in this change. A partner without a usable key is left out, so nothing is sent to it, every failure I traced in the code ends in fixed words, and the stricter check of the answer passes on all of it or none. I read the code but ran no tests or app here.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/apps/AppLinks.java` | A partner with a missing or unusable key is dropped at start instead of stopping the app; only its name is logged. Callers' keys and partners' addresses are checked as before | None: neither `PartnerGet` nor `PartnerApps.client()` can reach a dropped partner |
| `backend/src/main/java/com/wissen/product/apps/PartnerGet.java` | The pattern for a usable key is now visible inside its package | None: the pattern is the same |
| `backend/src/main/java/com/wissen/product/rooms/RoomBookingsController.java` | Checks the length of each text and the form of each time in Room Booking's answer | None: a wrong entry gives the fixed 502, and nothing of the answer is logged |
| `frontend/src/api/client.ts` | A read call can be given a time limit | None: cookies and the handling of 401 are unchanged |
| `frontend/src/features/rooms/TodaysRoomsPage.tsx` | Gives up after 7 seconds and also asks when the browser says it is offline | None: on a failure only the fixed message shows, and nothing is kept after leaving |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | No fix was agreed (Low, "None now"); not part of this change |
| 2 | No fix was agreed (Low, "None now"); not part of this change |

## Handled well
- `PartnerGet` sends the key only to HTTPS or to one's own computer, follows no redirect and limits the wait for the whole answer.
- Failures carry fixed words only, without the exception, its cause or the answer body.
- A short key of a calling app still stops the start, so the change for partners does not weaken who may call Bench Tracker.
- `SecurityConfig` names the one room-bookings call with its three roles and refuses every other path under it.
