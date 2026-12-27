# Threats: screens in rooms, longer bookings for the manager

## In short
The design is safe to build: I found no real threat. What matters most while building is that the server picks the 2 or 3 hour limit from the signed-in person's role, and that only the manager can change a room's screen mark, both as designed. This is a review of the design and the code map; the app's code was not among my files, so what they say about today's protections is not checked against it.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `POST /api/rooms/{id}/screen` | Office manager | The screen mark of a room in use | None: covered by the manager-only rule on `/api/rooms/**` and today's anti-forgery token |
| `POST /api/rooms` | Office manager | A new room and its mark | None: same manager-only rule and checks as today |
| `GET /api/rooms` | Office manager | Rooms and their marks | None: one harmless field more, same access |
| `GET /api/days/today` and `GET /api/days/{day}` | Everyone signed in | Rooms, marks and bookings of a day | None: the mark isn't private, and signed out gets 401 |
| `POST /api/bookings` | Everyone signed in | Bookings | None: the server limits the length by role, and the other checks and locks stay |
| Column `room.has_screen` | The app, our own team | Whether a room has a screen | None: not personal data (P1) |
| Rule `booking_length` and migration `V6` | The release job, without a person | Table `booking` and `room` | None: no new rights for the app's login, no row changed beyond the new mark |
| Tick "Only rooms with a screen" | Everyone signed in | Only what the page already loaded | None: hides rooms on screen, gives nothing more |
| Local-run files and `.github/workflows/ci.yml` | Our own team, the pipeline | Settings for local and test runs | None: only two unused settings go, and the database passwords stay required |

## Threats
None

## Handled well
- `BookingController` chooses 3 or 2 hours by `SignedInUser.role()`, never by anything the page sends, and a test sends a staff booking of 2.5 hours directly to the call. The database now allows 3 hours for everyone, so this check is the only one that holds staff to 2.
- The new call sits under `/api/rooms/**`, which only the manager may call. Keep its path there.
- The overlap check, the locks, the check for an identical booking and the database's rule against overlaps stay as they are.
- The server still refuses a fourth booking; turning Book off in the box is only a help on screen.
- The database still has a length limit and the other booking rules; `V6` replaces the length rule only, and a test shows that a cancelled booking without a reason is still refused.
