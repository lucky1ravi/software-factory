# Failed saves and unreadable tasks now behave as the design says (T-007)

## Why
The task's acceptance tests (req-10, req-15) already passed before this change. Comparing the code with the design's table "What the page does when a call fails" showed gaps:
- A failed add did not read the saved list again.
- Damaged tasks were reported as "full or blocked" instead of "Change refused".
- After a failed read at opening, a change could still be written without a reload.
- The unreadable screen lacked "Your saved tasks can't be shown."
- The message for a task deleted in another tab had an extra sentence.

## Plan
1. Tell apart blocked, unreadable, deleted and other failures.
2. Handle a failed add like the other failed changes.
3. Keep a failed read at opening until a reload, and add the missing line.
4. Add unit tests for these cases.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/store.ts` | A damaged task fails as `Unreadable`; `isBlocked` recognises missing or refused storage |
| `features/tasks/TasksPage.tsx` | The messages and behaviour above |
| `features/tasks/tasks.test.tsx` | Four unit tests |

## How it was tested
`npm --prefix frontend test`: 81 of 81 pass (77 before, plus 4). The type check reports nothing. New tests: blocked storage at opening; unreadable at opening stays refused until a reload; a task damaged while the page is open; a failed add shows the list read again. Not checked: a real browser with full or blocked storage.

## Risk
Low. One behaviour to know: if reading fails once at opening, the page no longer tries again when the person returns to it. It needs a reload, as the design says. A later read that fails, after the list was shown, keeps the last list and is retried on return.

## What I noticed
Nothing.
