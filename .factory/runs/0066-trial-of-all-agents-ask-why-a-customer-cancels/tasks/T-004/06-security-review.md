# Security review: say what happened when a cancellation fails (T-004)

## In short
The change is safe: it only alters how the customer's page reacts to a failed cancellation, and adds no server call, stored data or log. Text put into the page is escaped or comes from a fixed list, and reading the token again uses a call that refuses other customers' tokens. This review comes from reading the code, and nothing was run.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/resources/static/customer.html` | A new "Reconnect" button in the cancel question | None: a fixed button with no data in it |
| `backend/src/main/resources/static/js/common.js` | A connection lost while the answer is read is now marked as offline, like a failed request | None: the handling of 401 and of error answers is as before |
| `backend/src/main/resources/static/js/customer.js` | Shows refusals in the open question, and after a lost connection reads the token again and says its state | None: server text goes in as plain text, the token code is escaped, and "Reconnect" only reads |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |

## Handled well
- The error message is written with `textContent` in `customer.js`, so a server answer can't run as code.
- The two new messages built as HTML pass the token code through `SQ.esc`, and the state word comes from the fixed list `STILL`. This covers the two new findings in `09-security-scan.md`.
- "Reconnect" reads `GET /api/customer/tokens/{id}`, where the server checks that the token is the customer's own. It sends no reason or note again.
- An error that arrives late for an earlier question doesn't reopen or change the question about another token (`token !== cancelToken`).
