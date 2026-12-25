# Security review: Say when a change can't be saved or the tasks can't be read (T-007)

## In short
I found no security threat in this change. It adds messages and refuses changes when the saved tasks can't be read: titles are shown as plain text, nothing is logged or sent, and the task store still checks all tasks before it writes. I read the code but did not run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/TasksPage.tsx` | New messages that can contain a task's title, and no more adding after the tasks couldn't be read at opening | None: React shows the title as text, and only the person at this browser sees it |
| `frontend/src/features/tasks/store.ts` | A named error for unreadable tasks and a test for blocked storage | None: reading, checking and writing work as before |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- `transact` in `store.ts` checks every saved task in the same transaction before any add, change, mark or delete, so damaged data is not written over, even if it is damaged while the page is open.
- The messages are put on the page as React text, never as HTML.
- After the tasks were unreadable at opening, `add` writes nothing until a reload.
