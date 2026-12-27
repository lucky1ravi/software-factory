# Data: screens in rooms, longer bookings for the manager

## Tables
### room (changed)
| Column | Type | Rules |
| --- | --- | --- |
| has_screen | boolean | Never empty. "No" (`false`) unless said otherwise |

### booking (changed: one rule, no column)
| Column | Type | Rules |
| --- | --- | --- |
| starts_at, ends_at | timestamptz, as today | The end is after the start, and at most 3 hours later (today 2). The rule gets the name `booking_length` |

The rule that staff book at most 2 hours is in the app, because this table doesn't know a person's role. All other rules stay, also the one against overlaps. The app's login may already read, add and change both tables, so it needs no new rights.

## Migration
Both steps are in one new file, `V6__screens_and_longer_bookings.sql`. Flyway runs it in one transaction: all of it or nothing. `V4` and `V5` are not edited.

1. Add `has_screen boolean NOT NULL DEFAULT false` to `room`. Every room, also removed ones, starts with no screen; names, sizes and bookings aren't touched. The old version doesn't name this column: it can still read rooms, and rooms it adds get "no".
2. In one command on `booking`, drop the unnamed rule for the length and add `booking_length` with 3 hours. Every booking there is fits, because it's 2 hours or less. The old version makes only bookings of up to 2 hours, which the new rule allows, and it can show longer ones. Calls on bookings wait for a moment while the rule is checked.

PostgreSQL should have named the old rule `booking_check`, and the rule for cancelled bookings `booking_check1`. Check this in the test database before writing the file. Tests on the finished database:
- 3 hours are taken, and 3 hours 30 minutes are refused.
- An end before the start is refused.
- A cancelled booking without a reason is still refused. This shows that the right rule was dropped.
- `UpgradeTest` shows that all rows from before are still the same.

## Going back
Release the older version, and leave the database as it is. Nothing has to be undone.

- The older version works with the new column and the wider rule. Flyway's normal setting accepts a database that is one change ahead, and the app doesn't change that setting. Try it once on staging.
- While the older version runs, nobody sees or can change which rooms have a screen. The marks are kept and show again with the new version.
- Bookings of 3 hours stay, and are shown and can be cancelled. The manager can't make new ones over 2 hours.
- Don't put the 2-hour rule back: it would fail as long as there are longer bookings, and they must not be deleted for it.

## Personal data
- No new personal data (P1). The mark is about a room, not a person.
- Who booked what is kept as today. This work adds no deletion date (P5), as the requirements say.
- Samples and tests use invented people only (P10).
