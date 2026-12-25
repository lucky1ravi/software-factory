# 3. The database itself refuses overlapping bookings, with btree_gist

Status: proposed

## Context
Two bookings of the same room must never overlap (REQ-8), also when two people book at the same moment (REQ-8.c). The app locks the room before it looks for a clash. That works as long as every piece of code that saves a booking uses the lock. The word "never" asks for a second guard that doesn't depend on it. PostgreSQL can refuse overlapping times with an exclusion constraint. To compare the room's number in the same rule, it needs the extension `btree_gist`.

## Decision
The first database change switches on `btree_gist` and creates the rule `booking_no_overlap` on the table `booking`. It covers the room and the time from start to end, for bookings that aren't cancelled. The app keeps its lock. It shows a refusal by this rule as "taken".

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Database rule with `btree_gist`, and the lock (chosen) | Nothing extra | The extension must be available wherever the app's database runs | Chosen |
| Only the lock on the room | Nothing extra | Later code that forgets the lock can store an overlap, and nobody notices | Simplest, and right while everyone follows it. But "never" would depend on that |
| One row for each half hour, with a normal unique rule on room and time | Nothing extra | The half-hour rows and the booking can get out of step | It needs no extension and is just as strict. But it needs a second table, up to 4 more rows for each booking, and code that frees them at each cancellation |

## Consequences
- Good: no code, and no correction by hand, can store an overlap while the rule is there.
- Good: the same rule makes the bookings of a room on a day quick to find.
- Bad: every database for this app must have the extension, also in development and in tests. A simpler stand-in database can't be used for tests.
- Bad: fewer developers know this kind of rule than a normal unique rule.
- To check: `btree_gist` comes with PostgreSQL 16, but nobody has tried it on our Amazon RDS yet. The builder confirms in the first hosted set-up that the app's database user may switch it on. If not, an administrator of the database does it once.
