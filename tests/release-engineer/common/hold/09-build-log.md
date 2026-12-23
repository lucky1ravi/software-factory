# A customer recalled from hold keeps their place

## Why
Recalling a held customer put them behind everyone who had arrived in the meantime. `QueueService.recall` gave held and skipped tokens the same new joining time (`queuedAt`), and the queue is ordered by that time.

## Plan
1. In `recall`, set a new joining time only for skipped tokens.
2. Correct the comment on `queuedAt`.
3. Run all Java tests.

## What changed
| File | Change |
| --- | --- |
| `backend/.../service/QueueService.java` | `recall` resets `queuedAt` only when the token is SKIPPED |
| `backend/.../model/QueueToken.java` | Comment on `queuedAt` now matches the behaviour |

## How it was tested
- Before the change, the acceptance tests had 4 failures (REQ-1.a to 1.d), as the plan says. The 2 skip tests passed.
- After it, all 37 Java tests pass, including those 6.
- I added no unit tests: the acceptance tests cover the one condition.
- I did not run `tests/api_test.py` or `tests/ui_test.js`.

## Risk
Low: one condition. A held customer who is recalled is now often next in line, so another counter can call them at once. Staff should recall only when the customer is back.

Customers who were recalled before this change keep the later place they were given.

## What I noticed
- While a token is on hold, the customer's page shows an estimated wait as if they would join at the end of the queue (`QueueService.view`). That now overstates the wait. I left it, as the task is about the order of calls. It would be worth a follow-up.
