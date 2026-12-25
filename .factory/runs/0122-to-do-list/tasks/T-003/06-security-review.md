# Security review: T-003, change a task, list in due date order

## In short
The change is safe: I found no High, Medium or Low threat in it. The new edit path adds no network call, log or HTML built from text, and the store checks the changed task against the data rules before writing it. I read the code but did not run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/AddForm.tsx` | Uses the shared form check, with the same rules as before | None: nothing is checked less than before |
| `frontend/src/features/tasks/EditForm.tsx` | A new form for title and due date | None: trims and checks like the add form, and React escapes the shown text |
| `frontend/src/features/tasks/TasksPage.tsx` | Calls the edit, shows the list sorted, adds a Change button | None: titles are shown only as escaped text and attributes |
| `frontend/src/features/tasks/rules.ts` | The shared form check and the sort rule | None: sorting works on a copy and writes nothing |
| `frontend/src/features/tasks/store.ts` | A new `edit` that writes a task | None: one transaction on the saved task, rules checked, a deleted task is not written again |
| `frontend/src/index.css` | Layout only | None: loads nothing from elsewhere |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- `edit` takes the task as saved at that moment and changes only `title` and `due`, so an old copy in another tab can't overwrite the done state.
- `edit` answers `DeletedTask` for a task that is gone, so it is not brought back.
- `followsRules` runs on the changed task before `store.put`, so a bad value can't make the whole list unreadable.
- Titles reach the page only through React text and attributes. Keep it that way.
