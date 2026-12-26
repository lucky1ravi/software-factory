# Sign-in, lock and sign-out now work as required

## Why
- Refused sign-ins showed the old message.
- Wrong tries were counted from data read before the password calculation, so tries arriving together could be lost.
- A recovery code set the count to zero before the sign-in was complete.
- BCrypt limited passwords to 72 bytes.
- A sign-in that had ended showed an error instead of the sign-in page.

## Plan
1. `PasswordWork`: at most 4 password calculations at once, else BUSY.
2. `SignInService`: calculate first, then decide in a short transaction with the user's row locked.
3. PBKDF2, and 12 to 128 characters.
4. Screen: a 401 or sign-out drops stored data and shows the sign-in page.

## What changed
| File | Change |
| --- | --- |
| `auth/PasswordWork.java` (new) | 4 at once, 50 waiting at most 2 s, else 503 `BUSY`, not counted |
| `auth/SignInService.java` | One message (`SIGN_IN_FAILED`); count and lock under the row lock; a failed try stays committed; the code's time step is checked under the lock |
| `auth/SignInController.java` | A half-finished sign-in ends if the password, `sign_in_resets`, active state or authenticator changed; password fields take 128 characters |
| `account/AccountRepository.java` | `lockById`; unused `clearFailures` removed |
| `account/PasswordRules.java`, `config/SecurityConfig.java` | 12 to 128 characters; PBKDF2 |
| `account/TeamService.java`, `auth/PasswordReset.java` | Hash through `PasswordWork` |
| `frontend/src/App.tsx`, `api/client.ts` | Any 401 outside the sign-in steps, and sign-out, empty stored data |

As the design says, a wrong code **while setting up** the authenticator now gets 400 and no longer counts towards the lock: the key is on that screen.

## How it was tested
- Before the change, the tests for REQ-1.b, 1.c and 6.a failed.
- Full back-end run: all pass, acceptance and hidden-folder tests included, except the 5 in `PasswordResetTest`. Mockito could not attach to Java in the closed box, also with `-Djdk.attach.allowAttachSelf=true`. **They are not checked here**, and they cover `PasswordReset`, which I changed.
- All front-end tests: 18 of 18 pass.
- **Not run:** the TypeScript type check (the command was refused here) and the browser test. The line-by-line `diff` review was also not done.
- New tests: `PasswordWorkTest`; in `SignInTest`: tries at the same moment all count, a correct password alone keeps the count, two 128-character passwords are told apart, a changed account ends a half-finished sign-in. The existing first-sign-in test covers that a code can't be used twice.

## Risk
- A database that already holds BCrypt hashes (a developer's local one) can no longer sign those users in; start it empty. The design says no real data exists yet.
- 4 places and 50 waiting are untested under load (kept for the load test before release).
- A person checks REQ-5.b (Back after sign-out).

## What I noticed
- The "account locked" log entry, and moving sign-in lines out of the change log, belong to T-004 and are not done.
- `SignInPage.test.tsx` still mocks the old message; it passes, as the screen shows what the server sends.
