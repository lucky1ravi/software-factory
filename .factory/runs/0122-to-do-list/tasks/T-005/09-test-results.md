# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 55 of 55 passed
- Tests that the Builder never saw: 4 of 4 passed
- Hidden tests that run again with a later task: 1

## Acceptance tests

| Test | Result |
| --- | --- |
| req-05-views.test.tsx: [REQ-5.a] Open and Done show only their own tasks, and All shows both | passed |
| req-05-views.test.tsx: [REQ-5.b] an empty Done view says there are no tasks to show | passed |
| req-05-views.test.tsx: [REQ-5.c] a task marked done in the Open view leaves it and appears under Done | passed |
| req-06-open-count.test.tsx: [REQ-6.a] every view shows 3 open | passed |
| req-06-open-count.test.tsx: [REQ-6.b] marking the only open task done shows 0 open | passed |

## Failed tests

None
