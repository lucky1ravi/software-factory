# Security review: T-006, download a loan as PDF

## In short
I found no security hole in this change. The PDF is made in the browser from checked numbers and fixed text, nothing is sent or stored, and the file carries no date or time. I reviewed this by reading the code; I ran no tests or build.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/export/pdf.ts` | New PDF writer. It gets only a fixed loan name and checked numbers, and escapes `\ ( )` in text | None: no free text from anyone reaches the file |
| `frontend/src/export/report.ts` | Shared wording and the type of a loan's data | None: fixed text only |
| `frontend/src/export/save.ts` | Saves the file from a temporary browser address, cleared after 60 seconds | None: stays on the person's device |
| `frontend/src/features/calculator/Downloads.tsx` | New button. It makes no file while an entry is wrong; the file name comes from the fixed loan name | None: nothing is sent, and no entry goes into the name |
| `frontend/src/features/calculator/CalculatorFrame.tsx` | A place for the button under the results | None: layout and fixed text |
| `frontend/src/features/calculator/LoanCalculator.tsx` | Passes the result on the screen to the download | None: the same data the person already sees |
| `frontend/src/features/calculator/YearTable.tsx` | Takes its headings from the shared list | None: fixed text |
| `frontend/src/features/calculator/useEntries.tsx` | Also returns the texts of the fields, to know when to drop the refusal message | None: held in memory only |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. It was "Low" (the hosting bill), and no fix was required |

## Handled well
- `results` is `null` while any entry is wrong, so `downloadPdf` has no data to make a file from.
- The PDF holds no date, time, author or other details about the person or device.
- The file is made and saved in the browser, with no request and no storage.
- No PDF library or other new package was added (the security checks report 0 new packages).
