# T-004: the change log shows old and new values, 50 entries per page

## Why
The starter's history held only "who did what", listed sign-ins among the changes, and had no pages or record of account locks.

## Plan
1. `History`: one entry per changed field, with who, record, old and new value; pages of 50.
2. Every change calls it in its own transaction; sign-ins go to the program log.
3. New change log screen; adjust `TeamTest`; add unit tests.

## What changed
| File | Change |
| --- | --- |
| `History`, `HistoryController` | New entry form; unchanged values add nothing; `GET /api/history?page=` returns `entries`, `total`, `pages` |
| `Account`, `Role` | How a user is named in the log: "Name (email)" as who, name as record |
| `TeamService` | Entries for added, deactivated and sign-in reset; the row is locked before old values are read |
| `SignInService`, `PasswordReset`, `CompanySignIn` | Entries for password replaced, authenticator set up and account locked (System). Sign-ins, recovery codes used and password links asked for go to the program log with the user's id only |
| `HistoryPage.tsx`, `types.ts` | "Change log" table (cards on phones), local time, "—" for empty values, pages, message when loading fails |
| `TeamTest` | Expects the new entries |

## How it was tested
- All backend tests: 71 run, none failed, including `Req27UnchangedLogTest` (REQ-27.b).
- All frontend tests: 28 passed. The frontend build with type check passed.
- In this sandbox Mockito couldn't attach itself, so five `PasswordResetTest` cases failed at first. All passed with `JDK_JAVA_OPTIONS=-javaagent:<mockito-core jar>`; no file was changed for that.
- New: `HistoryTest` (pages, unchanged value, two admins with one name, second deactivation, one lock entry) and `HistoryPage.test.tsx` (local time, "—", paging, loading failure).
- Not checked: the screen in a real browser (REQ-22.b, 22.c, 27.a are checked by a person).

## Risk
Low to medium. `GET /api/history` now answers with an object instead of a list; the app's screen is changed to match. If a log entry can't be written, the change is undone, including the counting of the fifth wrong password.

## What I noticed
Left for their own tasks:
- "Reset sign-in" still clears a running lock (T-008).
- Deactivating doesn't yet add to `sign_in_resets` (T-005).
- Filters, the "no entries match" message and the CSV are not built yet (T-006).
