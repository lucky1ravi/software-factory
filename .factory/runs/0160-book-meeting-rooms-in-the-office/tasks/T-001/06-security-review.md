# Security review: Tables for people, rooms and bookings (T-001)

## In short
The change opens no new way in: it adds three tables and the three first rooms, and no code that answers a call reads or writes them yet. I found no threat in it. The app's login gets no right to delete from the new tables.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/resources/db/migration/V4__room_booking.sql` | New tables for accounts, rooms and bookings. The app's login may read, add and change rows, not delete them | None: no call uses the tables yet, passwords have only a hash column, and nobody else is granted access |
| `backend/src/main/resources/db/migration/V5__first_rooms.sql` | Adds three rooms with fixed values | None: no input from anyone, and nothing private |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. It only adds `failed_sign_ins` and `locked_until` for the lock that T-002 is to keep |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |
| 5 | Not part of this change |
| 6 | Not part of this change |

## Handled well
- `GRANT SELECT, INSERT, UPDATE` leaves out `DELETE`, so the app's login can't delete accounts, rooms or bookings.
- `booking_no_overlap` makes the database itself refuse two active bookings of a room at the same time.
- The unique index on the email of active accounts stops two active accounts from sharing a sign-in name, and the check keeps emails in small letters.
- The sample rows with a made-up hash are under `src/test`, not among the database changes that the app runs.
