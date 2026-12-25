# Security review: Mark a task done or not done (T-002)

## In short
The change is safe: I found no security threat in it. Titles are shown only as plain text, the new write checks the saved tasks inside the same transaction, and nothing is sent or logged.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/TasksPage.tsx` | A round button per task. The title now also appears in the button's label and in the failure message | None: React puts it in as text, so it can't run as code |
| `frontend/src/features/tasks/store.ts` | A new write, `setDone`, and a shared way to make and refuse changes | None: all tasks are checked before the write, and a deleted task isn't written again |
| `frontend/src/index.css` | Layout and look of the button and of done tasks | None: style only, nothing loaded from elsewhere |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- `setDone` reads the task and writes it in one transaction, and writes the wanted state instead of flipping it.
- A task deleted in another tab is refused, so `put` can't bring it back.
- One unreadable task stops the write before anything is changed.
- The list changes only after the transaction is complete.
- Titles reach the page only as React text and attributes.
