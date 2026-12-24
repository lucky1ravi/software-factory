# 1. Reasons, notes and the record of who saved them get their own two tables

Status: proposed

## Context
Admins and staff must never get a note (REQ-6). Only customers' own cancellations count (REQ-9). Reason and note are deleted with the token (REQ-10), but the record of who saved them must stay at least one year, even if the token is deleted sooner (REQ-5.h). Token data goes to several screens and to live updates.

## Decision
`token_cancellation` holds one row per customer cancellation and is deleted with its token. `cancellation_log` holds account, token and time, with no foreign key. Both are written in the same transaction as the token's new state. The token object has no link to them.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Columns on the token table | 0 | A note slips into any answer that returns the whole token | Easy to leak, and a log is still needed |
| One table for both, not deleted with the token | 0 | The app must remember to empty the note when a token is deleted | The database does this reliably with two tables |
| Write "who saved" only to the app's log files | 0 | No installation keeps logs for a set time today | Can't promise one year |

## Consequences
- Good: a note can't travel with token data. A row in the table is exactly what gets counted.
- Good: an old version of the app keeps working.
- Bad: two more tables, and counting needs a join with tokens.
- Bad: log rows are never deleted.
