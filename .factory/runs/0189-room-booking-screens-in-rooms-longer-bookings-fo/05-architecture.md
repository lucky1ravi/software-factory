# Design: screens in rooms, longer bookings for the manager

## In short
Each room gets a yes/no mark for a video screen, which the office manager sets on Manage rooms and everyone sees on Rooms. The manager can book up to 3 hours, the booking box says at once when the limit of 3 bookings is reached, and two unused settings leave the local-run files. Everything stays in the one app and its one database, and adds US$ 0 a month. The easiest thing to miss: the database itself also refuses bookings over 2 hours, so changing only the app's check would make the manager's longer bookings fail.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot 4.2 | Used today |
| Screens | React with TypeScript, Vite, Tailwind and TanStack Query | Used today |
| Database | PostgreSQL 16, changed by Flyway | Used today |
| Tests | JUnit with its own PostgreSQL, Vitest, Playwright | Used today |
| Local run | Docker Compose | Used today |

## New in the stack
None

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Database (`V6__screens_and_longer_bookings.sql`, new) | A room has a name and a size. No booking may be over 2 hours | A room also has `has_screen`. No booking may be over 3 hours |
| `RoomController` | Lists, adds and removes rooms | Also takes, gives and changes the screen mark |
| `DayController` | Gives the rooms of a day | Also says for each room whether it has a screen |
| `BookingController` | At most 2 hours for everyone | At most 3 hours for the manager and 2 for staff, by the role of the signed-in person |
| `SecurityConfig` | Only the manager may call `/api/rooms/**` | No change: the new call falls under this rule |
| Rooms screen (`RoomsPage`, `RoomCard`) | Shows all rooms in use | Shows "Video screen" and has the tick "Only rooms with a screen" |
| Booking box (`BookingDialog`) | Says "At most 2 hours" and the number of bookings | Names the person's own limit, and stops at once at 3 bookings |
| Manage rooms (`ManageRoomsPage`) | Adds and removes rooms | Also has "Has a video screen" when adding, and "Add screen" or "Take screen off" on each room |
| Local-run files (`compose.yaml`, `.env.example`, `README.md`) | Name `APP_SECRET_KEY` and `FIRST_COMPANY`; `compose.yaml` won't start without the first | Name neither |
| Pipeline (`.github/workflows/ci.yml`) | Makes an `APP_SECRET_KEY` for its test run | No longer does, so each run proves that the app starts without it |
| AWS files (`infra/`) and `release.yml` | Still name both settings | No change. The app ignores them there |

## Main flow
```mermaid
sequenceDiagram
  Manager->>App: Tulsi has a screen
  App->>Database: Set the mark, if Tulsi is still in use
  App-->>Manager: "Saved. Tulsi now has a video screen."
  Staff->>App: Open Rooms for a day
  App->>Database: Read rooms, marks and bookings
  App-->>Staff: All rooms, each with its mark
  Note over Staff: The tick hides rooms without a screen, in the page
  Manager->>App: Book Tulsi, 10:00 to 13:00
  App->>App: Manager: up to 3 hours. Staff: up to 2
  App->>Database: Lock person and room, check, save
  App-->>Manager: "Booked Tulsi"
```

## API
All fields named `screen` are JSON `true` or `false`.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `POST /api/rooms/{id}/screen` (new) with `{"screen": true}` | Office manager | Sets the mark to the value sent, and answers `{"message": "Saved. Neem now has a video screen."}` or `"Saved. Neem no longer has a video screen."` Setting the value it already has succeeds | 400 without a value. 401 signed out. 403 for staff. 404 "There is no such room." 409 "Neem has been removed." | REQ-2 |
| `POST /api/rooms` (changed) with `name`, `size`, `screen` | Office manager | Adds the room with its mark. `screen` missing or null means no screen. The answer also has `screen` | As today: 400 for a bad name or size, 401, 403 for staff, 409 when the name is taken | REQ-1 |
| `GET /api/rooms` (changed) | Office manager | Each room also has `screen` | As today: 401, 403 for staff | REQ-2, REQ-4 |
| `GET /api/days/today` and `GET /api/days/{day}` (changed) | Everyone signed in | Each room also has `screen`. The answer always has all rooms in use | As today: 401 signed out, 400 for a day that can't be booked | REQ-4, REQ-5, REQ-6 |
| `POST /api/bookings` (changed) | Everyone signed in | Same fields and answer. The longest time depends on the role | 400 "The limit is 2 hours for one booking." for staff, "3 hours" for the manager. All else as today | REQ-7 |

## Easy to get wrong
- **The 2 hours are also in the database.** `V4` has a rule that refuses longer bookings, and the code map doesn't mention it. `V6` replaces that rule. Never edit `V4`: the app would refuse to start on an existing database.
- **Staff must stay at 2 hours.** The database now allows 3 hours for all, because it can't see the role. So `BookingController` must check by `SignedInUser.role()`, never by anything the page sends. A test sends a staff booking of 2.5 hours directly to the call.
- **Set the mark, don't flip it.** The page sends the value it wants. A double click, a second try or two open windows then can't turn it back by accident. The last change wins.
- **A room removed meanwhile.** One update sets the mark only where `removed_at` is empty. If no row changed, the app looks up why and answers 404 or 409. The page writes "Not saved." before the reason, using the name it had when the button was pressed, and loads the list again.
- **A lost connection while changing the mark.** The tag "Video screen" always comes from the server's list, never from the click. After a failure without a clear answer, the page loads the list again. If the list has the wanted value, the change did arrive, and the page says it is saved. Otherwise, also when the list can't be loaded, it says "Not saved. Neem has not been changed. Check your connection and try again."
- **An old count in the booking box.** Someone may have cancelled on another device. Opening the box therefore also loads the day again, and the box follows the new count. It opens at once and doesn't wait for this. The test in `RoomsPage.test.tsx` that counts 2 loads will count 3.
- **The limit message after pressing Book.** It shows, and Book is off, only while nothing was sent from this box. After a try, the answer to that try is shown instead and Book works again. Otherwise a third booking whose answer got lost would block its own second try. The server still refuses a fourth.
- **Three different empty pages.** No rooms at all: "No rooms yet", ticked or not. Rooms but none with a screen, and ticked: "No rooms with a screen". Loading failed: only the error, neither of those sentences.
- **The tick is only in the page's memory.** It is a state of `RoomsPage` that starts as off. It is not in the address or in the browser's storage. Changing the day keeps it; the menu links and a reload load the page anew.
- **The booking box gets all rooms, not the ticked ones.** It has its own room list today, and must keep the picked room if its screen is taken off meanwhile.
- **Tick boxes on a phone.** `index.css` makes every `input` full width with a border. The two new tick boxes need their own small size. "Video screen" and the tick must wrap, not push the page wider than 360 px.
- **An existing test says the opposite now.** `BookingRulesHeldOutTest.req_9_b` expects the manager to be refused at 2.5 hours. It has to expect a refusal at 3.5 hours with "3 hours". Tests in `ManageRoomsPage.test.tsx` that compare what is sent need `screen: false`. No other rule in the tests is loosened.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Load the rooms of a day | 95% of calls in under 500 ms, 25 people at once (today's target in `e2e/targets.json`) | Load test on staging with signed-in, invented accounts. The pipeline's load test doesn't sign in, so it doesn't cover this |
| Change a room's screen, make a booking | 95% of calls in under 500 ms | The same test on staging |
| Tick or untick | The list changes with no call to the server | Screen test that counts the calls |
| Database change at release | Under 1 second | Time it on staging with 10,000 invented bookings |

## What I assumed
- One office, with at most 50 rooms, 200 people and 10,000 bookings. So the page can hide rooms itself, and no index is needed.
- The prototype shows what is new, not a rebuild of the booking box. The box keeps its Room and Booking day fields, its button "Book room", and its Start and End lists. A too long time is refused by the server when pressing Book, as today. Colours and other words also stay as in the app.
- The limit message replaces "You have 3 of 3 bookings to come" and stands above the fields. The fields can still be used, as in the prototype.
- In the box and on the Rooms screen, the manager reads "3 hours" where staff read "2 hours".
- Manage rooms keeps the texts of today for adding and removing. A new action clears the message of the last one.
- "Local-run files" are `compose.yaml`, `.env.example` and `README.md`. A person's own `.env` may keep the two lines: Compose passes them on and the app ignores them.
- `README.md` also gets the new rule of 3 hours and a line on screens. `e2e/tour-data.mjs` gives one room a screen, so that the pictures for approval show it.
- Nothing was run for this design. The code was read.

## Not needed now
- A filter on the server or a new call for it: the day's answer already has every room.
- A table of room equipment: only a video screen is asked for.
- A setting for the 2 and 3 hours: they are fixed rules, like the others in `BookingController`.
- A record of who changed a room's screen (P6): the requirements leave it out.
- A decision record (ADR): nothing here is expensive to change later or adds a new part.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The form sends `screen` with `POST /api/rooms`; the box starts unticked, and missing means no. One insert saves name, size and mark, so a taken name saves nothing. Staff get 403 |
| REQ-2 | `POST /api/rooms/{id}/screen` changes only the mark, never bookings, and creates no message for anyone else. Staff get 403, a removed room 409. The page says "Not saved" after a failure and takes the tag from the server's list |
| REQ-3 | `V6` adds `has_screen` as "no" for all rooms and touches no other value. The mark is in the database, so a restart keeps it |
| REQ-4 | `screen` in the answers for a day and for Manage rooms. Both screens show "Video screen" only when it is true. Signed out, both calls answer 401 with no data |
| REQ-5 | `RoomsPage` hides rooms without a screen from the day it has loaded. Order of what it shows: error, "No rooms yet", "No rooms with a screen", rooms. The tick is there also when loading failed |
| REQ-6 | The tick is a state of `RoomsPage`: it survives another day, and not a new page load |
| REQ-7 | `BookingController` picks 3 or 2 hours by role, and `V6` lets the database take 3. Overlap check, locks and the check for an identical booking stay as they are |
| REQ-8 | `BookingDialog` uses `toCome`, which the day already gives and which leaves out cancelled and ended bookings. At 3 it shows the message and turns Book off, for both roles. The server's own check stays |
| REQ-9 | Both names leave the local-run files. The required `DB_OWNER_PASSWORD` and `DB_APP_PASSWORD` are still asked for. The pipeline starts the app without the two settings |
