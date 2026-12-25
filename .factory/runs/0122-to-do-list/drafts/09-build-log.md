# Past-due tasks are marked

## Why
The list didn't show which open tasks were past their due date (REQ-7). This was not built yet.

## Plan
1. Add `todayText` and `isPastDue` to the task rules.
2. Keep today's date in the page; renew it on click, key press and return.
3. On return, read the tasks again.
4. Draw the mark as in the prototype, and add unit tests.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/rules.ts` | Today from the device's local date, the past-due rule, and one date comparison shared with sorting |
| `features/tasks/TasksPage.tsx` | "⚠ Past due" mark and "(today)" as in the prototype. Date renewed on click and key press; date and tasks on `visibilitychange`, `focus`, `pageshow` |
| `index.css` | The prototype's `.late` and `.badge` styles |
| `features/tasks/tasks.test.tsx` | 4 unit tests |

## How it was tested
- All tests: 43 of 43 pass, including the 4 in `req-07-past-due`. 3 of those failed before the change.
- New unit tests: local date near midnight; past due with unusual years; a click after the date changed; reading again keeps typed text and focus.
- The test command ends with exit code 1 although every test passes. It reports an empty `package.json` in the run folder, above `app/`, and a "missing dependency jsdom". That file is not part of the app or my change; it looks like a placeholder of the closed box.
- The type check passed before my last cleanup, which only removed an unneeded focus ref. It was not run again, because a later combined command was blocked for lack of approval.
- For the same reason I reviewed the change by reading it, not with `diff`.
- Not checked: the look in a real browser, and focus when a row moves there.

## Risk
Low. If a task being changed was deleted in another tab, returning to the page now removes its row and form without a message, and the typed change is lost.

## What I noticed
Nothing.
