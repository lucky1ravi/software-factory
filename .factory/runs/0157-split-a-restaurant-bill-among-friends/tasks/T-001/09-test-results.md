# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 38 of 38 passed
- Tests that the Builder never saw: 4 of 4 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-01-add-person.test.tsx: [REQ-1.a] an added friend appears in the list of people | passed |
| req-01-add-person.test.tsx: [REQ-1.b] the same name in other capitals and spaces, or an empty name, is refused with a reason | passed |
| req-01-add-person.test.tsx: [REQ-1.c] a 21st person is refused and the page says the limit is 20 | passed |
| req-09-shares.test.tsx: [REQ-9.a] dishes are divided equally and tax and tip follow each person's food | passed |
| req-09-shares.test.tsx: [REQ-9.b] a person ticked for no dish pays 0.00 and the others do not change | passed |
| req-10-exact-sum.test.tsx: [REQ-10.a] 100 shared by three gives 33.34, 33.33 and 33.33 | passed |
| req-10-exact-sum.test.tsx: [REQ-10.b] the leftover paisa goes to who lost most in rounding, not to who was added first | passed |
| req-10-exact-sum.test.tsx: [REQ-10.c] 0.02 shared by three gives a paisa to the first two added | passed |
| req-18-name.test.tsx: [REQ-18.a] the heading and the browser tab read Bill Splitter | passed |
| req-18-name.test.tsx: [REQ-18.b] an empty bill still shows the name at the top | passed |

## Failed tests

None
