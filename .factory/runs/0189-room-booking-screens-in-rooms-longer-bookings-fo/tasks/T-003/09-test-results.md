# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 165 of 165 passed
- Tests that the Builder never saw: 1 of 1 passed
- Hidden tests that run again with a later task: 7

## Acceptance tests

| Test | Result |
| --- | --- |
| req5-only-with-screen.test.tsx: only rooms with a screen > [REQ-5.a] ticked, only the room with a screen is shown, with its bookings and free times | passed |
| req5-only-with-screen.test.tsx: only rooms with a screen > [REQ-5.b] unticked, all rooms are shown again | passed |
| req5-only-with-screen.test.tsx: only rooms with a screen > [REQ-5.c] says when no room has a screen | passed |
| req5-only-with-screen.test.tsx: only rooms with a screen > [REQ-5.d] with no rooms at all it says No rooms yet, also when ticked | passed |
| req5-only-with-screen.test.tsx: only rooms with a screen > [REQ-5.e] when loading fails, nothing is shown as free | passed |
| req6-how-long.test.tsx: how long the tick lasts > [REQ-6.a] the tick stays when another day is picked | passed |
| req6-how-long.test.tsx: how long the tick lasts > [REQ-6.b] the tick is off after the page is loaded again | passed |
| req6-how-long.test.tsx: how long the tick lasts > [REQ-6.c] the tick is off after leaving the Rooms screen and coming back | passed |

## Failed tests

None
