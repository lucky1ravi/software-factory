# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 22 of 22 passed
- Tests that the Builder never saw: 2 of 2 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-01-add.test.tsx: [REQ-1.a] a task without a date is listed as not done, with no date | passed |
| req-01-add.test.tsx: [REQ-1.b] a date in the past is accepted and listed | passed |
| req-01-add.test.tsx: [REQ-1.c] an empty title is refused with a message | passed |
| req-01-add.test.tsx: [REQ-1.d] 201 characters are refused, and the typed text stays | passed |
| req-02-done.test.tsx: [REQ-2.a] an open task marked done shows as done | passed |
| req-02-done.test.tsx: [REQ-2.b] a done task marked not done is open again with the same title and date | passed |

## Failed tests

None
