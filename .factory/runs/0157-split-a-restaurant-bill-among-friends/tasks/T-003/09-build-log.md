# Dishes can be removed, and unshared dishes are named (T-003)

## Why
A dish couldn't be removed: the list had no button for it (REQ-6). While a dish had nobody ticked, the result didn't say which dish (REQ-12).

## Plan
1. Add `removeDish` to the bill's changes.
2. Add a "Remove" button to each dish, with the same 300 ms pause as for people.
3. Name the unticked dishes in the result, in the prototype's words.

## What changed
| File | Change |
| --- | --- |
| `features/bill/bill.ts` | `removeDish` |
| `features/bill/Dishes.tsx`, `BillPage.tsx` | "Remove" button per dish, saved like other changes |
| `features/bill/useRemovePause.ts` (new) | The 300 ms rule, moved out of `People.tsx` so both lists use it |
| `features/bill/Result.tsx` | The message names each dish with nobody ticked |
| `features/bill/Dishes.test.tsx` (new) | Unit test for the pause on dishes |

## How it was tested
- Before the change, 4 of the 5 tests in req-06 and req-12 failed. The fifth, ticking someone again, already passed.
- After it, all 57 tests of the frontend pass, including the new `a second Remove tap within 300 ms is ignored, a later one counts`.
- The TypeScript check (`tsc --noEmit`) passes.
- Not run: the production build, the end-to-end checks and a look in a real browser.

## Risk
Low. One tap removes a dish without a confirmation, as the PRD suggests (REQ-6). The second button narrows the dish text on a 360 px phone; the person's check on real phones (REQ-17) would show a problem.

## What I noticed
The test run prints "Invalid package config" for the `package.json` in the run folder, outside `app/`, and "Cannot find dependency 'jsdom'". The tests run and pass all the same. I left both as they are.
