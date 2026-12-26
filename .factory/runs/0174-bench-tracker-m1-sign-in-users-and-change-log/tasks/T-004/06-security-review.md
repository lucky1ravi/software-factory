# Security review: T-004, change log with old and new values

## In short
The change is safe to take in: I found no High or Medium hole. Only admins can read the log, no call changes or deletes an entry, and no password, hash, key or code reaches an entry or the new program log lines. One older gap remains, in which an admin's reset ends a lock without a log entry; a later task is due to close it. I read the code and ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/Account.java` | Builds the name of who made a change (name and email) and of the changed record | None: values come from the stored user |
| `backend/src/main/java/com/wissen/product/account/Role.java` | Readable role names for the log | None: fixed texts |
| `backend/src/main/java/com/wissen/product/account/TeamService.java` | Writes entries for add, reset and deactivate, and locks the user's row first | 1 |
| `backend/src/main/java/com/wissen/product/auth/CompanySignIn.java` | A sign-in goes to the program log, not the change log | None: only the account id is logged |
| `backend/src/main/java/com/wissen/product/auth/PasswordReset.java` | A replaced password gets an entry; a request for a link goes to the program log | None: no token, email or password is logged |
| `backend/src/main/java/com/wissen/product/auth/SignInService.java` | Entries for password, authenticator and lock; sign-ins and recovery codes used go to the program log | None: same transaction as the change, ids only in the log |
| `backend/src/main/java/com/wissen/product/history/History.java` | New entry form and pages of 50 | None: values are query parameters, and the database keeps companies apart |
| `backend/src/main/java/com/wissen/product/history/HistoryController.java` | `GET /api/history` takes a page number | None: admin only in `SecurityConfig`, a page below 1 is refused |
| `frontend/src/api/types.ts` | Types only | None: nothing runs |
| `frontend/src/features/history/HistoryPage.tsx` | Shows entries in a table with pages | None: all text is shown as text, and the route is for admins |

## Threats

### 1. Low: An admin's reset ends a running lock, and the log doesn't show it
- Where: `backend/src/main/java/com/wissen/product/account/TeamService.java`
- Line: `accounts.resetSignIn(user, hash);`
- Kind: Deny an action
- How: An admin resets the sign-in of a locked user. The starter's query also sets the count and the lock to empty, against the rule that nobody unlocks early. The log shows the new password, but still reads as if the account stayed locked. This is old, and this change doesn't make the unlock worse.
- Fix: None in this task. T-008 replaces this call, and its two new calls must leave the count and the lock as they are.
- Test: Given a locked account, when an admin sets a temporary password, then the lock stays until its time ends.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change: the design asks for no fix now |
| 2 | Not part of this change: a rule that a person decided, with no fix now |
| 3 | `return new History.Who(id, name + " (" + email + ")");` in `Account.java`, and `name.equalsIgnoreCase("System")` refused in `TeamService.add`. Editing a name comes in T-005, which must refuse "System" too |
| 4 | Not part of this change: setup is T-009 |
| 5 | `Totp.accept(secret, code, clock.instant(), account.secondFactorLastStep())`, read under the row lock in `SignInService.checkCode`; this change keeps it |

## Handled well
- The app's database login may only read and add history rows (`V1__base.sql`), and a trigger also refuses updates and deletes.
- Each entry is written in the same transaction as its change, so a change that can't be logged is undone.
- The user's row is locked before the old value is read in reset and deactivate.
- A lock is logged once, as System; tries during a lock and unknown emails add nothing, so a stranger can't flood the log with them.
