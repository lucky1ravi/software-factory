# Security review: Remove dishes and name the unshared ones (T-003)

## In short
The change is safe, and I found no threat in it. It removes a dish from the bill on the person's own phone and shows dish names as plain text, without any new network call, log or way to store data. I read the code but didn't run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/bill/BillPage.tsx` | The dish list may now change the bill, through the same save as people and dishes use | None: only the person holding the phone, on their own bill |
| `frontend/src/features/bill/Dishes.tsx` | A new "Remove" button for each dish, with the dish name in its label | None: React shows the name as text, and the 300 ms pause covers quick second taps |
| `frontend/src/features/bill/People.tsx` | The 300 ms pause moves into a shared hook | None: same rule as before |
| `frontend/src/features/bill/Result.tsx` | The message names the dishes with nobody ticked | None: typed text is shown as text, to the same person |
| `frontend/src/features/bill/bill.ts` | A new function that removes the dish at one place in the list | None: changes only the bill in memory |
| `frontend/src/features/bill/useRemovePause.ts` | The shared 300 ms pause, one for each list | None: keeps and sends no data |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- Dish names reach the page only as React text, both in the message and in the button labels.
- The dish sheet makes the page behind it `inert`, so a dish can't be removed while the sheet holds its place in the list.
- A second "Remove" tap within 300 ms is ignored, so a double tap doesn't delete the next row for good.
