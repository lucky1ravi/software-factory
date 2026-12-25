# "Clear" erases the bill after a confirmation (T-005)

## Why
There was no way to erase the bill (REQ-14). Without "Clear", the clearing steps of REQ-15 and REQ-16 couldn't be tested either.

## Plan
1. Add `clearBill` to the bill store.
2. Add the confirmation dialog from the prototype.
3. Add the header button and messages; check for another tab, erase, and rebuild the page.
4. Add unit tests for refused removal and refused reading.

## What changed
| File (in `frontend/src/features/bill/`) | Change |
| --- | --- |
| `billStore.ts` | `clearBill` removes the saved entry and says whether that worked. It removes nothing if reading is refused. |
| `ClearDialog.tsx` (new) | "Clear the bill?" with "Cancel" and "Yes, clear the bill". Escape cancels. |
| `BillPage.tsx` | "Clear" button. After confirming, a tab that is behind shows the newer bill instead. Otherwise the page is emptied and says "The bill is cleared.", or that the saved bill could not be erased. |
| `billStore.test.ts` | Four new tests. |

## How it was tested
- Before the change, 4 of the 90 tests failed because there was no "Clear" button. After it, all 94 pass (`npm --prefix frontend test`).
- New tests: a cleared bill leaves no entry; a refused removal is reported; nothing is removed while reading is refused; the page never says "cleared" after a refused removal.
- The type check passes. The built page has one script and one style file, plus the favicon. A search of both found no `data:` addresses, web fonts, `url(` or parts loaded later.
- Not run: the Playwright tests, and no look in a real browser. The 360 px layout (REQ-17) is left to the person's check before release.

## Risk
Low. "Clear" can't be undone, as REQ-14 asks, and needs a second tap. The header button on a narrow phone has not been seen in a real browser.

## What I noticed
- The strict browser policy (`app/infra/web.tf`, `app/frontend/vite.config.ts`) is still a step for a person before release, as listed in `08-tasks.yaml`.
- `ClearDialog.tsx` and `DishSheet.tsx` have the same dialog frame. I left `DishSheet.tsx` as it is.
