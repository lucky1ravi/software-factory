# Security review: Work out a home loan on the page (T-001)

## In short
The change is safe: I found no High, Medium or Low threat in it. It works only in the browser's memory, shows typed text only back to the person who typed it, and adds no request, storage, log or package. I read the code and did not run it.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/public/favicon.svg` | Only the fill colour. The file is not in the task's list of files | None: no script or outside link |
| `frontend/src/App.tsx` | Shows the heading, the home loan calculator and a fixed sentence | None: fixed text only |
| `frontend/src/features/calculator/EntryField.tsx` | New text field and slider for each entry, with autocomplete off | None: React shows the text as a field value, never as code |
| `frontend/src/features/calculator/LoanCalculator.tsx` | Holds the entries in memory and shows the results | None: results come only from checked numbers |
| `frontend/src/features/welcome/Welcome.tsx` | Deleted placeholder | None: nothing protective removed |
| `frontend/src/index.css` | Colours and base styles | None: loads no outside file or font |
| `frontend/src/loan/calculate.ts` | New loan formula | None: the limits keep the rate and length above zero |
| `frontend/src/loan/check.ts` | New check of typed text: digits only, then the limits | None: refuses anything that is not a number within the limits |
| `frontend/src/loan/format.ts` | Indian digit grouping and the rupee sign | None: takes numbers only |
| `frontend/src/loan/settings.ts` | Fixed limits and opening values | None: no secret or private data |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change. It is Low, the design asks for no fix, and the hosting files are not in the patch |

## Handled well
- Entries live only in React state. A search of `frontend/src` found no storage, cookie, request or console call.
- `readEntry` checks the shape and the limits before any calculation, and a wrong entry gives no result.
- Fields have `autoComplete="off"` and are filled from the opening values, so keep both.
- The security header in `infra/web.tf` is unchanged and lets the page load only its own files.
