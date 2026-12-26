# The next sign-in starts at home, and an ended sign-in shows on any click

## Why
Came back with two faults:
- REQ-1.a: the old screen's address stayed in the URL through sign-out, so the next person landed on it, a recruiter on "not allowed".
- REQ-6.a: the app only learned of an ended sign-in from a call that loaded or saved something. Home, "Add user" and similar clicks made none.

The rest of T-003 is unchanged from the earlier hand-overs: the lock and password rules, recovery code sign-in and the "Sign-in ended" message.

## Plan
1. Tests first for both faults.
2. Clear the address on sign-out, on an ended sign-in and on signing in.
3. Ask `/api/me` on each screen change and each button click.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/App.tsx` | Leads back to "/" at the three points above; signing in also covers a reload on an old address |
| `frontend/src/components/Layout.tsx` | Asks who is there on each screen change (also Back), and on buttons that may only open something |
| `frontend/src/App.test.tsx` | 6 new tests |

## How it was tested
- The 6 new tests failed on the old code: next person after sign-out, after an ended sign-in and after a reload; Home as admin and as recruiter; "Reset sign-in" opening its form.
- Front end: 26 of 26 pass. Type check and build succeed.
- Back end (not changed this time): 66 run, 61 pass, 5 errors, all in `PasswordResetTest`, whose test context does not load in the closed box (a Mockito plugin). **Not checked here.**
- Not run: the browser test.

## Risk
- One small extra request per screen change and button click. It counts as use, so the 30 minutes start again, as any action should.
- After 30 idle minutes, typing alone shows nothing until the next click or send.
- Offline, the extra request fails quietly and the screen stays; the next load or save says so.
- From before: someone whose phone is lost uses one recovery code per sign-in until reset; the ended message is gone after a reload; old BCrypt hashes in a local database no longer work; the password limits await the load test; a person checks REQ-5.b.

## What I noticed
- If another person signs in on a second tab, this tab can show their name with the first person's cached lists until they reload.
- A change to the account in the middle of a sign-in shows "Sign in with your password again", but a reload returns to the same step for up to 10 minutes.
- Sign-in screen labels differ from the prototype ("I don't have my phone" for "Use a recovery code instead").
- The "account locked" log entry, and moving sign-in lines out of the change log, belong to T-004.
