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

## Came back: two missing lines, still open
`run-local.sh` and `docker-compose.yml` are outside the files I may change, so I did not edit them and no code changed. Until somebody adds these lines, the fault stays. I tried them on copies (shell syntax and YAML are fine; the app was not started).

In `app/run-local.sh`, after `cd "$(dirname "$0")"`:

    export APP_REQUIRE_HTTPS_FOR_REASONS="${APP_REQUIRE_HTTPS_FOR_REASONS:-false}"

In `app/docker-compose.yml`, under backend > environment, after `APP_TIMEZONE`, with the same indent:

    APP_REQUIRE_HTTPS_FOR_REASONS: ${APP_REQUIRE_HTTPS_FOR_REASONS:-true}

## Risk
- Over plain HTTP, a reason or note is now refused by default. Cancelling without them still works.
- `native` believes the forwarded protocol only from a proxy on a private address (as an AWS load balancer has). Behind a proxy on a public address, every reason would get 400.
- A refused note or HTTP request shows as a pop-up message; the question stays open. Showing it inside the question is T-004.

## What I noticed
- The three lines listed under `first` in `08-tasks.yaml` are not in `docker-compose.yml`, `run-local.sh` or `ui_test.js`, and I may not change those files. Until they are added: a local run with `run-local.sh` over HTTP refuses reasons and notes unless `APP_REQUIRE_HTTPS_FOR_REASONS=false` is set; Compose doesn't pass that setting on; and the UI test doesn't press the confirm button.
- A test meant to be hidden is in the folder (`acceptance/heldout/`). I did not open it; it ran with the other tests.
