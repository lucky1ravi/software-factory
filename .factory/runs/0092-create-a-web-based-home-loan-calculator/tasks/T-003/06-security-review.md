# Security review: Year by year table (T-003)

## In short
The change is safe: I found no threat. It adds a table that is worked out in the browser from the same checked entries as the totals, shown as plain text only to the person who typed them, and it adds no new way in, storage, request or package. I read the code but ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/calculator/LoanCalculator.tsx` | Shows the yearly table, only when all entries are right | None: uses the same checked result as the totals |
| `frontend/src/features/calculator/YearTable.tsx` | A new table of years and amounts | None: React shows numbers and fixed headings as text |
| `frontend/src/loan/calculate.ts` | Also works out the yearly rows | None: the entry check limits the loop to 30 years of 12 months |

## Threats

None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |

## Handled well
- `readEntry` in `frontend/src/loan/check.ts` accepts only digits within the limits, so the number of rows and the time to work them out stay small.
- A wrong entry gives no result, so neither totals nor table show.
- The entries and rows stay in the memory of the page: the changed code stores, sends and logs nothing.
