# The keyboard stays with the task, and double actions are ignored (T-008)

## Why
After marking, deleting or saving, the keyboard could be lost when a task left the list, because the page only knew how to go back to a button of the same task. A double click or a held Enter could act twice. The two tests of REQ-14 passed already, so these gaps were in the task's other "done when" points.

## Plan
1. Add unit tests for the missing rules.
2. Move the keyboard only after the new list is drawn, with the next task as the fallback.
3. Ignore a second "Add task" or "Save", a double click on the round button and a repeating Enter.
4. Keep the sticky message from hiding the focused control, as the prototype does.

## What changed
| File | Change |
| --- | --- |
| `features/tasks/TasksPage.tsx` | Focus goes to the task's button, else the next or previous task, else the view button. Repeating Enter and second clicks on the round button are ignored. The page scrolls if the message covers the focused control |
| `features/tasks/AddForm.tsx`, `EditForm.tsx` | A second send is ignored while the first is saving |
| `features/tasks/tasks.test.tsx` | Five new tests |

## How it was tested
- All tests of the app: 25 files, 89 tests passed, with `req-14-keyboard` among them. The type check passed.
- The five new tests fail on the code as it was before and pass now.
- The test run prints a warning about an empty `package.json` in the run's work folder, outside `app/`. The tests run and pass in spite of it.

Not checked here, for a person in a real browser:
- the focus frame can be seen (REQ-14);
- the message doesn't cover the focused control (the test environment has no layout);
- with 1,000 tasks and the processor slowed 4 times, each action shows within 1 second (REQ-16.b).

Typing doesn't redraw the rows, because each form keeps its own text. This is unchanged and was checked by reading the code only.

## Before any release: a person must do these
`08-tasks.yaml` lists them. Items 1 to 3 are still missing in `app/infra/` (searched again today), which T-008 may not edit. `00-answers.md` settles this: T-008 is handed over, and a person adds them before any release. No app code changed for this point; all 89 tests passed again.
1. `app/infra/web.tf`, line 53: `content_security_policy = "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'"`
2. Same file, inside `aws_cloudfront_distribution.page`: `lifecycle { prevent_destroy = true }`, on three lines.
3. Unless the AWS account has a budget alert: add `aws_budgets_budget.monthly` to `web.tf` and `variable "budget_email"` to `variables.tf` (full text in `08-tasks.yaml`), and give `budget_email` a value wherever the release sets its variables.
4. GitHub, Settings, Environments, `staging` and `production`: deploy from `main` only, with a required reviewer. Not checked.

The new policy was not tried against the built page (the trial build was not permitted here). After the staging release, look for policy errors in the browser console.

## Risk
Low. A deliberate very fast second click on a round button is now ignored, as the design says. If the keyboard jumps to an unexpected place, it shows at once when using Tab.

## What I noticed
A double click on a task's "Delete" could reach "Delete task" if the dialog's button happened to open under the pointer. It would delete the task that was asked about, without a real confirmation. The task doesn't ask for a guard there, so I left it.
