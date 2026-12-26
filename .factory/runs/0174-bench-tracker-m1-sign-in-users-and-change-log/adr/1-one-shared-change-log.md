# 1. All modules write to one shared change log, with one row for each changed field

Status: proposed

## Context
Every change must be logged with who, which record, the old value, the new value and when (REQ-21). Five later modules must use the same log (REQ-28). The admin filters it by date, person and kind of record, and downloads it (REQ-23, REQ-24). A change that can't be logged must not happen, and no password may ever get in (REQ-20, REQ-21.d).

The starter has `History`, one table to which lines are only added, but without old and new values. We expect at most 100,000 entries over the next years. Entries can never be changed afterwards (REQ-27), so a wrong form would stay in the data for good.

## Decision
We extend the starter's `History` and its table. Each changed field is one row with the kind of record, the id and name of the record, the field, and the old and new value as readable text. The names of the person and the record are kept as they were at that time.

Each feature calls `History` itself, in the same transaction as its change. `History` leaves out fields that didn't change. The kind is free text, so a new module needs no change to the table.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Database triggers that log every change to a table | 0 | Copies password hashes and keys unless each such column is excluded. Doesn't know who is signed in unless it is told | Catches every change, even a forgotten one. But one missed column puts a secret in a log that nobody can clean |
| A log table for each module | 0 | Each module does it a little differently | Values keep their real types. But the one list with filters and one CSV would have to join six tables |
| One row for each save, with all changes as JSON | 0 | Harder to read and to put in a CSV | Fewer rows, and one save stays together. But the requirements ask for one entry for each field |

## Consequences
- Good: one screen, one filter and one download serve all later modules.
- Good: each feature decides what it logs, so a password can't slip in by itself.
- Bad: a developer can forget to call `History`. Each new change needs a test that looks for its log entry.
- Bad: values are text. Nobody can calculate with them, and wording changed later doesn't change older entries.
- Bad: names and emails stay in the log. Before real people's data is used, a rule for removing them is needed, and that will be harder with a log that can't be changed.
