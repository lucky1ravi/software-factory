# Friends can be added, and a saved bill shows who pays what (T-001)

## Why
The app was only a placeholder. There was no way to enter friends and nothing worked out the shares.

## Plan
1. Bill rules, a store (the only code that uses local storage) and the sums with BigInt.
2. The page with People and "Who pays what", in the prototype's look. Remove the Welcome placeholder.
3. Unit tests for the store and the sums.

## What changed
| File (in `frontend/src`) | Change |
| --- | --- |
| `features/bill/bill.ts`, `billStore.ts`, `sums.ts` | Data rules and person changes; open (with checks) and save; totals, shares, rupees |
| `features/bill/BillPage.tsx`, `People.tsx`, `Result.tsx` | Add, rename and remove friends; shares and totals |
| `App.tsx`, `index.css` | Show the bill page; the prototype's colours and controls |
| `features/welcome/` | Deleted, with its test |

## How it was tested
- All tests in `frontend`: 34 of 34 pass, including req-01, 09, 10 and 18.
- New: `sums.test.ts` (10,000 made-up bills and the largest one add up to the total) and `billStore.test.ts` (saved text that breaks a rule is unreadable).
- `npm run build` (type check and build) passes.
- **Not checked:** the e2e accessibility check. Its packages aren't installed here. The look at 360 px wasn't tried in a browser either.

## Risk
- Until T-004, a browser that refuses storage is not handled: a change is not applied, or the page shows its error message. Tabs don't notice each other yet.
- Low otherwise: the sums are tested widely.

## What I noticed
- Already built ahead of its task, because saved bills need it: removing a person unticks them; no shares show while a dish has nobody ticked (T-003 names the dishes); an unreadable saved bill shows the message of REQ-13.c.
- The footer says "until you clear it", but "Clear" only comes with T-005.
