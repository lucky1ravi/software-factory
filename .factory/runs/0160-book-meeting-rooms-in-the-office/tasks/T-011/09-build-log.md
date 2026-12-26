# The office manager can set a new password for someone (T-011, REQ-4)

## Why
Someone who forgot their password had no way back in. `POST /api/people/{id}/password` and its button did not exist, so `NewPasswordTest` got 404.

## Plan
1. Add one database update: new hash, password version up, lock and wrong tries cleared, active accounts only.
2. Add the manager's call with the existing password rules, refusals and one log line.
3. Add "Set password" and its dialog on People, as in the prototype.
4. Add own tests for the lock, the switched-off account and the dialog.

## What changed
| File | Change |
| --- | --- |
| `account/AccountRepository.java` | `setPassword`, a single update |
| `account/PeopleController.java` | The new call: 400 for a bad length, 409 for a switched-off account, 404 for no account |
| `people/setPassword.tsx` (new) | The dialog and its call |
| `people/PeoplePage.tsx` | "Set password" on each active account, also the manager's own, and the "saved" message |
| `components/Button.tsx` | A "plain" look, for the new button |
| `PeopleControllerTest.java`, `PeoplePage.test.tsx` | One test each |

The older sessions end through the existing `ActiveAccountFilter`, which compares the password version on each call. Only the manager reaches `/api/people/**`.

## How it was tested
- All backend tests (`mvn test`, with `NewPasswordTest`): passed, exit 0.
- Frontend: 28 of 28 passed, and `tsc --noEmit` is clean. `npm test` still exited 1 here: it also printed `Invalid package config …/work/package.json` and "Cannot find dependency 'jsdom'". That file is in the start folder, outside the app, and is probably a placeholder of the closed box. Check the result on the other machine.
- New: `aNewPasswordEndsALockAndASwitchedOffAccountGetsNone`, and "says why a new password is refused, and then saves it".
- Not checked: the screen in a real browser.

## Risk
Low. A manager who sets their own password is sent to the sign-in page at once, so they don't see the "saved" message. The dialog says beforehand that they will be signed out.

## What I noticed
Nothing.
