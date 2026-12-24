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

## Open for later: the blue tab icon
`app/frontend/public/favicon.svg` still has the blue `#1d4f91`, against the gate 1 comment "do not use blue theme". A person was asked to replace it and answered: "No, keep the blue icon for this task and change it later". So it stays, and T-001 does not wait for it.

For the later change, with write access (the prototype's plum):

`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#6a2c5c"/></svg>`

**Came back again for the icon (question open).** The check counts the blue icon against T-001. In this round the Builder may write to `frontend/public/`, but the icon was not changed, because that would go against the answer above. The person is asked whether it still holds.

**Came back once more, same point.** I found no newer answer in `comments/` or the order, so the icon is unchanged. To decide: may the Builder replace the line above now? If not, the finding has to be accepted for T-001, or it will come back again.

No code changed since the first hand-over. All tests (13 of 13) were run again in this round and pass. `npm run build` was not run in this round.

## What I noticed
- The test run prints "Invalid package config" for an empty `package.json` above `app/`, which looks like a placeholder of the command box. The tests run and pass anyway.
- The amber colour is defined but first shows with the chart (T-002).
