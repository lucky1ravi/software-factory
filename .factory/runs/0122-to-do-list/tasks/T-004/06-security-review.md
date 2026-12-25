# Security review: Mark tasks that are past due (T-004)

## In short
I found no security threat in this change. It marks past-due tasks and reads the saved list again when the person returns to the page. It adds no new way for anyone else to reach the data, sends nothing and writes nothing new.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/TasksPage.tsx` | The saved tasks are read again on `visibilitychange`, `focus` and `pageshow`, and today's date is renewed, also on click and key press | None: the read goes through `store.load`, which checks every task and only reads; titles are still shown as plain text |
| `frontend/src/features/tasks/rules.ts` | New plain functions for today's date and "past due" | None: they only compare dates and store nothing |
| `frontend/src/index.css` | A style for the past-due mark | None: it loads nothing from any address |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- A read on returning to the page takes the same queue and the same check of every task as the first read, so an older list doesn't replace a newer one.
- When that read fails, the page only shows a message. The saved data is not written, deleted or repaired.
- The new text on the page is fixed text in the code, and task titles are still put in as text, not as HTML.
