# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 96 of 96 passed
- Tests that the Builder never saw: 2 of 2 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-04-delete.test.tsx: [REQ-4.a] a confirmed delete removes the task from every view, also after a reload | passed |
| req-04-delete.test.tsx: [REQ-4.b] a cancelled delete leaves the task unchanged | passed |
| req-14-keyboard.test.tsx: [REQ-14.a] add, change, mark, filter and delete can all be done by keyboard | passed |
| req-14-keyboard.test.tsx: [REQ-14.b] after cancelling the delete question, the keyboard is still on that task | passed |
| req-17-double-tap.test.tsx: [REQ-1.a] the second click of a double click does not delete the task | passed |
| req-17-double-tap.test.tsx: [REQ-1.b] a second tap that the phone counts as a single one does not delete the task | passed |
| req-18-delete-on-purpose.test.tsx: [REQ-2.a] after a double tap, a press on purpose still deletes the task | passed |
| req-18-delete-on-purpose.test.tsx: [REQ-2.b] one press on Delete task, after reading the question, deletes the task | passed |

## Failed tests

None
