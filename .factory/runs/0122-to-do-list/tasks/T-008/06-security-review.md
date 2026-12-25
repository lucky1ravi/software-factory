# Security review: T-008, keyboard use without double actions

## In short
I found no security threat in this change: it moves the keyboard, scrolls and ignores repeated input, and adds no new way in, request, log or stored data. Before any release, a person still has to make the agreed changes in `app/infra/web.tf` (the stricter security policy and `prevent_destroy`), which are not in the code yet, as settled in `00-answers.md`.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/AddForm.tsx` | A second "Add task" is ignored while the first is saving | None: the same checks run before saving |
| `frontend/src/features/tasks/EditForm.tsx` | A second "Save" is ignored while the first is saving | None: the same checks run before saving |
| `frontend/src/features/tasks/TasksPage.tsx` | Keyboard position, scrolling under the message, held Enter and double click on the round button | None: titles are still shown as text, and the new element ids hold only a task number or a view name |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. `app/infra/release-role.tf` allows only listing, uploading and deleting files in the bucket, and invalidations on this distribution |
| 2 | Not part of this change. There is no budget alert in `app/infra/` yet; a person adds one before a release, unless the account already has one |

## Handled well
- Task titles reach the page only as React text and attributes, also in the labels of the buttons and the delete question.
- A held Enter does not press the button that the keyboard has moved to, so it can't go on to change or delete the next task.
- The round button ignores the second click of a double click, so a task that moved up is not changed by mistake.
- The store still writes one task in one transaction and never writes a deleted task again; this change leaves it alone.
