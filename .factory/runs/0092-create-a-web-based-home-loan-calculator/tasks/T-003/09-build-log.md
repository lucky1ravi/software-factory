# The home loan now shows a table year by year (T-003)

## Why
REQ-4 was not built yet: the page had no yearly table.

## Plan
1. Add the yearly rows to `calculateLoan`, so that they come from the same result as the totals.
2. Show them in a "Year by year" card below the entries and results, as in the prototype.
3. Add one unit test for the rows, then run all tests.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/loan/calculate.ts` | Also returns one row per year, unrounded. The last balance is exactly 0 |
| `frontend/src/features/calculator/YearTable.tsx` | New: the table |
| `frontend/src/features/calculator/LoanCalculator.tsx` | Shows the table only when all entries are right |
| `frontend/src/loan/calculate.test.ts` | New unit test: rows add up to the totals, last balance is 0 and not -0 |

## How it was tested
- Before the change, the 3 tests in `req-4-table.test.ts` failed because there was no table.
- After it, `npm --prefix app/frontend test`: **20 of 20 tests in 7 files passed, but the command ended with exit code 1.** It printed `Invalid package config /tmp/tmpw16ms5cu/work/package.json` and `Cannot find dependency 'jsdom'`, then ran the tests with jsdom anyway. That `package.json` is in the run folder, outside the app, and appears to be an empty placeholder of the command sandbox. I left it. The other machine should confirm a clean run.
- **Not run:** `npm run build` (with its type check) and a comparison with the copy of the old code. They were in one command that was refused for lack of approval, and I did not retry them.
- **Not run:** the browser journey with its accessibility check (`app/e2e`), and no look at the table in a real browser.

## Risk
Low for the figures. Not checked: that the table fits a 360 pixel screen. It uses the prototype's smaller padding there, and scrolls inside its card rather than moving the page. Somebody would see this by opening the page at that width with ₹2,00,00,000, 20% and 30 years.

## What I noticed
Nothing in the app.
