# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 192 of 192 passed
- Tests that the Builder never saw: 3 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req8-limit-reached.test.tsx: the booking limit in the booking box > [REQ-8.a] staff with 3 bookings are told at once, and Book can't be pressed | passed |
| req8-limit-reached.test.tsx: the booking limit in the booking box > [REQ-8.b] the manager with 3 bookings is told the same | passed |
| req8-limit-reached.test.tsx: the booking limit in the booking box > [REQ-8.c] with 2 bookings to come there is no message, and booking works | passed |
| req8-limit-reached.test.tsx: the booking limit in the booking box > [REQ-8.e] a third booking made in another window: Book is refused by the server | passed |

## Failed tests

None
