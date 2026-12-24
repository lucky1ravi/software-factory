# A loan can be downloaded as Excel

## Why
The home, car and personal loan had a PDF download only (REQ-10, REQ-12.b). No code wrote Excel files.

## Plan
1. Add `export/excel.ts`: a one-sheet `.xlsx` as an uncompressed zip (adr/2).
2. Let the PDF and Excel writers share the title, labels and order of values.
3. Add "Download Excel" beside "Download PDF", with the same refusal of a wrong entry.
4. Unit-test what the acceptance tests don't reach.

## What changed
| File | Change |
| --- | --- |
| `export/excel.ts` (new) | Writes `home-loan.xlsx`, `car-loan.xlsx` or `personal-loan.xlsx`. Amounts are whole rupees as numbers with lakh and crore grouping; rate and length are numbers. |
| `export/report.ts`, `export/pdf.ts` | Title and six values now come from one list. The PDF's content is meant to be unchanged. |
| `features/calculator/Downloads.tsx` | Second button. The refusal message names the kind of file. |
| `export/excel.test.ts` (new) | Three unit tests. |

## How it was tested
- Before the change: 3 tests failed (`req-10-excel` twice, `req_12_b`), as there was no Excel button.
- After: all 66 tests in 28 files pass. Type check and build pass.
- New unit tests: the zip check sum; each part stored, dated 1 January 1980 and with a right check sum; well-formed XML and 30 years of whole rupees for the largest loan.

**Not checked**
- The file was not opened in Microsoft Excel or Google Sheets, so the grouping, column widths and absence of repair messages are unproven. The design asks a person to do this before go-live.
- No screen was looked at in a browser. Sideways scrolling at 360 pixels and cut-off text at 1366 pixels (REQ-13) are unchecked, also with the largest amounts. The command that looked for an installed browser was denied permission. I changed no layout styles; the two buttons wrap if they don't fit.
- REQ-11.b (nothing from the attached page) needs a person's comparison. I added only "Download Excel" and a refusal message, in the prototype's colours.

## Risk
A spreadsheet program may reject or wrongly show a file that the tests accept. You would see a repair message, or amounts grouped by thousands. Open the three files at their longest length before go-live.

## What I noticed
Vitest prints "Invalid package config … work/package.json" and "Cannot find dependency 'jsdom'" at the start of a run here, then runs all tests. The file it names is outside `app/`.
