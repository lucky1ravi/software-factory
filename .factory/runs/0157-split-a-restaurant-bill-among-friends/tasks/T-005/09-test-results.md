# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 99 of 99 passed
- Tests that the Builder never saw: 5 of 5 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-14-clear.test.tsx: [REQ-14.a] Clear and confirm erases everything, also after reopening | passed |
| req-14-clear.test.tsx: [REQ-14.b] Clear and cancel changes nothing | passed |
| req-14-clear.test.tsx: [REQ-14.c] after a clear in another tab, a change shows the empty bill and nothing returns | passed |
| req-15-nothing-sent.test.tsx: [REQ-15.a] entering, changing and clearing a bill makes no network request | passed |
| req-15-nothing-sent.test.tsx: [REQ-15.b] opening a saved bill makes no network request | passed |
| req-16-offline.test.tsx: [REQ-16.a] without a connection, adding, removing, working out shares and clearing still work | passed |
| req-16-offline.test.tsx: [REQ-16.b] a change made without a connection is still there when the connection returns | passed |

## Failed tests

None
