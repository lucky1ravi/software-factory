# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 35 of 35 passed
- Tests that the Builder never saw: 1 of 1 passed
- Hidden tests that run again with a later task: 1

## Acceptance tests

| Test | Result |
| --- | --- |
| req-03-change.test.tsx: [REQ-3.a] a new title and date are listed, and a done task stays done | passed |
| req-03-change.test.tsx: [REQ-3.b] an emptied title is not saved, and the page says a title is needed | passed |
| req-03-change.test.tsx: [REQ-3.c] a cancelled change leaves the task as it was | passed |
| req-08-order.test.tsx: [REQ-8.a] the order is yesterday, tomorrow, no date | passed |
| req-08-order.test.tsx: [REQ-8.b] changing the older of two tasks with one date does not move it up | passed |

## Failed tests

None
