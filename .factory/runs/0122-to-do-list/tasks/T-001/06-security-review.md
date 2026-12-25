# Security review: T-001, add a task and see it after a reload

## In short
The change is safe: I found no High or Medium threat. Typed titles are shown only as text, nothing in the new code sends or logs them, and a damaged list stops every write. One Low point is old: the security header in `app/infra/web.tf` is still looser than agreed, and a person has to change it before any release. I read the code but did not run the build or the tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/index.html` | New tab title; the icon is now a `data:` address inside the page | None: loads nothing from elsewhere. The scan's "integrity" finding points at this `data:` icon, which is not an external file |
| `frontend/public/favicon.svg` | Deleted | None: removes one request |
| `frontend/src/App.tsx` | Shows the tasks page instead of the placeholder, still inside the error boundary | None: layout only |
| `frontend/src/ErrorBoundary.tsx` | Only the style class of the message | None: fixed text, no error details shown |
| `frontend/src/features/tasks/AddForm.tsx` | New form for a title and a date | None: checks the input, and the text goes only to the person's own list |
| `frontend/src/features/tasks/TasksPage.tsx` | Shows titles, dates and messages, also the typed title in the "not saved" message | None: React shows all of it as text, never as HTML |
| `frontend/src/features/tasks/rules.ts` | Checks titles and saved values, writes dates in words | None: the date pattern can't be made slow by its input |
| `frontend/src/features/tasks/store.ts` | New IndexedDB database `todo-list`, store `tasks`; reads and adds | None: stays in this browser, checks before writing and after reading, never deletes |
| `frontend/src/features/welcome/Welcome.tsx` | Deleted placeholder | None: held no data or checks |
| `frontend/src/index.css` | Plain styles replace Tailwind | None: no `url()` or import from another address |
| `app/infra/web.tf` | Not changed by this task. Listed only for the old point about the header of the page | 1 |

## Threats

### 1. Low: The security header is still looser than the agreed one (old)
- Where: `app/infra/web.tf`
- Line: `content_security_policy = "default-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"`
- Kind: See data
- How: Old, and this change doesn't make it worse. If harmful code got into the page through a tampered package, this header would let it make requests to the page's own address, which the agreed one forbids. I found no way in this app for a stranger to read tasks from such requests.
- Fix: Before the first release, a person puts in the line from step 1 at the top of `08-tasks.yaml`.
- Test: Given the released page, when its response headers are read, then the policy has `default-src 'none'` and `connect-src 'none'`.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Already in place: `actions = ["cloudfront:CreateInvalidation", "cloudfront:GetInvalidation"]` in `app/infra/release-role.tf`, with no right to change the distribution or the bucket's settings. Not tried against AWS |
| 2 | Not part of this change. No budget alert is in `app/infra/web.tf` yet; it is step 3 for a person in `08-tasks.yaml`, unless the account already has one |

## Handled well
- Titles reach the page only as React text, including inside the "not saved" message.
- `store.add` checks the task against the rules before writing, and every transaction checks all saved tasks first.
- A damaged task aborts the transaction, so nothing is overwritten, repaired or deleted.
- The list and the form change only after the transaction is complete.
- The new code has no network call, no log output and no file loaded from another address.
