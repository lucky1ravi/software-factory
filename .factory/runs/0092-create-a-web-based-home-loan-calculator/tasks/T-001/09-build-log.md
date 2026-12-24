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

## Waiting for a person
The browser tab icon is still blue, against the gate 1 comment. This was the first step in `08-tasks.yaml`, and I may not change the file. Before the merge, somebody with write access to the repository must replace the line in `app/frontend/public/favicon.svg` with this (the prototype's plum):

`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#6a2c5c"/></svg>`

After it came back: the file still has the blue `#1d4f91`, so this step is **not done** and the task waits for it. No code changed. All tests (13 of 13) and `npm run build` were run again and pass.

## What I noticed
- The test run prints "Invalid package config" for an empty `package.json` above `app/`, which looks like a placeholder of the command box. The tests run and pass anyway.
- The amber colour is defined but first shows with the chart (T-002).
