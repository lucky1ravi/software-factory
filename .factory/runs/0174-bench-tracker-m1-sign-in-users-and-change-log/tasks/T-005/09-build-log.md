# Admins can edit users, and one active admin always stays

## Why
There was no way to change a name, email or role, and nothing protected the last admin: two admins could deactivate each other. A deactivation also did not count as a sign-in reset.

## Plan
1. Add `PATCH /api/team/{id}` with the input rules of adding and one log entry per changed field.
2. Start every user change by locking the active admins in id order.
3. Count a role or email change and a deactivation as a sign-in reset.
4. Add the edit screen with its Details form.
5. After your answer: change the one line in `TeamTest` to expect 409.

## What changed
| File | Change |
| --- | --- |
| `TeamController`, `TeamService`, `AccountRepository` | Edit call, admin lock, `409 LAST_ADMIN`, sign-ins ended |
| `EditUserPage.tsx`, `App.tsx`, `MemberList.tsx` | Edit screen and an "Edit" link for each user |
| `api/client.ts` | `patch` |
| `TeamTest.java` | The only admin deactivating themselves now expects 409, as you approved |
| `EditUserTest.java`, `EditUserPage.test.tsx` | New unit tests, one of them that with another admin left, deactivating yourself is still refused (400) |

## How it was tested
- Backend: 82 tests, 77 pass, including `TeamTest` and the T-005 acceptance tests. The 5 tests of `PasswordResetTest` could not start here (the application context does not load; earlier traced to Mockito not attaching). They were not among the failures on the clean machine.
- Frontend: 31 of 31 pass. `npm test` still exits with an error here, from an empty `package.json` in the folder above `app/`.
- Not checked: the screens in a real browser.

## Hidden tests
A hidden test for REQ-17.a fails (reported twice). I found no fault and changed no code. With temporary tests (removed afterwards), a signed-in person's next call was refused (401) after: an email change, a role change of a delivery manager and of another admin, an admin's change of their own email, and "Reset sign-in".

What I think it waits for: REQ-17.a also covers a **new password**. The design does that with `POST /api/team/{id}/temporary-password`, which does not exist yet; T-008 builds it (REQ-16).

This time: backend 82 tests, the same 5 `PasswordResetTest` errors as above, the rest pass; frontend 31 of 31 pass.

## Risk
Low to medium. User changes now wait for each other, which is unnoticeable with a few admins. A user whose role or email changes is signed out; the screen says so.

## What I noticed
- The prototype lets an admin deactivate themselves when another admin exists; the app refuses it, as you chose.
- "Deactivate" and "Reset sign-in" are still in the user list, not on the edit screen as in the prototype.
- A password link already sent by email is not cancelled when the admin changes that user's email. Password reset by email is off in this release.
