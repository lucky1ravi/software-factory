# The list can be shown as All, Open or Done, with a count of open tasks

## Why
T-005 (REQ-5, REQ-6): the page always showed every task and no count.

## Plan
1. Add the three views and the filter rule to the task rules.
2. Show the view buttons, the "no tasks" text and the open count, as in the prototype.
3. Copy the prototype's styles for them.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/rules.ts` | `VIEWS` and `inView` |
| `features/tasks/TasksPage.tsx` | View buttons (the page starts on All, the chosen one has `aria-current`), "There are no tasks to show.", and "N open", counted from the whole list. Choosing a view closes an open change form, as in the prototype |
| `index.css` | The prototype's `.count`, `.filters` and `.none` styles |
| `features/tasks/tasks.test.tsx` | Three unit tests |

Two choices of my own:
- Until the saved tasks have been read, the page shows no count and no "no tasks" text. Otherwise unreadable tasks would look like "0 open".
- A task being changed stays listed if another tab marks it done, so the typed text is not lost.

## How it was tested
The T-005 tests (req-05, req-06) failed before the change because there were no view buttons or count. After it, all tests of the app pass (51 of 51), and the type check (`tsc --noEmit`) is clean. New unit tests: "the page starts on All, and shows which view is chosen", "tasks that can't be read give no count, and are not called none", "a task being changed stays in sight when another tab marks it done".

The look was not checked in a real browser, neither on a computer nor at 360 pixels.

**The hidden test for REQ-6.a that failed:** I looked again and found no fault, so the code is unchanged. A temporary test (removed afterwards) showed the right count in All, Open and Done with 0, 2, 3, 4, 5 and 750 open tasks, also after adding, marking, changing and reopening the page. I can't see the hidden test. My guess is that it needs something a later task builds, such as deleting a task (T-006). That guess is not confirmed.

## Risk
Low. Only what is shown changes; nothing about saving does.

## What I noticed
- In the Open or Done view, marking a task removes its row, and the keyboard's place is lost. T-008 covers this.
- When the tasks can't be read, the prototype also says "Your saved tasks can't be shown." That screen belongs to T-007.
