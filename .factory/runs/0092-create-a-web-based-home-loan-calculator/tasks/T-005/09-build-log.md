# Car loan and personal loan can now be calculated

## Why
The app had only the home loan and Affordability. REQ-6 and REQ-7 were not built yet.

## Plan
1. Add car loan and personal loan to the list of calculators, with the limits from the requirements.
2. Reuse the home loan's screen for both.
3. Run all tests and the build.

## What changed
| File | Change |
| --- | --- |
| `app/frontend/src/loan/settings.ts` | Two new calculators: car (₹1,00,000 to ₹50,00,000, 5–20%, 1–7 years, opens with ₹8,00,000, 9.5%, 5 years) and personal (₹50,000 to ₹40,00,000, 8–30%, 1–5 years, opens with ₹5,00,000, 14%, 3 years). Order: home, car, personal, affordability |

The slider steps (₹10,000 for car, ₹5,000 for personal, 0.05% for rates, 1 year) are those of the prototype.

## How it was tested
- Before the change, 8 tests failed because there was no car or personal loan to choose.
- After it, all 45 tests in 17 files pass, including the 2 in `acceptance/heldout/`. `npm run build` passes.
- Not run: the browser journey in `app/e2e` with its accessibility check, and the look at phone width. The new screens reuse the home loan's parts, with four links in the top bar.
- No unit tests added: the change is data only.

## Risk
Low. A wrong limit or step would show under the slider and in the message by the field.

## What I noticed
Nothing.
