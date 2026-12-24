# Security review: cancel with a reason and see today's counts (T-002)

## In short
I found no new security hole in this change: the server checks who owns the token and who may see the counts, and nothing a person typed reaches a page or a log unprotected. A reason is still accepted without HTTPS, because that check belongs to T-003 (REQ-4.c), so T-002 alone shouldn't go to real customers.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/smartqueue/repo/TokenCancellationRepository.java` | A count query, limited to one organization, with bound values | None: returns only numbers, for the organization it is given |
| `backend/src/main/java/com/smartqueue/service/CancellationService.java` | Saves the reason and who saved it, and builds today's counts | None: only fixed reason codes are accepted, and the refusal doesn't repeat the input |
| `backend/src/main/java/com/smartqueue/service/QueueService.java` | A customer's own cancellation saves a row in the same transaction | None: saved only after the owner and state checks, inside the queue lock |
| `backend/src/main/java/com/smartqueue/web/AdminController.java` | New counts call. Staff-side cancelling loses the outer transaction | None: admin role only, organization taken from the signed-in account, ownership check unchanged |
| `backend/src/main/java/com/smartqueue/web/CustomerController.java` | The cancel call takes an optional reason | None: customer role only, another customer's token is still refused |
| `backend/src/main/java/com/smartqueue/web/Requests.java` | New body with one text field | None: checked against the fixed list in the service |
| `backend/src/main/resources/application.yml` | Time zone for "today" | None: no secret and no protection changed |
| `backend/src/main/resources/static/css/app.css` | Nothing, only the layout | None: style only |
| `backend/src/main/resources/static/customer.html` | The question with the notice | None: fixed text |
| `backend/src/main/resources/static/js/admin.js` | Shows the counts for each branch | None: branch name and date are escaped, the rest is fixed labels and numbers |
| `backend/src/main/resources/static/js/common.js` | Errors carry the HTTP status | None: only a number that the browser sets is added |
| `backend/src/main/resources/static/js/customer.js` | Sends the reason and explains a refusal | None: the token code is escaped and the explanation comes from a fixed list |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | No fix agreed: accepted as it is (REQ-7). The counts are limited to `u.orgId()` in `backend/src/main/java/com/smartqueue/web/AdminController.java` |
| 2 | No fix agreed: accepted as it is (REQ-7, REQ-9) |
| 3 | Not part of this change: deletion waits for an agreed date. The change adds no update or deletion of log rows |
| 4 | Not part of this change: a going-live condition for `docs/` |

## Handled well
- The counts call takes no organization or branch number from the caller.
- A reason is saved only for a customer's own token, after the owner and state checks, in the same transaction and inside the queue lock.
- An unknown reason gets a fixed message that doesn't repeat what was sent.
- Staff-side cancelling still checks that the token belongs to the caller's organization and writes no cancellation row.
