# Security review: Car loan and personal loan (T-005)

## In short
The change is safe: it adds two entries to the settings list, with fixed names, limits and opening values, and they reuse the home loan's parts. I found no threat. I read the code but ran no tests or build.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/loan/settings.ts` | Adds the car loan and the personal loan, which also adds `#car` and `#personal` to the addresses that open a calculator | None: the address only picks a name from the fixed list, and entries are checked against the limits and stay in memory |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (Low, about the hosting bill, and no fix was required) |

## Handled well
- `useCurrentCalculator` in `App.tsx` matches the address part against the fixed list of names, and any other text opens the home loan.
- `readEntry` in `loan/check.ts` accepts only digits (and 2 decimals for the rate) within each calculator's limits, so the new calculators give no result for a wrong entry.
- Entries live only in `useState` in `useEntries.tsx`. A search of `frontend/src` found no storage, request or logging call in the app's own code, only reads of storage and cookies in a test.
- The text from the fields is shown through React, with no raw HTML.
