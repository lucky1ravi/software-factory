# Security review: T-004, tax, tip and keeping the bill safe

## In short
The change is safe: I found no High, Medium or Low threat. Every path that saves the bill first checks whether another tab saved or cleared it, so an old tab doesn't bring back erased names in the cases I traced. I read the code and ran no tests or browser.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/bill/billStore.ts` | New check for another tab's bill; refused reading and saving are caught; saved text is checked as before, also on takeover | None: only this page's own storage entry, nothing logged or sent |
| `frontend/src/features/bill/BillPage.tsx` | Takes over a newer bill, drops the attempted change, builds the page anew and shows a fixed message | None: messages are fixed text, and old sheets and typed text are discarded |
| `frontend/src/features/bill/Rates.tsx` | New tax and tip fields, saved on leaving the field, Enter or leaving the page | None: digits only, 0 to 10000 hundredths, and checks for another tab before saving |
| `frontend/src/features/bill/People.tsx` | Add, rename and remove check for another tab first | None: all three writing paths have the check |
| `frontend/src/features/bill/DishSheet.tsx` | Saving a dish checks for another tab first | None: `BillPage.tsx` passes the real check |
| `frontend/src/features/bill/Dishes.tsx` | Remove, and "Add dish" at the limit, check for another tab first | None: opening the form writes nothing, and saving it is checked |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- `saveBill` is called only from `change` in `BillPage.tsx`, and each way to it runs `isCurrent` first. Keep that for "Clear" in T-005.
- The page is built anew after a takeover, so an open form or typed percent can't act on the newer bill.
- Nothing is written while the browser refuses to read, so an unseen bill isn't overwritten.
- A bill taken over from another tab passes the same checks as one read at opening.
- Names and typed text are shown only as React text or field values, and nothing is logged.
