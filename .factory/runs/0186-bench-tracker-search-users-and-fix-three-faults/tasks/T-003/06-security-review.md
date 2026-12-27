# Security review: code before the new password (T-003)

## In short
The new order holds for requests sent one after another: with an authenticator, `/new-password` is refused until a code is accepted, and lock, deactivation and account changes are still checked. One hole is left: two second-factor requests sent at the same moment can sign a person in without replacing the temporary password. This comes from reading the code; I did not run it.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/auth/SignInController.java` | The order of the sign-in steps, when a session opens, and what the half-finished sign-in remembers | 1 |
| `backend/src/main/java/com/wissen/product/auth/SignInService.java` | A locked account can't save the new password; "Signed in" is logged only when a session opens | None: the lock is checked with the user's row locked |
| `backend/src/main/java/com/wissen/product/auth/CompanySignIn.java` | Says that no new password is due after the company's login | None: same behaviour as before |
| `frontend/src/api/types.ts` | The answer may carry a next step | None: only a type |
| `frontend/src/features/signin/NewPasswordStep.tsx` | Passes on that saving the password signed the person in | None: the server decides |
| `frontend/src/features/signin/SignInPage.tsx` | Follows the server's next step | None: the server enforces every step |

## Threats

### 1. Medium: Two requests at once skip the new password
- Where: `backend/src/main/java/com/wissen/product/auth/SignInController.java`
- Line: `return new SignedIn(List.of(), passwordStepOrOpen(account, pending, request, response));`
- Kind: Gain rights
- How: Someone with the temporary password and two second factors (two unused recovery codes, or one and the authenticator) sends `/recovery` twice, or `/code` and `/recovery`, at the same moment in one session. Both pass the check for the code step. The first to finish stores "new password step, no new password due". The second `/recovery` reads the pending sign-in only after using its code, sees that nothing is due, and opens a full session. The temporary password, which the admin knows, stays in use, against REQ-7 and the task's rule that a code alone opens no session.
- Fix: `waiting` hands back the very `Pending` it checked together with the account, and `/code` and `/recovery` pass that one to `passwordStepOrOpen` without reading the session again. Moving the read above `useRecoveryCode` alone would leave a small gap.
- Test: Given a temporary password, an authenticator and two unused recovery codes, when both codes are sent to `/recovery` at once in one session (hold the user's row locked until both requests wait for it), then neither opens a session, `/api/me` answers 401 and the password must still be changed.

## Agreed fixes
None

## Handled well
- `/new-password` is allowed only for the step the server stored, so the temporary password alone can't reach it when there is an authenticator.
- The lock is checked inside the transaction that saves the new password, with the user's row locked.
- The account's password, reset count, authenticator and active state are compared again at every step, so an admin's change or deactivation ends the half-finished sign-in.
- The session gets a new number when it is opened, and the password step starts a fresh one.
