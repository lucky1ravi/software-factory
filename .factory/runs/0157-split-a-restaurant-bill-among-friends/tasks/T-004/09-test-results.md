# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 83 of 83 passed
- Tests that the Builder never saw: 5 of 5 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-07-tax.test.tsx: [REQ-7.a] tax of 5 percent on 500 shows 25.00 | passed |
| req-07-tax.test.tsx: [REQ-7.b] a tax value out of range or with letters is refused and tax stays 5 | passed |
| req-08-tip.test.tsx: [REQ-8.a] a tip of 10 percent on 500 shows 50.00 | passed |
| req-08-tip.test.tsx: [REQ-8.b] a tip value out of range or with letters is refused and the tip stays 10 | passed |
| req-11-result.test.tsx: [REQ-11.a] a bill entered by hand shows each share and the food, tax, tip and total | passed |
| req-11-result.test.tsx: [REQ-11.b] an empty bill shows no shares and says to add people and dishes | passed |
| req-13-keep.test.tsx: [REQ-13.a] the bill is still there after the page is closed and opened again | passed |
| req-13-keep.test.tsx: [REQ-13.b] when the browser refuses to save, the person is listed and the page warns | passed |
| req-13-keep.test.tsx: [REQ-13.c] saved data that can't be read gives an empty bill and a message | passed |
| req-13-keep.test.tsx: [REQ-13.d] a change in a tab that is behind is dropped and the newer bill is shown | passed |

## Failed tests

None
