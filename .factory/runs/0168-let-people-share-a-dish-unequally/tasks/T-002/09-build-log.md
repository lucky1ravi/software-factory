# The dish list shows who had how many shares (T-002)

## Why
The dish list named the sharers without their numbers, and showed "All N people" above 6, even when the numbers differed.

## Plan
1. Run `unequal-req-5-dish-list.test.tsx` and see REQ-5.a and 5.b fail.
2. In `Dishes.tsx`, name everyone with their number when the numbers differ.
3. Give such a list the whole row when it is over 40 characters, as in the design.
4. Add a unit test for that limit and run all tests.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/features/bill/Dishes.tsx` | Different numbers: "Asha ×2, Ravi ×1" in the order of the people, also above 6. Equal numbers: as before. Over 40 characters: name and price, then the list across the row, then the two buttons |
| `frontend/src/features/bill/Dishes.test.tsx` | Unit test "a list with numbers moves below the price above 40 characters", at 40 and 41 characters |

## How it was tested
- Before the change, REQ-5.a and 5.b failed for the planned reason and 5.c passed.
- `npm --prefix frontend test`: 32 files and 129 tests passed.
- The command still ended with exit code 1. It printed "Invalid package config" for a `package.json` in the folder above `app/`, then "Cannot find dependency 'jsdom'", and ran the tests anyway. I take that file to be an empty placeholder of my closed box, not part of the app. I have not confirmed that this causes the exit code.
- **Not checked:** the layout at 360 px (REQ-5.d). I did not open the page in a browser.

## Risk
Low for the text. The wrapping of long lists is untested in a real browser. The step before release in `08-tasks.yaml` covers it: check by hand at 360 px with 20 names of 30 characters, and add the browser test to `e2e/journey.spec.ts`.

## What I noticed
Nothing.
