# Security review: T-004, book a room and see who booked

## In short
The change is safe to go on: the person who books comes from the session, adding a room is for the manager only, every query takes parameters, and titles and names are shown as text. There are two Low points, which the design's later rules or one setting would close. This comes from reading the code; I ran no test or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | A new call that books a room for the signed-in person | 1 |
| `backend/src/main/java/com/wissen/product/booking/DayController.java` | The day call now returns titles and names of bookings to everyone signed in | 2 |
| `backend/src/main/java/com/wissen/product/room/RoomController.java` | A new call that adds a room | None: manager only by `SecurityConfig`, name and size checked |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | `/api/rooms/**` is for the manager only | None: it stands before the wider `/api/**` rule |
| `backend/src/main/java/com/wissen/product/config/TimeConfig.java` | A shared clock and the office's time zone | None: the time comes from the server |
| `backend/src/main/java/com/wissen/product/web/Input.java` | The text check moved here to be shared | None: the same checks as before |
| `backend/src/main/java/com/wissen/product/account/PeopleController.java` | Uses the shared text check | None: the same checks, and the log line stays |
| `e2e/tour-data.mjs` | The screen tour makes two sample bookings | None: made-up titles, no new login or address |
| `frontend/src/api/types.ts` | Describes a booking | None: types only |
| `frontend/src/features/rooms/BookingDialog.tsx` | The form that books | None: the server checks what it sends, and messages are shown as text |
| `frontend/src/features/rooms/RoomCard.tsx` | Shows titles and names | None: shown as plain text, and the bar's style uses only times |
| `frontend/src/features/rooms/RoomsPage.tsx` | Opens the form and says what was booked | None: shown as plain text |
| `frontend/src/features/rooms/days.ts` | Turns times into minutes and back | None: no data from others |

## Threats

### 1. Low: A booking over 2 hours can put its title into the logs
- Where: `backend/src/main/java/com/wissen/product/booking/BookingController.java`
- Line: `checkTimes(wanted.start(), wanted.end());`
- Kind: See data
- How: A signed-in person picks a time over 2 hours, which the form allows. The app doesn't check the length yet, so the database refuses the row. By default the database driver's error text then holds the whole row, title included, and the uncaught error is logged, where our own team can read it. The data model says titles are never logged.
- Fix: In `application.yml`, set `spring.datasource.hikari.data-source-properties.logServerErrorDetail: false`. The 2-hour check of T-006 closes this way in, but the setting also covers other refused rows.
- Test: Given a booking of 3 hours with the title "Secret plan", when it is sent, then nothing is booked and no log line holds "Secret plan".

### 2. Low: The day call shows the bookings of any day
- Where: `backend/src/main/java/com/wissen/product/booking/DayController.java`
- Line: `Day show(@PathVariable @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate day,`
- Kind: See data
- How: A signed-in person types an old date into the address and sees who booked which room then, with the titles. The design limits the call to today and the next 14 days.
- Fix: Nothing more in this task: T-006 already has the rule that `GET /api/days` answers 400 outside today to 14 days ahead. Keep it.
- Test: Given a booking from yesterday, when a signed-in person asks for that day, then the answer is 400 and holds no name or title.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change; `requestCache(cache -> cache.disable())` is still in `SecurityConfig.java` |
| 5 | Not part of this change |
| 6 | For adding a person: `log.info("Account {} was added by account {}", id, manager.id())` is still in `PeopleController.java`. Switch-off and new password are not part of this change |

## Handled well
- The booking's owner is `person.id()` from the session; the call takes no person from the caller.
- `/api/rooms/**` needs the manager role in `SecurityConfig`, before the rule for all signed-in people.
- All values reach the database as parameters, never as part of the query text.
- Titles and names are put on the page by React as text.
- The database rule `booking_no_overlap` already refuses an overlap, before the locks of T-005.
