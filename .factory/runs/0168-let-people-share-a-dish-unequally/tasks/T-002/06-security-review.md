# Security review: Numbers of shares in the dish list (T-002)

## In short
I found no threat in this change. It only changes how the dish list is shown: names and numbers of shares appear as ordinary text, and nothing new is saved, sent or logged. I read the code and ran no tests, and the layout on a real phone is not checked.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/bill/Dishes.tsx` | Shows each sharer's number when the numbers differ, and moves a long list below the name and price. Remove still goes through the other-tab check and the tap pause | None: the same person's own bill, shown on their own phone as ordinary text |

## Threats
None

## Agreed fixes
None

## Handled well
- Names, dish names and numbers are put into the page as ordinary text. Searching the app's source, without the `.test.tsx` files, found no `innerHTML` or `dangerouslySetInnerHTML`.
- The list is built from the ticked people in `who`, so a number left behind for an unticked or removed person is never shown.
- Saved `shares` are still checked when the bill is read: only whole numbers from 1 to 20 (`areShares` in `billStore.ts`).
- The change uses class names only, with no inline styles, so it needs no looser CloudFront policy.
- "Remove" still asks `isCurrent()` first, so an outdated tab does not overwrite a newer bill.
