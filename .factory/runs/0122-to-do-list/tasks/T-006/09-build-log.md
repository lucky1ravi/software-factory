# A task can be deleted, after a question

## Why
This is task T-006. The page had no way to delete a task. The other checks of the task (kept after reload, two tabs, nothing sent, mouse) already held, apart from their delete steps.

## Plan
1. Add `remove` to the task store: delete one record in the same checked transaction as other changes.
2. Add the approved question (Cancel, Delete task; Escape cancels) and a Delete button on each row.
3. Take the dialog styles from the prototype, and add unit tests.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/store.ts` | `remove(id)`; a task already gone is no failure |
| `features/tasks/DeleteDialog.tsx` | New: the question. The keyboard starts on Cancel and Tab stays inside |
| `features/tasks/TasksPage.tsx` | Delete button, opening closes a change form, a failed delete is reported |
| `index.css` | Dialog styles from the prototype |
| `features/tasks/tasks.test.tsx` | Three tests |

## How it was tested
All tests (`npm --prefix frontend test`) and the type check (`tsc --noEmit`) pass. New: keyboard and Escape in the question; deleting a task already deleted elsewhere gives no message; a delete with full storage is reported and the task stays.

Not checked: a real browser, and touch use at 360 pixels without sideways scrolling (REQ-13.a; a person checks it on a phone).

## Risk
Low. A delete can't be undone, but it needs a second button press, and it removes one record by its id. After a confirmed delete the keyboard is not yet moved to a neighbouring task; that is part of T-008.

## What I noticed
Nothing.
