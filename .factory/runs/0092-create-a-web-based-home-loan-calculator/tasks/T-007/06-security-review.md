# Security review: Download a loan as Excel (T-007)

## In short
The change is safe: I found no threat. The Excel file is made in the browser from checked numbers and fixed text, has no formulas, and no file is made while an entry is wrong. I read the code but did not run it, and I did not open a downloaded file.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/export/excel.ts` | New code that writes the Excel file in the browser | None: only checked numbers and fixed text go in, as values and inline text, never as formulas |
| `frontend/src/export/pdf.ts` | The title and the summary lines now come from `report.ts` | None: the same data as before |
| `frontend/src/export/report.ts` | One shared title and summary list for both files | None: holds only the loan on the screen |
| `frontend/src/features/calculator/Downloads.tsx` | A second button, for Excel, with the same entry check as PDF | None: no file while an entry is wrong, and the file name comes from fixed calculator names |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. It was rated Low and needs no fix |

## Handled well
- Both buttons go through one `if (!report)` check in `Downloads.tsx`, and `useEntries` gives no values while any entry is wrong.
- Text cells are written as `inlineStr` and passed through `escape`. The sheet name is not escaped, which is safe only while calculator names stay fixed in `settings.ts`.
- The file is saved from a temporary address in the browser, which is revoked after a minute. Nothing is sent or stored by the page.
- The file holds no date, time or author.
- The change adds no package.
