# Security review: Show All, Open or Done, and the number of open tasks (T-005)

## In short
The change is safe: it only filters and counts the list that the page already holds, and I found no threat. It adds no write, no request, no log and no new way to put a task's text on the page. I read the code and the patch, but ran nothing.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/TasksPage.tsx` | Three view buttons with fixed names, the number of open tasks and a "no tasks" message. Choosing a view closes an open change form without saving | None: shows only the person's own list, as text that React escapes |
| `frontend/src/features/tasks/rules.ts` | A plain function that decides whether a task belongs to the chosen view | None: reads only the done state and writes nothing |
| `frontend/src/index.css` | Styles for the count, the view buttons and the message | None: loads nothing from any address |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- The count and the "no tasks" message appear only after the saved tasks have been read, so unreadable data is never shown as an empty list.
- The view only filters what is shown. The store still reads and checks the whole saved list.
- Task titles are still put on the page as text, never as HTML.
