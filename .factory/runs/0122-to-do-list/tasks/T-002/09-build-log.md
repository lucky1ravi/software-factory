# A task can be marked done, and open again (T-002)

## Why
The list only showed tasks. It had no way to mark one, and the store could only read and add.

## Plan
1. Add `setDone` to the task store, in one transaction on the saved task.
2. Give each row the prototype's round button, the "Done" word and the struck-through title.
3. Say when a mark can't be saved, and test that.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/store.ts` | `setDone` writes the wanted state and leaves title and date alone. A task that is gone is not written |
| `features/tasks/TasksPage.tsx` | Round "Mark done" / "Mark not done" button. A failed mark shows a message and reads the list again |
| `index.css` | The prototype's row, button and done styles |
| `features/tasks/tasks.test.tsx` | Three unit tests |

## How it was tested
- `req-01-add` and `req-02-done` failed before the change in 3 of 6 tests.
- All tests of the app (`npm --prefix frontend test`) now pass: 20 of 20.
- Added: "setDone writes the wanted state…", "a task deleted in another tab is not written again…" and "when a mark can't be saved…".
- **Not checked:** the build with its type check. The command needed an approval that nobody could give in this session. The look in a real browser is not checked either.

## Risk
Low: adding goes through the same transaction code as before, and its tests pass. A type error would show when the pipeline builds.

## What I noticed
- The prototype adds "(today)" after a date that is today. The page doesn't, and no task in `08-tasks.yaml` names it. T-004, which brings in today's date, is the natural place.
