# Security review: the two tables for cancellations (T-001)

## In short
The change is safe: it adds two tables and two empty repositories, and no call, job or page reads or writes them yet. The token object has no link to either table, so a reason or note can't slip into today's token answers or live updates.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/smartqueue/model/CancellationLog.java` | A new table with the account, the token and the time, and no text from the customer | None: nothing writes or reads it yet |
| `backend/src/main/java/com/smartqueue/model/TokenCancellation.java` | A new table for the reason and note, deleted by the database with its token | None: nothing writes or reads it yet, and no token object links to it |
| `backend/src/main/java/com/smartqueue/repo/CancellationLogRepository.java` | A new repository inside the app | None: no call uses it |
| `backend/src/main/java/com/smartqueue/repo/TokenCancellationRepository.java` | A new repository inside the app | None: no call uses it |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (accepted as it is, and the counts come in T-002) |
| 2 | Not part of this change (accepted as it is, and cancelling with a reason comes in T-002) |
| 3 | Not part of this change (deleting waits for an agreed date) |
| 4 | Not part of this change (a going-live condition for the installation notes in `docs/`) |

## Handled well
- `QueueToken` has no link back to `TokenCancellation`, so a note can't travel with token data.
- Neither new class builds a text form of its fields, so a logged object doesn't show the note.
- `cancellation_log` holds no reason or note, and has no foreign key that could delete its rows with a token.
- `token_id` is the primary key of `token_cancellation` and unique in `cancellation_log`, so one token can't get two rows.
