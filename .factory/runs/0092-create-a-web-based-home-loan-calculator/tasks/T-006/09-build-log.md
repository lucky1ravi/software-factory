# Loans can be downloaded as PDF (T-006)

## Why
REQ-9: the home, car and personal loan had no download.

## Plan
1. Write the PDF with our own code in `src/export/`, from the result that the screen shows.
2. Save it from the page, and clear the temporary address a little later.
3. Add a Download PDF button that refuses wrong entries and puts the cursor in the wrong field.
4. Add unit tests for the message, the cursor, the one-page fit and the file's structure.

## What changed
| File (in `app/frontend/src/`) | Change |
| --- | --- |
| `export/pdf.ts` | One A4 page with real text, no date, and a drawn ₹ with ToUnicode (ADR 2) |
| `export/save.ts` | Saves the file in the browser; clears its address after 60 seconds |
| `export/report.ts` | Estimate sentence and table headings, shared by screen and file |
| `features/calculator/Downloads.tsx` | Button and refusal message |
| `features/calculator/LoanCalculator.tsx`, `CalculatorFrame.tsx`, `useEntries.tsx`, `YearTable.tsx` | Connect the button; only the results are announced to screen readers, not the button below them |

## How it was tested
- All tests of the app: 58 of 58 pass, including `req-9-pdf`. The type check and build pass.
- New: `export/pdf.test.ts` (30-year largest loan on one page, file structure, no date, ₹ readable) and `features/calculator/Downloads.test.tsx` (message, cursor, no file).
- Not run: the browser journey and its accessibility check.
- Not checked: how the PDF looks, or whether real viewers open it. No PDF renderer was available.

## Risk
A viewer could show the file or the ₹ sign differently. Before go-live, open the files in Chrome, Adobe Reader and on an iPhone, as the design says.

## What I noticed
The hidden tests are in `app/frontend/src/acceptance/heldout/`, where the Builder can read them. I did not open them, but running all tests runs them.
