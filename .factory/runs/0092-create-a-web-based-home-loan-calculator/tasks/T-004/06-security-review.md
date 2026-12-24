# Security review: T-004, affordability calculator and messages for wrong entries

## In short
The change is safe as far as reading the code shows, and I found no threat. It runs only in the browser, and it adds no call, storage, cookie or outside file. The part of the address after `#` only picks one of two fixed calculators, and typed text is never put into a message or a link. I ran no code or tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/App.tsx` | Reads the part of the address after `#` and adds links between the calculators | None: compared exactly with fixed names, anything else opens the home loan |
| `frontend/src/features/calculator/AffordCalculator.tsx` | New screen that shows the loan an instalment pays for | None: shows a number worked out from checked entries |
| `frontend/src/features/calculator/CalculatorFrame.tsx` | Shared layout and fixed wording | None: shows only what the calculators pass in, as ordinary React content |
| `frontend/src/features/calculator/EntryField.tsx` | Shows a message by a wrong field | None: the message holds fixed text and limits from the settings, not the typed text |
| `frontend/src/features/calculator/LoanCalculator.tsx` | Uses the shared layout and entry handling | None: results still show only when every entry is right |
| `frontend/src/features/calculator/useEntries.tsx` | Holds and checks the entries of one calculator | None: kept only in the memory of the page |
| `frontend/src/index.css` | One new colour | None: only the look |
| `frontend/src/loan/calculate.ts` | New formula for the loan an instalment pays for | None: the rate is at least 5%, so it never divides by zero |
| `frontend/src/loan/check.ts` | The instalment takes commas like the amount, and new message texts | None: digits and both limits are still checked |
| `frontend/src/loan/settings.ts` | Adds the limits and opening values for affordability | None: fixed values |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (Low, and the threat model says no fix is needed) |

## Handled well
- The address is only matched against the calculators' names in `App.tsx`. It is never shown on the page or used as an entry.
- A result exists only when every entry of that calculator passes `readEntry`, in `useEntries.tsx`.
- Entries stay in memory only. No storage, cookie or request was added.
- The security header in `infra/web.tf`, which lets the page load and send only to itself, is untouched.
