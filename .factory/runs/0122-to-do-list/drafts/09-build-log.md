# A task can be changed, and the list is in due date order (T-003)

## Why
There was no way to change a task, and the list showed tasks in the order they were saved.

## Plan
1. `store.edit`, one sort rule and one form check in `rules.ts`.
2. `EditForm` and a Change button; Cancel and Escape close it.
3. Styles from the prototype; unit tests for what the acceptance tests miss.

## What changed
| File (`frontend/src/…`) | Change |
| --- | --- |
| `features/tasks/store.ts` | `edit` writes only title and due date, on the task as saved. A deleted task is not written again |
| `features/tasks/rules.ts` | `inListOrder` (date, no date last, then newest) and `formProblem`, shared by both forms |
| `features/tasks/EditForm.tsx` (new) | The change form, as on the approved screen |
| `features/tasks/TasksPage.tsx` | Change button, sorted list, "not saved" message shared with marking done. The keyboard goes to the title field, then back to Change |
| `features/tasks/AddForm.tsx` | Uses the shared check |
| `index.css` | The prototype's styles for the button and form |
| `features/tasks/tasks.test.tsx` | 6 new tests |

## How it was tested
- Before the change, the 5 tests in `req-03-change` and `req-08-order` failed.
- After it, all tests except the `heldout` folder pass: 31 of 31 in 7 files. The TypeScript check passes.
- New unit tests: long years and order, Escape and focus, half-typed date, full storage, done state kept, task deleted in another tab.
- Not checked: the look in a real browser, and the production build.
- The test run prints "Invalid package config …/work/package.json". That file is empty, lies outside the app, and the tests still run.

## Risk
Low. A change made in two tabs on the same task keeps the later one, as required. The layout at 360 pixels needs a person's look.

## What I noticed
The hidden tests are in `app/frontend/src/acceptance/heldout/`, where the builder can see them. I did not open or run them. Whoever runs the factory should move them out.
