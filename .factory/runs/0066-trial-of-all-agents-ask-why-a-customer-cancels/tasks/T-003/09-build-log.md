# Customers can add a note when they cancel (T-003)

## Why
The cancel question took a reason only. There was no note, and a reason was accepted over plain HTTP.

## Plan
1. Take `note` in the cancel call; check the length in the service, count code points, treat only spaces as none.
2. Save it with the cancellation, and log who saved it when there is a reason or a note.
3. Refuse a reason or note without HTTPS unless switched off; read the proxy's forwarded protocol.
4. Add the text box, counter and "too long" message to the question.

## What changed
| File | Change |
| --- | --- |
| `Requests.java`, `CustomerController.java` | The call takes `note`; 400 for a reason or note without HTTPS |
| `QueueService.java`, `CancellationService.java` | Note is checked (200 characters, fixed message), saved and logged without its text |
| `application.yml` | `app.require-https-for-reasons` (default `true`), `server.forward-headers-strategy: native` |
| `customer.html`, `customer.js` | Note box with "n / 200 characters", message for a long note |
| `ForwardedHttpsTest.java` | New unit test |

## How it was tested
Before the change, 13 of the 33 acceptance tests failed, on the missing note and HTTPS check. Now all 67 tests of the app pass, including `ForwardedHttpsTest`: with a real server, a reason gets past the check only with `X-Forwarded-Proto: https`.

**Not checked:** the page in a browser (only its script's syntax), the Compose try over plain HTTP, and `tests/api_test.py` and `tests/ui_test.js`.

## Came back: two missing start-up lines, now added
A person added the `APP_REQUIRE_HTTPS_FOR_REASONS` line to `run-local.sh` (default `false`) and to `docker-compose.yml` (default `true`); I changed no code. I checked that both lines are as the design says, that the script's syntax is fine, that the Compose file reads, and that all 67 tests here pass.

**Still to check by a person**, because the app was not started with these files (my own start-up check was stopped by a permission limit):
- `./run-local.sh`, then cancel with a reason at http://localhost:8080: accepted.
- `docker compose up --build`: a reason over plain HTTP gets 400. With `APP_REQUIRE_HTTPS_FOR_REASONS=false` in front, it is accepted.

## Risk
- Over plain HTTP, a reason or note is now refused by default. Cancelling without them still works.
- `native` believes the forwarded protocol only from a proxy on a private address (as an AWS load balancer has). Behind a proxy on a public address, every reason would get 400.
- A refused note or HTTP request shows as a pop-up message; the question stays open. Showing it inside the question is T-004.

## What I noticed
- The third line listed under `first` in `08-tasks.yaml` is still not in `tests/ui_test.js`, which I may not change. Its "customer cancel via UI" check doesn't press the new confirm button, so it can't pass until a person replaces that line.
- A test meant to be hidden is in the folder (`acceptance/heldout/`). I did not open it; it ran with the other tests.
