# The app now works out a home loan

## Why
The app only showed a placeholder. It now opens with a home loan of ₹25,00,000 at 8.5% for 20 years, and the instalment, total interest and total payment follow every change (T-001, REQ-1 and REQ-2).

## Plan
1. Settings, entry check, calculation and rupee format in `src/loan/`.
2. Home loan screen in `src/features/calculator/`, as in the prototype.
3. Plum colours in `index.css`, remove the placeholder.
4. Unit test for the entry check, then all tests and the build.

## What changed
| File | Change |
| --- | --- |
| `loan/settings.ts`, `check.ts`, `calculate.ts`, `format.ts` | New. Limits and opening values, entry check, unrounded calculation, Indian grouping |
| `features/calculator/LoanCalculator.tsx`, `EntryField.tsx` | New. Fields, sliders, results, estimate sentence |
| `App.tsx` | Plum header "Loan Calculator", home loan, "Nothing you enter is kept" line from the prototype |
| `index.css` | Prototype colours, focus ring and selection. The global input style is gone, because it also styled sliders |
| `features/welcome/Welcome.tsx` | Removed. Its heading test stays and passes |
| `loan/check.test.ts` | New unit tests |

## How it was tested
- All tests before the change: 10 failed, 1 passed. After: 13 of 13 pass, including the 2 new tests for commas and refused entries.
- `npm run build` (type check and build) passes.
- **Not run:** the browser journey with its accessibility check (`e2e/` has no installed packages here). Nobody has looked at the screen in a real browser yet.

## Risk
Low for the figures, which the tests check to the rupee. Layout, slider colour and focus ring need a look in a browser. A wrong entry hides the results without saying why; the message comes with T-004.

## Accepted: the blue tab icon stays for T-001
`app/frontend/public/favicon.svg` still has the blue `#1d4f91`, against the gate 1 comment "do not use blue theme", so the browser tab shows a blue square. The check reported this against T-001. Asked how to settle it, the person answered: **"Keep it blue for T-001 and accept the finding"**. The file is unchanged and the question is closed for this task.

For the later change, the whole new content (the prototype's plum) is:

`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#6a2c5c"/></svg>`

The task list and the check say the Builder may not change this file. This round's order does allow `frontend/public/**`, so a later order can hand the change to the Builder.

In this round no code changed. All tests (13 of 13) and `npm run build` pass.

## What I noticed
- The test run prints "Invalid package config" for an empty `package.json` above `app/`, which looks like a placeholder of the command box. The tests run and pass anyway.
- The amber colour is defined but first shows with the chart (T-002).
