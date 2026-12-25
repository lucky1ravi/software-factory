# Test plan: A double tap on Delete must not delete the task

## What must be true
### REQ-1: The second press of a double tap or double click never deletes
- REQ-1.a: Given the question that a press on "Delete" just opened, when "Delete task" gets the second click of a double click (the browser counts it as 2) 150 ms later, then both tasks stay saved and the question stays open.
- REQ-1.b: Given the same, when a second tap that the browser counts as a single one (as a phone may) lands on "Delete task" 300 ms or less after the question opened, then nothing is deleted and the question stays open.

### REQ-2: A press on purpose still deletes
- REQ-2.a: Given a double tap that left the question open, when the person presses "Delete task" 1.5 seconds later, then that task is deleted and the other stays.
- REQ-2.b: Given the question, when the person presses "Delete task" once, 1.5 seconds after it opened, then that task is deleted.

### REQ-4: Deleting stays as it was
- REQ-4.a: Given the question, read for 2 seconds, when the person presses "Delete task", then the task is gone from every view, also after a reload.
- REQ-4.b: Given the question, when the person presses "Cancel", then the task stays saved and listed.

### REQ-14: The keyboard still works
- REQ-14.a: Given an empty list, when a person adds, changes, marks, filters and deletes a task by keyboard only, reading the delete question for 2 seconds, then each step works.
- REQ-14.b: Given the delete question opened by keyboard, when the person cancels it, then the keyboard is still on that task.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `req-17-double-tap.test.tsx: [REQ-1.a] the second click of a double click does not delete the task` | fails: the task is deleted |
| REQ-1.b | `req-17-double-tap.test.tsx: [REQ-1.b] a second tap that the phone counts as a single one does not delete the task` | fails: the task is deleted |
| REQ-2.a | `req-18-delete-on-purpose.test.tsx: [REQ-2.a] after a double tap, a press on purpose still deletes the task` | fails: the double tap has already deleted it and closed the question |
| REQ-2.b | `req-18-delete-on-purpose.test.tsx: [REQ-2.b] one press on Delete task, after reading the question, deletes the task` | passes: this must stay |
| REQ-4.a | `req-04-delete.test.tsx: [REQ-4.a] a confirmed delete removes the task from every view, also after a reload` | passes: this must stay |
| REQ-4.b | `req-04-delete.test.tsx: [REQ-4.b] a cancelled delete leaves the task unchanged` | passes: this must stay |
| REQ-14.a | `req-14-keyboard.test.tsx: [REQ-14.a] add, change, mark, filter and delete can all be done by keyboard` | passes: this must stay |
| REQ-14.b | `req-14-keyboard.test.tsx: [REQ-14.b] after cancelling the delete question, the keyboard is still on that task` | passes: this must stay |

## Not tested
- Where the second tap lands on a 360 px screen: the tests have no layout, so they press "Delete task" directly. A person has to double tap it on a real phone.
- How a real phone or browser counts a double tap: not checked here. This is why REQ-1.b does not rely on the count, so a fix that only looks at the count does not pass. A person checks it on a phone.
- For the Builder, not a check: a fix that ignores early presses breaks the existing unit test `features/tasks/tasks.test.tsx` "deleting a task already deleted in another tab gives no message", which presses "Delete task" at once. Open its question with `page.askAndRead` instead of `page.askDelete`.
