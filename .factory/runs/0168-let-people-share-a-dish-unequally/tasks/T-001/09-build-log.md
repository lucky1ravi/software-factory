# People on a dish can have 1 to 20 shares (T-001)

## Why
A dish could only be split equally, so someone who ate more paid the same as the others.

## Plan
1. Pin what today's page shows for 5 saved bills.
2. Keep numbers other than 1 in an optional `shares` on the dish, and check them when a bill is read.
3. Split each dish by number out of the sum of numbers, with exact BigInt sums.
4. Give each ticked person a number field, and keep messages and buttons below a scrolling list.

## What changed
All files are in `frontend/src/features/bill/`.

| File | Change |
| --- | --- |
| `bill.ts` | `shares`, `MAX_SHARES`, `shareOf`, `makeDish`; checks the numbers; removing a person drops their numbers |
| `sums.ts` | Splits by numbers over a common multiple worked out for each bill, instead of the fixed `UNIT`; reads typed numbers |
| `billStore.ts` | A bill with `shares` outside 1 to 20 is unreadable |
| `DishSheet.tsx` | One row per person with a "Shares for <name>" field; a tick sets 1; all messages sit with the buttons |
| `sums.test.ts`, `oldBills.test.tsx` | New unit tests |

## How it was tested
- All tests: 124 passed in 31 files. The build, with its type check, passed.
- `oldBills.test.tsx`: the dish lists and amounts for 5 bills were recorded from the code before the change, and still match. Opening changes no character of the saved text.
- `sums.test.ts`: 10,000 bills with numbers 1 to 20 add up to the total; equal numbers give the same amounts as 1 each in 1,000 bills; the largest bill takes under 100 ms.
- **Not checked: the layout at 360 px (REQ-1.e).** Chromium can't start in the build sandbox. The check by hand on staging and the browser test in `e2e/`, both listed under "before_release" in `08-tasks.yaml`, are still for a person.

## The failing hidden test for REQ-3.b
I looked again and found no fault, so no code changed. A temporary test, removed afterwards, passed for these cases: retick after a refused "0", after saving the person unticked and reloading, and on a new dish. The other person kept their number. All 124 tests and the build still pass.

My guess, not checked because the test is hidden: it reads the dish list after saving and expects numbers such as "Asha ×1" beside another person's higher number. T-002 builds that.

## Risk
- The dish sheet now scrolls in two parts. A fault would show as rows or buttons out of reach, above all with the on-screen keyboard open.
- A tab still running the old page splits equally until it is reloaded, as the design accepts.
- Until T-002 is done, the dish list shows names without numbers.

## What I noticed
Nothing.
