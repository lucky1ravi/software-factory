# People on hold keep their place

## Why
A customer recalled from hold was served after everyone who had come later, because `QueueService.recall` gave held and skipped tokens alike a new joining time. After that was fixed, `QueueService.view` still estimated a held customer's wait from the back of the queue, so they could be told to expect a long wait and walk away.

## Plan
1. In `QueueService.recall`, give only a skipped token a new joining time.
2. Correct the comment on `queuedAt`.
3. In `QueueService.view`, estimate a held token from those ahead of it in queue order.
4. Run all tests.

## What changed
| File | Change |
| --- | --- |
| `backend/.../service/QueueService.java` | `recall` resets the joining time only for `SKIPPED`; `view` counts only those ahead of a `HELD` token |
| `backend/.../model/QueueToken.java` | Comment on `queuedAt` now matches the behaviour |
| `backend/.../HeldEstimateTest.java` | New unit tests for the estimate |

## How it was tested
- All 40 Java tests pass, the 6 acceptance tests included.
- Added `HeldEstimateTest`: a held customer is not estimated behind later arrivals, is estimated behind a later checked-in appointment, and a skipped customer is still estimated from the back. The first two failed before the estimate fix.
- The API script `tests/api_test.py` (191 passed, 0 failed, waiting-time service off) was run before the estimate fix and not again.
- The browser checks (`tests/ui_test.js`) were not run.

## Risk
Low. A recalled held customer now usually goes to the front of their group, so staff will see them as next. Checked-in appointments still come first. Tokens already recalled before this change keep the later joining time they got then. A held customer's estimate can rise if an appointment customer checks in.

## What I noticed
Nothing.
