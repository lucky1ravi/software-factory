# Tax and tip can be set, and an old tab no longer overwrites the bill (T-004)

## Why
There were no tax or tip fields. Every change was saved without looking at storage first, so a tab that was behind overwrote the newer bill, and a browser that refused storage broke the page.

## Plan
1. billStore: remember the last text seen, take over newer bills, survive refused reading and saving.
2. Run the other-tab check before every entry check.
3. Add tax and tip fields, with a live preview in the result.
4. BillPage: messages, and a new key after a takeover.
5. Extend the unit tests and run everything.

## What changed
| File (in `frontend/src/features/bill/`) | Change |
| --- | --- |
| billStore.ts | `takeOver` compares storage with what the tab last saw; `saveBill` says whether it saved; refused storage is handled |
| Rates.tsx (new) | Tax and tip fields, accepted on leaving, Enter or leaving the page |
| BillPage.tsx | Messages for "not kept", unreadable, changed and cleared; preview; whole page rebuilt after a takeover, with the message scrolled into view |
| People.tsx, Dishes.tsx, DishSheet.tsx | Ask for the other-tab check before checking an entry (not in the task's file list, but needed for the design's order) |
| billStore.test.ts, Rates.test.tsx (new) | Unit tests |

The check is an optional prop in Dishes and DishSheet, so that their earlier tests stay unchanged. "Add dish" checks for another tab only when it would refuse at 100 dishes.

## How it was tested
- `npm --prefix frontend test`: 20 files, 78 tests, all pass, including req-07, 08, 11 and 13.
- `tsc --noEmit`: no errors.
- New unit tests cover a changed, cleared or unreadable bill from another tab, refused reading and saving, the live preview, Enter, `pagehide`, an emptied or unchanged field, and the check at the dish limit.
- Not run: the Playwright tests in `e2e`, the production build, and a real browser or phone. `visibilitychange` has no test of its own.

## Risk
Low to medium. Leaving the tax or tip field by closing the page depends on the phone's browser firing `pagehide` or `visibilitychange`; try it on a real iPhone and Android phone. If it fails, the typed percent is missing after reopening.

## What I noticed
Nothing.
