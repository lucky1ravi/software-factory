# A double tap on Delete no longer deletes the task

## Why
The delete question opens where the finger or pointer already is, and "Delete task" acted on any press at once. So the second press of a double tap or double click could confirm the deletion.

## Plan
1. In `DeleteDialog`, ignore "Delete task" for 500 ms after the question opens, and ignore the second click of a double click.
2. Let the one unit test that presses at once read the question first, and add a unit test.
3. Run all tests and check the change.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/features/tasks/DeleteDialog.tsx` | "Delete task" does nothing in the first 500 ms, or when the browser counts the click as 2 or more. Nothing looks different. |
| `frontend/src/features/tasks/tasks.test.tsx` | "deleting a task already deleted in another tab" now uses `askAndRead`, as the test plan says. New test: "a slow double click does not delete, also after the wait". |

## How it was tested
`npm --prefix app/frontend test`: 27 test files and 94 tests passed, among them REQ-1, REQ-2, REQ-4 and REQ-14.

The command still ended with exit code 1. It first printed `Invalid package config` for the `package.json` in the run's start folder (outside `app/`), and then "Missing dependency jsdom", although the tests ran in jsdom. My reading is that this comes from that file in this working folder and not from the app. I did not change it or confirm the cause.

Not tested: a real phone or browser, and the browser journey in `e2e/`.

## Risk
Low. A press on "Delete task" within half a second of the question opening is ignored without a message, also by keyboard; pressing again works. A person should double tap "Delete" on a real phone at 360 px before release.

## What I noticed
`code-map.md` still says that the app has no features of its own.
