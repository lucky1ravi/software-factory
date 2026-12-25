# Security review: Add and change dishes (T-002)

## In short
The change is safe: I found no new hole. Typed names are shown only as text, a dish is checked before it's saved by rules that match those for reading the saved bill, and nothing is sent or logged. I read the code but ran no tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/bill/BillPage.tsx` | Opens the dish form, saves the dish, and blocks the page behind the form | None: saves only to the phone, through the bill store |
| `frontend/src/features/bill/DishSheet.tsx` | New fields for the dish name, price and who shared it | None: checked before saving, shown as text |
| `frontend/src/features/bill/Dishes.tsx` | New list of dishes, with the limit of 100 | None: names are shown only as text |
| `frontend/src/features/bill/People.tsx` | Nothing, only shares its icon with the dish list | None: the icon paths are fixed in the code |
| `frontend/src/features/bill/bill.ts` | Entry rules for a dish, and adding or replacing it | None: same limits as when the saved bill is read |
| `frontend/src/features/bill/sums.ts` | Turns a typed price into paise | None: a simple pattern, and too large amounts are refused |
| `frontend/src/index.css` | Nothing, only the look of the tick buttons | None: no outside files or `data:` addresses |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- Dish and person names go into the page and into `aria-label` through React, which shows them as text.
- A price is worked out digit by digit and must lie between 1 and `MAX_PRICE` paise before it's saved.
- Only `billStore.ts` touches local storage in the app's code, and it checks the saved text when the page opens.
