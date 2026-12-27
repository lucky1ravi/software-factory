# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 213 of 213 passed
- Tests that the Builder never saw: 5 of 5 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| confirm-req9.test.tsx: [REQ-9.a] Deactivate asks first, and nothing happens yet | passed |
| confirm-req9.test.tsx: [REQ-9.b] the confirmation's Deactivate deactivates that user | passed |
| confirm-req9.test.tsx: [REQ-9.c] Cancel closes the confirmation and changes nothing | passed |
| confirm-req9.test.tsx: [REQ-9.d] pressing Deactivate twice in the confirmation sends it once | passed |
| confirm-req9.test.tsx: [REQ-9.e] without a connection the page says saving failed, and she stays active | passed |
| confirm-req9.test.tsx: [REQ-9.g] the search stays after Cancel and after Deactivate | passed |
| long-name-req6.test.tsx: [REQ-6.c] the confirmation shows a very long name in full, with both buttons | passed |

## Failed tests

None
