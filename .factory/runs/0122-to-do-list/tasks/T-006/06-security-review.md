# Security review: T-006, delete a task after a question

## In short
The change is safe: I found no High or Medium threat. The title in the question is shown as plain text, a delete removes only the chosen task in the person's own browser, and I saw no new request, log or package. One Low point is old: the stricter security header still has to be set by a person before any release.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/tasks/DeleteDialog.tsx` | New question before a delete. It shows the task's title as text | None: React shows the title as text, so it can't run as code |
| `frontend/src/features/tasks/TasksPage.tsx` | A Delete button on each task, the question, and a message when the delete fails. The task comes from the person's own list, and the message is shown as text. Threat 1 is listed here because this page shows task titles; it is old, lies in `app/infra/web.tf`, and this file doesn't make it worse | 1 |
| `frontend/src/features/tasks/store.ts` | A new call that deletes one task by its number | None: one transaction, which writes nothing if a saved task can't be read |
| `frontend/src/index.css` | Layout of the question and a red button | None: no address or file is loaded |

## Threats

### 1. Low: The security header still allows requests to the page's own address (old)
- Where: `app/infra/web.tf`
- Line: `content_security_policy = "default-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"`
- Kind: See data
- How: This was there before and T-006 doesn't make it worse. If harmful code got into a released page, for example through a tampered package, the header would not stop it from putting task titles into requests to the page's own address. The design expects `connect-src 'none'`.
- Fix: Before the first release, a person replaces the line as step 1 at the top of `08-tasks.yaml` says.
- Test: Given the released page, when its response headers are read, then the policy has `default-src 'none'` and `connect-src 'none'`.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. `app/infra/release-role.tf` already allows only listing, uploading and deleting in the bucket, and invalidations on this distribution |
| 2 | Not part of this change. I found no `aws_budgets` entry in `app/infra/`; it is step 3 for a person in `08-tasks.yaml` |

## Handled well
- `remove` goes through the same transaction as the other changes, which checks all saved tasks first. Damaged data is therefore not deleted or overwritten.
- The title is put into the question and the messages as React text only.
- A failed delete reads the list again, so the page doesn't claim that a task is gone when it is still saved.
- The question closes by itself when a re-read shows that the task was deleted in another tab.

## Not checked
I read the code and ran no tests or build. The AWS account and the GitHub settings are not checked.
