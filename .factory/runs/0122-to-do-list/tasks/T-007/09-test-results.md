# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 82 of 82 passed
- Tests that the Builder never saw: 1 of 1 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-10-not-saved.test.tsx: [REQ-10.a] with full storage, adding says it was not saved and keeps the typed text | passed |
| req-10-not-saved.test.tsx: [REQ-10.b] with blocked storage, the message shows and title and date stay in the form | passed |
| req-10-not-saved.test.tsx: [REQ-10.c] tasks that can't be read: the page says so and leaves the data | passed |
| req-10-not-saved.test.tsx: [REQ-10.d] tasks that can't be read: adding is refused and the data stays | passed |
| req-15-name.test.tsx: [REQ-15.a] the heading and the browser tab read "To-do list" | passed |
| req-15-name.test.tsx: [REQ-15.b] a refused title and a failed save are told in English | passed |

## Failed tests

None
