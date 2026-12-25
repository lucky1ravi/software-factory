# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 44 of 46 passed
- Tests that the Builder never saw: 1 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-07-past-due.test.tsx: [REQ-7.a] an open task due yesterday is marked as past due | passed |
| req-07-past-due.test.tsx: [REQ-7.b] a task due today, one without a date and a done old one are not marked | passed |
| req-07-past-due.test.tsx: [REQ-7.c] the mark goes when the task is done or its date moves to today | passed |
| req-07-past-due.test.tsx: [REQ-7.d] after the date changes, returning to the page marks the task | passed |

## Failed tests

None
