# Admins can edit users, and one active admin always stays

## Why
There was no way to change a name, email or role, and nothing protected the last admin: two admins could deactivate each other. A deactivation also did not count as a sign-in reset.

## Plan
1. Add `PATCH /api/team/{id}` with the input rules of adding and one log entry per changed field.
2. Start every user change by locking the active admins in id order.
3. Count a role or email change and a deactivation as a sign-in reset.
4. Add the edit screen with its Details form.

## What changed
| File | Change |
| --- | --- |
| `TeamController`, `TeamService`, `AccountRepository` | Edit call, admin lock, `409 LAST_ADMIN`, sign-ins ended |
| `EditUserPage.tsx`, `App.tsx`, `MemberList.tsx` | Edit screen and an "Edit" link for each user |
| `api/client.ts` | `patch` |
| `EditUserTest.java`, `EditUserPage.test.tsx` | New unit tests |

## How it was tested
- Frontend: 31 of 31 tests pass, and the build with type check succeeds. `npm test` still exits with an error here, because the sandbox leaves an empty `package.json` in the folder above `app/`.
- Backend: 81 tests, with the T-005 acceptance tests and `EditUserTest` passing.
  - `TeamTest.aSwitchedOffPersonIsOutAtOnce` fails at line 128. It expects 400 when the only admin deactivates themselves; REQ-18 and the design want 409 `LAST_ADMIN`. It is left unchanged until you answer.
  - The 5 tests of `PasswordResetTest` cannot start here (Mockito can't attach to the Java process). They fail the same way without my change.
- Not checked: the screens in a real browser.

## Risk
Low to medium. User changes now wait for each other, which is unnoticeable with a few admins. A user whose role or email changes is signed out; the screen says so.

## What I noticed
- An admin still can't deactivate their own account, even when other admins exist (400, as before). The prototype shows that button; I kept the protection.
- "Deactivate" and "Reset sign-in" are still in the user list, not on the edit screen as in the prototype.
