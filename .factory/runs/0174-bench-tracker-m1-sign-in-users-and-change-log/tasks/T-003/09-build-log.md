# A recovery code signs you in, and an ended sign-in is explained

## Why
Came back with two faults:
- REQ-3.b: after a recovery code the app demanded a new authenticator before letting the person in, so someone without their phone and a second device was shut out. I had kept the starter's flow.
- The approved "Sign-in ended" message was missing.

The rest of T-003 (one refusal message, counting under a row lock, PBKDF2, 12 to 128 characters, sign-out and 401 empty stored data) is unchanged from the first hand-over.

## Plan
1. Tests first: recovery code signs in; the ended message shows, but not after sign-out.
2. A right recovery code zeroes the count and opens the session.
3. The app remembers that the server ended the sign-in and tells the sign-in page.

## What changed
| File | Change |
| --- | --- |
| `auth/SignInController.java`, `SignInService.java` | `/recovery` signs in; the authenticator and the other codes stay |
| `account/AccountRepository.java` | `clearFailures` |
| `features/signin/RecoveryStep.tsx`, `SignInPage.tsx` | Signs in after a code; shows the two "sign-in ended" texts |
| `App.tsx` | Marks a sign-in ended by a 401, not by sign-out |

## How it was tested
- The new and updated tests failed before the change (2 back-end, 2 front-end).
- Front end: 20 of 20 pass. TypeScript check: no errors.
- Back end: 66 run, 61 pass, 5 errors, all in `PasswordResetTest`, whose setup does not load in the closed box (the same 5 as last time; the control program's earlier run passed all tests). **Not checked here.**
- Updated: `SignInTest.aRecoveryCodeWorksOnceAndSignsIn` and the recovery test in `SignInPage.test.tsx`, which expected the old flow. New: `SignInTest.aSignInWithARecoveryCodeStartsTheCountAgain`, `App.test.tsx`.
- Not run: the browser test.

## Risk
- Someone whose phone is really lost now uses up one code per sign-in, until an admin resets their sign-in.
- The ended message appears only while the app is open. After a reload the plain sign-in page shows.
- From before: old BCrypt hashes in a local database no longer work; the password limits (4 at once, 50 waiting) await the load test; a person checks REQ-5.b.

## What I noticed
- If the account changes in the middle of a sign-in, "Sign in with your password again" shows, but a reload returns to the same step for up to 10 minutes.
- The sign-in screens' labels differ from the prototype ("I don't have my phone" for "Use a recovery code instead").
- The "account locked" log entry, and moving sign-in lines out of the change log, belong to T-004.
