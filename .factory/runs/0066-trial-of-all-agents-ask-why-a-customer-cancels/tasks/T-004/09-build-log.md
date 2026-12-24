# A failed cancellation now says what happened (T-004)

## Why
REQ-1.d was missing. A lost connection showed only a passing "Is the backend running?" message, and a refused note or missing HTTPS showed as a passing message outside the question. An answer lost halfway was not handled as a lost connection.

## Plan
1. Mark connection errors in `common.js`, including a lost answer.
2. Lost connection: say it in the question and offer "Reconnect", as in the prototype.
3. Reconnect: read the token again and say its real state.
4. Refused input: show the message in the question and keep the typed text.

## What changed
| File | Change |
| --- | --- |
| `static/js/common.js` | A failed request or a broken answer gives the same error, marked `offline`. All pages use this; the text is unchanged |
| `static/js/customer.js` | Lost connection and refusals shown in the question; Reconnect reads the token and says cancelled, still waiting / on hold / called, or why it can't be cancelled. A question closed while waiting opens again on failure |
| `static/customer.html` | "Reconnect" button, shown instead of "Confirm cancellation" |

## How it was tested
- All Java tests: 75 run, 0 failures. None of them runs the page's JavaScript.
- A throwaway script ran `common.js` and `customer.js` in Node with a fake page and server: request lost, answer lost, still offline on Reconnect, back with the token waiting, cancelled or completed, and a 400. Each showed the expected text, and the note stayed.
- **Not tested in a browser.** A person still has to check both cases there (done-when of T-004): stop the network, confirm, restore it, press Reconnect; and send a reason over plain HTTP with HTTPS required.
- No unit tests added: the app has no test setup for page scripts.

## Risk
Low; only the page changed. If the answer was lost and the customer presses "Keep my token" or closes the question instead of "Reconnect", no message says it was cancelled; the token leaves "My tokens" at the next refresh (every 15 seconds). The prototype behaves the same way with these buttons.

## What I noticed
A server error without a clear outcome (such as 502 or 504 from a proxy) shows its message in the question, and the token is not read again. Confirming again is safe: a token already cancelled answers 409.
