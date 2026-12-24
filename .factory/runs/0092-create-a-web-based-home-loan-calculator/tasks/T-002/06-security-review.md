# Security review: Pie chart of principal against interest (T-002)

## In short
The change is safe: I found no threat in it. The chart is drawn from numbers that have already passed the entry check, React writes its labels as plain text, and it sends, stores and logs nothing. I read the code but ran no tests or build.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/calculator/LoanCalculator.tsx` | The results now also carry the checked amount, and the chart is shown with them | None: the chart shows only when all three entries are right |
| `frontend/src/features/calculator/PieChart.tsx` | A new SVG chart with two labelled amounts | None: only the user's own checked numbers and fixed text, with no raw HTML, links or outside files |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. It is Low (hosting bill), and no fix was required |

## Handled well
- The chart is built inside `results &&`, so a wrong entry shows no chart and no old figures.
- The chart is our own SVG, and the change adds no chart library or other package.
- Labels are put in as React text and attributes, never as raw HTML.
