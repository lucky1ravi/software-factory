# Security review: Unequal shares of a dish (T-001)

## In short
I found no threat in this change. The new numbers stay in the browser on the phone, they are checked both when typed and when the saved bill is read, and names are shown as ordinary text. I read the code but ran no tests or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/bill/DishSheet.tsx` | A number field for each ticked person, checked before saving; names go into text and an `aria-label` | None: escaped by React, no inline styles, and the person's own bill |
| `frontend/src/features/bill/bill.ts` | Saves only numbers other than 1 of ticked people; removing a person drops their numbers | None: keeps no more data than needed |
| `frontend/src/features/bill/billStore.ts` | The saved `shares` are checked when the bill is read | None: anything but a plain object of whole numbers 1 to 20 makes the bill unreadable |
| `frontend/src/features/bill/sums.ts` | Splits by number, with BigInt over a common multiple worked out from the bill | None: limits of 20 people, 100 dishes and 20 shares keep the numbers small |

## Threats
None

## Agreed fixes
None

## Handled well
- `areShares` in `billStore.ts` checks saved numbers again on reading, not only the typed text.
- Only `who` decides who shares a dish, so a number left for an unticked or removed person counts for nothing, and every tick starts at 1.
- `removePerson` builds each dish again through `makeDish`, so a removed person's numbers are erased (P4).
- Names and numbers are shown as ordinary text, and the change adds no call, log line or new package (P9).
