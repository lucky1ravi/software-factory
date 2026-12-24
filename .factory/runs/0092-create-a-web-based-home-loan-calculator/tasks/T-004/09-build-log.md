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

## Came back: a hidden test for REQ-5.b fails (not fixed)
- On Home loan and Affordability, every field was tried with: empty, spaces, `abc`, `12abc`, `-1`, `.`, `,`, `1e6`, `0` and `999999999999`. Each showed a message and no results, chart or table. This was a temporary test, removed afterwards. The messages' ranges were not compared in it.
- Came back again. A second temporary test tried the home amount and the instalment with 16 values (such as empty, `ABC`, `+5000`, `3000000.5`, `₹abc`) and an emptied field left without typing. Each showed the message with the right range and no results. The test was removed. All 34 tests passed (hidden folder left out; the 34 include 2 of the temporary ones), and the build passed.
- So no code was changed. A likely cause, not confirmed: the hidden test uses the Car loan or Personal loan, which task T-005 builds. REQ-5 applies to every calculator.
- Came back a third time. No code was changed. Without the hidden folder, all 32 tests in 10 files pass and the build passes. A decision is needed: see the question in the hand-over.

## Risk
Low to medium. The layout and the new links were not seen in a browser; compare them with the prototype, also at 360 pixels. A message shows while a value is still being typed, as in the prototype.

## What I noticed
- The hidden test folder `acceptance/heldout/` is in the builder's copy of the app, and the test run runs it and prints its test names. I did not open it. Whoever runs the pipeline should keep it out.
