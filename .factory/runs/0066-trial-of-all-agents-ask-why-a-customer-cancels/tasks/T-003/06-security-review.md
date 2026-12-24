# Security review: add a note, accepted only safely (T-003)

## In short
The change is safe, with no High or Medium threat. The server checks the note's length and who owns the token, no answer or log statement in the code holds the note, and the HTTPS check is on by default. One Low point about the forwarded protocol is worth knowing before going live.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/smartqueue/service/CancellationService.java` | Checks the note's length with a fixed message, saves the note, and records who saved a note without its text | None: the note is only written, never read back |
| `backend/src/main/java/com/smartqueue/service/QueueService.java` | Passes the note into the cancelling transaction | None: saved only after the ownership check, and only for a customer |
| `backend/src/main/java/com/smartqueue/web/CustomerController.java` | Refuses a reason or note that comes without HTTPS, before anything changes | 1 |
| `backend/src/main/java/com/smartqueue/web/Requests.java` | The cancel body also takes a note | None: no validation annotation that would log the text |
| `backend/src/main/resources/application.yml` | Reads the forwarded protocol, and requires HTTPS by default | 1 |
| `backend/src/main/resources/static/customer.html` | A note field, a character count and an error line | None: fixed markup |
| `backend/src/main/resources/static/js/customer.js` | Sends the note and shows its length | None: written to the page only with `textContent`, and not kept in the browser's storage |

## Threats

### 1. Low: A caller on a private address can claim to have used HTTPS
- Where: `backend/src/main/resources/application.yml`
- Line: `forward-headers-strategy: native     # trust X-Forwarded-Proto from a proxy on a private address`
- Kind: Fake identity
- How: A script on the local network, or one that reaches the app through Docker's own network, sends `X-Forwarded-Proto: https` over plain HTTP, and its reason or note is accepted. It can do this only with its own account and token, so only its own text travels unprotected. The app's page doesn't send this header.
- Fix: No code change. The going-live notes in `docs/` should say that the proxy overwrites `X-Forwarded-Proto`, has a private address, and is the only way to reach port 8080.
- Test: Given a live installation, when a client sends a reason over plain HTTP with `X-Forwarded-Proto: https`, then it is not accepted.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change: accepted as the requirements decided it (counts for each branch) |
| 2 | Not part of this change: accepted as the requirements decided it (tokens are counted, not people) |
| 3 | Not part of this change: deletion waits for an agreed date, and nothing in the app updates or deletes these rows |
| 4 | Not part of this change: a going-live condition for the notes in `docs/` |

## Handled well
- A reason or note is saved only after the server has checked that the token belongs to the signed-in customer, inside the queue lock and the same transaction.
- `QueueToken` has no link to the note, so token answers and live updates can't carry it.
- The length refusal is a fixed message that never repeats the note.
- The HTTPS check is on by default in the code, in `application.yml` and in `docker-compose.yml`. Only `run-local.sh` turns it off.
