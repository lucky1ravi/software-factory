# Deactivate asks first, and long names and emails wrap

## Why
Deactivate in the user list acted at once, because the button sent the call directly. Some texts with a name in them (the Edit and Deactivate actions, two messages on Edit user) could not break a long word, so they could make a phone page scroll sideways.

## Plan
1. Add a confirmation dialog for Deactivate, as in the prototype.
2. Let names and emails wrap where they didn't yet; keep the change log filters within the screen.
3. Confirm in the existing list test, add a long user to the screen tour, run all tests.

## What changed
| File | Change |
| --- | --- |
| `team/ConfirmDeactivate.tsx` (new) | Asks before deactivating. Sends once. If saving fails, it stays open and says "Could not save." Offline it fails at once. |
| `team/MemberList.tsx` | Deactivate opens the dialog; the row actions wrap. |
| `team/EditUserPage.tsx`, `team/Reactivate.tsx` | Messages with a name wrap. |
| `history/LogFilters.tsx` | One column that can't grow past a phone screen. |
| `team/TeamPage.test.tsx` | Confirms before expecting the deactivation. |
| `e2e/tour-data.mjs` | One invented user with a 100-character name and a 254-character email. |

## How it was tested
- Screen tests: 63 of 63 pass, including `confirm-req9` and `long-name-req6`. Type check and build pass.
- Server tests: 138 of 145 pass. The other 7 (`ParallelSecondFactorTest`, `PasswordResetTest`) can't start here: Mockito can't attach itself inside this box. No server code is changed by this task.
- **Not checked: the layout.** The browser can't start in this box, so nothing was seen at 360 px (REQ-5, REQ-6). The screen tour was not run either.

## Risk
Layout is the open risk: the check at 360 px in `before_release` is needed. Look also at the user list on a computer with the long user in it: the other columns get narrow, and short words there should still be readable.

## What I noticed
Nothing.
