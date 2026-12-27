# The authenticator code now comes before the new password (T-003)

## Why
A user with a temporary password and an authenticator was asked for the new password first. The server picked the next step from "password is temporary" alone, without looking for an authenticator. So the password could be replaced without the second factor.

A security review then found that two second-factor requests sent at once could skip the new password: `/recovery` read the pending sign-in again after using the code.

## Plan
1. After a temporary password, send a user with an authenticator to the code step.
2. After a right code or recovery code, open only the new-password step, for 10 minutes.
3. Saving the password then signs in; refuse it if the account is locked.
4. Let the screens follow the server's next step, and add tests for what was not covered.
5. After the review: decide the next step from the sign-in that was checked.

## What changed
| File | Change |
| --- | --- |
| `auth/SignInController.java` | New order. The pending sign-in remembers that a new password is due. `/code` and `/recovery` also answer `next`. `/new-password` can sign in. `/code` and `/recovery` use the pending sign-in that was checked, without reading it again. |
| `auth/SignInService.java` | Saving the new password refuses a locked account. "Signed in" is logged only when a session opens. |
| `auth/CompanySignIn.java` | Says that no new password is due. |
| `api/types.ts`, `SignInPage.tsx`, `NewPasswordStep.tsx` | Follow `next`, or finish when there is none. |
| `SignInPage.test.tsx`, `LockAfterCodeTest.java`, `ParallelSecondFactorTest.java` | New unit tests. |

## How it was tested
- Before the change, 11 of the task's tests failed: the new password came before the code.
- Backend: all 142 tests pass. Here, Mockito had to be loaded with `JDK_JAVA_OPTIONS=-javaagent:…mockito-core-5.24.0.jar`. Without it, the 5 tests of `PasswordResetTest` can't start, also on the untouched code.
- Screens: all 56 tests pass, run from a copy of `frontend/`, because an empty placeholder `package.json` above the app stops Vitest here. The type check and build pass.
- `ParallelSecondFactorTest` changes the session while a code is being used, as a parallel request would. Its `/recovery` case failed before the fix. It does not send two real requests at once.
- New: `aLockedAccountCannotSaveTheNewPassword`, and two screen tests (recovery code, then new password; reload at that step).
- Company sign-in with a temporary password is covered by the existing `CompanySignInTest`.
- Not tested: the 10-minute limit (REQ-7.f). The code step sets a new 10-minute end, which the new-password step checks like every other step; a reviewer should confirm it.

## Risk
Low to medium, as this is sign-in. `/new-password` opens a session when the user has an authenticator. That is safe only while such a user reaches this step through a code, so a later change to the step order must keep that. A fault would show as a sign-in without a code.

## What I noticed
`code-map.md` still describes the old order. `/code-setup` still reads the pending sign-in a second time; it opens no session and keeps what it finds about the new password, so I left it.
