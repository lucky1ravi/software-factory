# Security review: Clear the bill (T-005)

## In short
The change is safe: I found no security hole in it. "Clear" asks first, checks for another tab before it removes the saved entry, and never says the bill is cleared when the removal is refused. I read the code but ran no tests and built no page.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/features/bill/BillPage.tsx` | A "Clear" button; after the confirmation the page checks for another tab, erases, and is built anew with an empty bill | None: nothing typed or open survives to write the old bill back |
| `frontend/src/features/bill/ClearDialog.tsx` | New confirmation dialog with fixed texts | None: shows no entered data, and focus starts on the dialog, not on "Yes" |
| `frontend/src/features/bill/billStore.ts` | New `clearBill`, which removes the one storage entry | None: removes only its own key, and reports a refusal |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (AWS roles; listed under `before_release` in `08-tasks.yaml`) |
| 2 | Not part of this change (budget alert; listed under `before_release` in `08-tasks.yaml`) |

## Handled well
- `clear` calls `isCurrent` first, so a tab that is behind takes over the newer bill instead of erasing it.
- After a clear in one tab, an older tab notices it at its next change, drops the change and writes nothing back.
- A refused removal gives "could not be erased", never "The bill is cleared".
- The whole page gets a new key after a clear, so open forms and half-typed text are thrown away.
- `billStore.ts` is still the only app code, apart from tests, that my search found using local storage.
