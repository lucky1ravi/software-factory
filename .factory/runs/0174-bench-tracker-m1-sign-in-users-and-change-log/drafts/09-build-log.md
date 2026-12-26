# Temporary password and authenticator reset are now two separate actions

**Not finished:** one app test still looks for the removed "Reset sign-in" button. It waits for an answer.

## Why
The one "reset sign-in" call changed the password, removed the authenticator and ended a running lock all at once. REQ-4, REQ-7 and REQ-16 need two actions that leave the lock alone.

## Plan
1. Replace `reset-sign-in` with `temporary-password` and `reset-authenticator`.
2. Neither touches the wrong-try count or a lock; both end the user's sign-ins.
3. Add both panels to the edit page, as in the prototype.
4. Move the app's own tests of the old call to the new ones.

## What changed
| File | Change |
| --- | --- |
| `TeamController`, `TeamService`, `AccountRepository` | The two new calls. Own account: 409 `OWN_ACCOUNT`. No authenticator: 204, no entry. The user list says who has one |
| `TemporaryPassword.tsx`, `ResetAuthenticator.tsx`, `EditUserPage.tsx` | Two new panels; the reset asks first |
| `ResetSignIn.tsx`, `MemberList.tsx` | Old button removed |
| `TeamTest`, `CompanySeparationTest` | **Existing tests changed** (both are in the task's files): they use the new calls. Refusing your own account is now 409, not 400. A temporary password no longer removes the authenticator |

## How it was tested
- All acceptance tests of the backend and frontend pass, as do `TeamTest` and `CompanySeparationTest`.
- New unit tests: `AccountHelp.test.tsx`, and two in `TeamTest` (nothing to reset; a reset keeps the password). The frontend build succeeds.
- Frontend, all tests: 38 pass, 1 fails (`App.test.tsx`, "shows the sign-in page on a button that only opens something"). It waits for the button the design removed. The change asked for (open "Edit Ben Ito", click "Reset authenticator"; test member with an authenticator; a stand-in for `showModal`) passed all 8 tests of that file in a temporary copy, since deleted.
- Backend, all tests: 111 pass. The 5 in `PasswordResetTest` can't start here (Mockito can't attach in this closed box), with or without my change.
- npm ends with an error here even when tests pass, because of an empty `package.json` in the run's folder, outside the app.
- Not checked: the 360 px layout and the dialog in a real browser.

## Risk
Low for the server. The confirm dialog uses the browser's own `<dialog>`, which only a real browser shows properly.

## What I noticed
- A temporary password does not cancel a password link already sent by email. That feature is off.
- The user list still has a "Deactivate" button, and the edit page has none, unlike the prototype.
