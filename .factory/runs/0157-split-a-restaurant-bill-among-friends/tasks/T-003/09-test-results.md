# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 57 of 57 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-06-remove-dish.test.tsx: [REQ-6.a] a removed dish is gone and only the other one is counted | passed |
| req-06-remove-dish.test.tsx: [REQ-6.b] after the last dish is removed no shares are shown and the page asks for a dish | passed |
| req-12-nobody.test.tsx: [REQ-12.a] with a dish that nobody shared, no shares are shown and the dish is named | passed |
| req-12-nobody.test.tsx: [REQ-12.b] ticking someone for the dish brings the shares back | passed |
| req-12-nobody.test.tsx: [REQ-12.b] removing the dish brings the shares back | passed |

## Failed tests

None
