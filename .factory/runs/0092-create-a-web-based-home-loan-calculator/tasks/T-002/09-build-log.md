# The home loan now shows principal against interest as a pie chart

## Why
T-002 (REQ-3.a, REQ-3.b): the home loan showed its totals but no chart.

## Plan
1. Add a `PieChart` component as in the approved prototype: our own SVG and two labelled amounts.
2. Show it between the totals and the estimate sentence, only when there are results.
3. Run all tests, the type check and the build.

## What changed
| File | Change |
| --- | --- |
| `frontend/src/features/calculator/PieChart.tsx` | New. SVG pie with an accessible name, and "Principal" and "Interest" with their amounts as text. Plum and amber, no library |
| `frontend/src/features/calculator/LoanCalculator.tsx` | Shows the chart. The results now carry the amount they were worked out from |

## How it was tested
- Before the change, the 3 tests in `req-3-chart` failed because there was no chart.
- After it, all 16 tests pass, and `npm run build` (with the type check) passes. No unit test added: the acceptance tests cover the labels and when the chart shows.
- In this folder `npm test` exits with 1 although every test passes. Vitest fails to read the empty `package.json` one level above `app/`. The same code copied elsewhere gave 16 passed and exit 0.
- **Not checked:** the browser journey with its accessibility check, and how the chart looks in a real browser. I did not run them.

## Risk
Low. The tests can't see the drawing itself, so a wrong slice size would only show to the eye: at the opening values the plum principal is a little under half (48%).

## What I noticed
The empty `package.json` above `app/` (see above). It is outside what I may change.
