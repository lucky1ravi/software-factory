# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 51 of 51 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-02-rename-person.test.tsx: [REQ-2.a] a renamed person keeps their dishes and pays the same | passed |
| req-02-rename-person.test.tsx: [REQ-2.b] renaming to a name already there, or to nothing, keeps the old name and says why | passed |
| req-03-remove-person.test.tsx: [REQ-3.a] removing one of two sharers leaves the whole dish to the other | passed |
| req-03-remove-person.test.tsx: [REQ-3.b] removing the only sharer keeps the dish with nobody ticked and hides the shares | passed |
| req-04-add-dish.test.tsx: [REQ-4.a] an added dish is listed with its price and both sharers | passed |
| req-04-add-dish.test.tsx: [REQ-4.b] a bad price or an empty dish name adds no dish and says why | passed |
| req-04-add-dish.test.tsx: [REQ-4.c] a dish with nobody ticked is not added and the page asks who shared it | passed |
| req-04-add-dish.test.tsx: [REQ-4.d] a 101st dish is refused and the page says the limit is 100 | passed |
| req-05-change-dish.test.tsx: [REQ-5.a] a changed price shows in the shares and totals | passed |
| req-05-change-dish.test.tsx: [REQ-5.b] a price of 0 or nobody ticked leaves the dish as it was and says why | passed |

## Failed tests

None
