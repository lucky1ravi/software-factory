# Dishes can be added and changed, with who shared them (T-002)

## Why
The page could show shares for a saved bill, but nothing let the bill keeper enter or change a dish.

## Plan
1. Add the dish rules to `bill.ts` and a digit-by-digit reading of typed amounts to `sums.ts`.
2. Add the dish list and the dish sheet, as in the approved screens.
3. Open the sheet from `BillPage.tsx` and save through the existing `change`.

## What changed
| File | Change |
| --- | --- |
| `features/bill/bill.ts` | `dishProblems` (entry rules) and `saveDish` |
| `features/bill/sums.ts` | `hundredths`: typed text to whole paise, without decimal arithmetic |
| `features/bill/Dishes.tsx` (new) | List with price and sharers, "Add dish", the limit of 100 |
| `features/bill/DishSheet.tsx` (new) | Form for a new or saved dish; a refused entry changes nothing |
| `features/bill/BillPage.tsx` | Shows both; the page behind the open sheet can't be used |
| `features/bill/People.tsx` | `Icon` is exported for reuse |
| `index.css` | Style of the tick buttons |
| `features/bill/sums.test.ts` | One test for `hundredths` |

Renaming, removing a person (with unticking) and hiding shares while a dish has nobody ticked were there already, so `Result.tsx` is unchanged.

## Fixed after verification (REQ-4.b)
In the dish sheet, an old message stayed or showed twice after a second "Save dish". The name and price messages sat side by side with the same React key. Each key now names its field.

## How it was tested
`npm --prefix frontend test`: all 51 tests pass, including req-02 to req-05. The new `DishSheet.test.tsx` saves several times, for a new and a saved dish; both cases failed before the fix. The type check and the build pass. The page was not opened in a real browser, and the e2e accessibility check was not run.

## Risk
Low for the sums. The layout of the sheet and the focus handling (into the sheet, back on close, Escape cancels) are not covered by a test. A person should try them on a 360 px phone.

## What I noticed
Nothing. Removing a dish and naming the unticked dishes are left to T-003.
