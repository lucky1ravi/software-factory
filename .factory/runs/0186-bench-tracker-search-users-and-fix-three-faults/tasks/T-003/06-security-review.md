# Security review: code before the new password (T-003), second look

## In short
The earlier hole, where two second-factor requests at once skipped the new password, is closed: `/code` and `/recovery` now decide the next step from the same pending sign-in that they checked. I found no new High or Medium threat. This comes from reading the code; I ran neither the app nor its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/auth/SignInController.java` | The order of the sign-in steps, when a session opens, and what the half-finished sign-in remembers | None: a new password that is due is kept from the checked sign-in, and `/new-password` needs the step the server stored |
| `backend/src/main/java/com/wissen/product/auth/SignInService.java` | A locked account can't save the new password; "Signed in" is logged only when a session opens | None: the lock is checked with the user's row locked |
| `backend/src/main/java/com/wissen/product/auth/CompanySignIn.java` | Says that no new password is due after the company's login | None: same behaviour as before |
| `frontend/src/api/types.ts` | The answer may carry a next step | None: only a type |
| `frontend/src/features/signin/NewPasswordStep.tsx` | Passes on that saving the password signed the person in | None: the server decides |
| `frontend/src/features/signin/SignInPage.tsx` | Follows the server's next step | None: the server enforces every step |

## Threats
None

## Agreed fixes
None

## Handled well
- `/code` and `/recovery` use the pending sign-in returned by `waiting` and don't read it from the session again. Keep that.
- With an authenticator, `/new-password` is reachable only after a code or recovery code, so the temporary password alone can't change the password.
- The lock is checked inside the transaction that saves the new password, with the user's row locked.
- The password, reset count, authenticator and active state are compared again at each step, so an admin's change or deactivation ends the half-finished sign-in.
- The session gets a new number when it is opened.
