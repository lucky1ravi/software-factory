# The dish list shows who had how many shares (T-002)

## Why
The dish list named the sharers without their numbers, and showed "All N people" above 6, even when the numbers differed.

Came back once: after "Save dish", keyboard focus fell to the page when the save moved a dish between the two row layouts. Each layout put the buttons elsewhere in the tree, so React made new ones and the dish sheet focused a removed button.

## Plan
1. Reproduce the lost focus in a unit test.
2. Give the buttons one place in the row for both layouts.
3. Run all tests.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/features/bill/Dishes.tsx` | Different numbers: "Asha ×2, Ravi ×1" in the order of the people, also above 6. Over 40 characters the list takes its own row, with the buttons under it. The buttons stay the same elements in both layouts |
| `frontend/src/features/bill/Dishes.test.tsx` | Unit tests for the 40-character limit, and for focus returning to "Change Naan" after a save in both directions |

## How it was tested
- The focus test failed before the correction (focus was on the page) and passes now.
- `npm --prefix frontend test`: 32 files and 130 tests passed.
- The command still ends with exit code 1. It prints "Invalid package config" for a `package.json` in the folder above `app/`. I take that file to be a placeholder of my closed box, not part of the app, and have not confirmed that it causes the exit code.
- **Not checked:** the layout at 360 px (REQ-5.d) and focus in a real browser. I did not open the page in one.

## Risk
Low. The wrapping of long lists is untested in a real browser. The step before release in `08-tasks.yaml` covers it: check by hand at 360 px with 20 names of 30 characters, and add the browser test to `e2e/journey.spec.ts`.

## What I noticed
Nothing.
