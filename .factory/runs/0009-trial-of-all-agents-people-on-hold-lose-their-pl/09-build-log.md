# People on hold keep their place

## Why
A customer recalled from hold was served after everyone who had come later. `QueueService.recall` treated held and skipped tokens alike and gave both a new joining time, which is what orders the queue. The user guide and the queue rules already said that a held customer keeps their place.

## Plan
1. In `QueueService.recall`, give only a skipped token a new joining time.
2. Correct the comment on `queuedAt`.
3. Run all tests.

## What changed
| File | Change |
| --- | --- |
| `backend/.../service/QueueService.java` | `recall` resets the joining time only for `SKIPPED` |
| `backend/.../model/QueueToken.java` | Comment on `queuedAt` now matches the behaviour |

## How it was tested
- Before the change, 4 of the 6 acceptance tests failed (REQ-1.a, 1.b, 1.c, 2.b).
- After it, all 37 Java tests pass, the 6 acceptance tests included.
- The API script `tests/api_test.py`, run against the app with the waiting-time service switched off: 191 passed, 0 failed.
- The browser checks (`tests/ui_test.js`) were not run.
- No unit tests added: the acceptance tests cover the one new condition.

## Risk
Low: one condition. A recalled held customer now usually goes to the front of their group, so staff will see them as next. Checked-in appointments still come first. Tokens already recalled before this change keep the later joining time they got then.

## What I noticed
While a customer is on hold, `QueueService.view` estimates their waiting time as if they were at the back of the queue. The customer's page shows that figure, so it can now be too high. I left it as it is.
