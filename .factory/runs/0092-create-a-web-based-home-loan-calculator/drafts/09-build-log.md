# Affordability, and messages for wrong entries

## Why
Task T-004 (REQ-5, REQ-8). The app had only the home loan: no way to find the loan an instalment pays for, and a wrong entry hid the results without saying why.

## Plan
1. Settings and entry check: add the instalment field, the Affordability values and the range messages.
2. Calculation: add the loan amount that an instalment pays for.
3. Screen: share the entry fields between both calculators, and show a message by a wrong field.
4. App: links between the calculators, held in the address as `#home` or `#afford`.

## What changed
All paths are under `app/frontend/src/`.

| File | Change |
| --- | --- |
| `App.tsx` | Links in the header. Both calculators stay on the page, one hidden, so each keeps its entries |
| `loan/settings.ts`, `check.ts`, `calculate.ts` | Affordability values, one message function, the instalment formula |
| `features/calculator/EntryField.tsx` | Instalment field, red border and message tied with `aria-describedby` |
| `features/calculator/useEntries.tsx`, `CalculatorFrame.tsx` (new) | Entries and layout shared by the calculators |
| `features/calculator/LoanCalculator.tsx`, `AffordCalculator.tsx` (new) | The two screens |
| `index.css` | The prototype's hover colour for the links |

## How it was tested
- Before the change, 8 tests failed. After it, all 33 tests in 11 files pass, and `npm run build` passes.
- New unit tests: `features/calculator/address.test.tsx` (which calculator an address opens).
- Not run: the browser journey and its accessibility check, and no look at the screens in a real browser.
- The final `diff` against the copy from before was not run: the command needed an approval that nobody could give.

## Latest round: skipped for now, nothing tested
- Comment (`comments/again-2.md`): "skip it for now and continue building it without testing". We read "it" as the open hidden test.
- No code was changed, and no test or build was run since that comment. The results above and below are from earlier rounds.
- The hand-over came back again for the same hidden test. We only read the entry check, the fields and the REQ-5.b acceptance test against REQ-5.b, and saw no fault for Home loan or Affordability. That is a reading, not a test.
- The last clean-machine run (`09-test-results.md`): 35 of 36 tests passed, 2 of 3 hidden ones. All 8 acceptance tests of T-004 passed. The control program may still run the hidden test and report it again.

## Hidden REQ-5.b test: accepted for T-004, must pass after T-005
- **Earlier decision (answer to our question):** the failure is accepted for this task. The test **must pass after T-005**, so check it then.
- Cause not confirmed: the likely one is that the test uses the Car loan or Personal loan, which T-005 builds (REQ-5 covers every calculator). If it still fails after T-005, this guess was wrong and it needs a new look, with the test's output.
- Earlier temporary tests (since removed) put wrong values into the Home loan and Affordability fields. Each showed a message and no results.
- No code was changed for it. In that round, without the hidden folder, all 32 tests in 10 files passed, and `npm run build` passed.

## Risk
Low to medium. The layout and the new links were not seen in a browser; compare them with the prototype, also at 360 pixels. A message shows while a value is still being typed, as in the prototype.

## What I noticed
- The hidden test folder `acceptance/heldout/` is in the builder's copy of the app, and the test run runs it and prints its test names. I did not open it. Whoever runs the pipeline should keep it out.
