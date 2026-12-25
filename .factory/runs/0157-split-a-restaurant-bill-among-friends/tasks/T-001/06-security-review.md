# Security review: Add friends and see who pays what (T-001)

## In short
The change is safe: names are shown only as text, the saved bill is checked when it's read, and the new code makes no network call. There is no High or Medium threat; the one Low point is the older, looser browser policy, which is already on the release list. This review is from reading the code; I ran no tests or build.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `frontend/src/App.tsx` | Shows the bill page instead of the placeholder, still inside the error boundary | None: no new way in |
| `frontend/src/features/bill/BillPage.tsx` | Opens the saved bill and saves each change | None: only this phone's own data, fixed texts |
| `frontend/src/features/bill/People.tsx` | Fields to add and rename friends, and a button to remove them | None: names are limited to 30 characters and shown only as text |
| `frontend/src/features/bill/Result.tsx` | Shows names and amounts | None: shown only as text |
| `frontend/src/features/bill/bill.ts` | Rules for names and changes to the bill | None: no data leaves the page |
| `frontend/src/features/bill/billStore.ts` | New place for data: local storage entry `bill-splitter.bill` | None: only on the phone, as required; checked when read |
| `frontend/src/features/bill/sums.ts` | Works out totals and shares | None: at most 100 dishes and 20 people, so it can't stall the page |
| `frontend/src/features/welcome/Welcome.tsx` | Deleted placeholder | None: held no logic |
| `frontend/src/index.css` | Layout and colours | None: no outside files, fonts or `data:` addresses |

## Threats

### 1. Low: The released browser policy still allows more than the design (old)
- Where: `infra/web.tf`
- Line: `content_security_policy = "default-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"`
- Kind: See data
- How: This was there before, and the change doesn't touch it. The page now holds friends' names, and this policy has no `connect-src 'none'`, so it wouldn't block a call to the page's own address. The new code makes no such call, so it would take a second mistake.
- Fix: Set the policy from the design before release, as `08-tasks.yaml` already lists under `before_release`.
- Test: Given the released page, when a script on it tries to call any address, then the browser blocks the call.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |

## Handled well
- Names go into the page only through React text and attributes, with no raw HTML.
- `billStore.ts` is the only product code that touches local storage, and it checks types, limits, unique ids and sharers before using a saved bill.
- Saved text that is unreadable is left as it is until the person makes a change, and nothing from it is logged or shown.
