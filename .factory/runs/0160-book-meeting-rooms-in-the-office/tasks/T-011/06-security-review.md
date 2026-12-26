# Security review: T-011, the manager sets a new password

## In short
The change is safe: only the office manager can reach the new call, a switched-off account gets no password, old sessions end, and neither the password nor its hash is logged or returned. There are two Low points and nothing has to change. This review read the code; no tests or app were run.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/AccountRepository.java` | A new write that saves a password hash, raises the password version and ends a lock, only for an account that isn't switched off | None: fixed query with parameters, one account by its number |
| `backend/src/main/java/com/wissen/product/account/PeopleController.java` | A new call, `POST /api/people/{id}/password` | 1 |
| `frontend/src/components/Button.tsx` | Nothing, only a new look for a button | None: layout only |
| `frontend/src/features/people/PeoplePage.tsx` | A "Set password" button for each active account, also the manager's own, and the result message | None: names and messages are shown as plain text |
| `frontend/src/features/people/setPassword.tsx` | A new dialog that sends the new password | 2 |

## Threats

### 1. Low: An open manager screen is enough to take over the manager account
- Where: `backend/src/main/java/com/wissen/product/account/PeopleController.java`
- Line: `boolean saved = accounts.setPassword(id, passwords.encode(wanted.password()));`
- Kind: Fake identity
- How: Someone who finds the manager's laptop unlocked and signed in sets a new password on the manager's own account without knowing the old one. The manager is locked out, and the app has no screen that gives the account back.
- Fix: Nothing now, as the data is made up and the design lets the manager set their own password. Before real use, the person who approves should decide whether changing one's own password asks for the old one.
- Test: Given such a rule is built, when the manager sets their own password with a wrong old one, then the old password still works.

### 2. Low: The new password can be read on the screen
- Where: `frontend/src/features/people/setPassword.tsx`
- Line: `<Field label="New password" name="password" autoComplete="off" />`
- Kind: See data
- How: A colleague who looks at the manager's screen, or watches a shared one, reads the password while it is typed and can sign in as that person. The "First password" field of "Add a person" does the same already.
- Fix: Nothing now, as the manager has to pass the password on. To hide it, give both fields `type="password"`.
- Test: Given the dialog is open, when the manager types a password, then the signs are hidden.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. The new call ends a lock, but only the manager can reach it |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |
| 5 | Not part of this change |
| 6 | For the new call: `log.info("Account {} was given a new password by account {}", id, manager.id())` in `PeopleController.java`, with the time added by the log format |

## Handled well
- `.requestMatchers("/api/people/**", "/api/rooms/**").hasRole("MANAGER")` covers the new call, and the token against forged calls applies to it.
- The password version goes up in the same statement that saves the hash, and `ActiveAccountFilter` compares it on every call, so older sessions end, also the manager's own.
- `AND switched_off_at IS NULL` is part of the write itself, so a switch-off at the same moment can't be bypassed.
- The password passes `PasswordRules.check` on the server and is stored only as a hash.
