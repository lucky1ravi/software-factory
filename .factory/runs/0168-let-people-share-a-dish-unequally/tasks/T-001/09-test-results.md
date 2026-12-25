# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 124 of 124 passed
- Tests that the Builder never saw: 0 of 0 passed
- Hidden tests that run again with a later task: 2

## Acceptance tests

| Test | Result |
| --- | --- |
| unequal-req-1-give-shares.test.tsx: [REQ-1.a] numbers given on a new dish are still there after the page is reloaded | passed |
| unequal-req-1-give-shares.test.tsx: [REQ-1.b] a changed number is dropped on Cancel | passed |
| unequal-req-1-give-shares.test.tsx: [REQ-1.c] a number given on one dish does not change another dish | passed |
| unequal-req-1-give-shares.test.tsx: [REQ-1.d] numbers saved in a tab that is behind are dropped and the newer bill is shown | passed |
| unequal-req-2-allowed-numbers.test.tsx: [REQ-2.a] 1 and 20 are saved | passed |
| unequal-req-2-allowed-numbers.test.tsx: [REQ-2.b] 0, 21, 1.5, -1, letters and nothing are refused and the dish stays | passed |
| unequal-req-2-allowed-numbers.test.tsx: [REQ-2.b] saved numbers that are not allowed make the bill unreadable | passed |
| unequal-req-3-start-at-one.test.tsx: [REQ-3.a] ticked people start at 1 and the dish is split equally | passed |
| unequal-req-3-start-at-one.test.tsx: [REQ-3.b] a person who is unticked and ticked again is back at 1 | passed |
| unequal-req-4-split.test.tsx: [REQ-4.a] a dish split 2 to 1, with tax and tip following the food | passed |
| unequal-req-4-split.test.tsx: [REQ-4.b] 100.00 split 2 to 1 adds up to 100.00 | passed |
| unequal-req-4-split.test.tsx: [REQ-4.c] a tie for the leftover paisa goes to the person added first | passed |
| unequal-req-4-split.test.tsx: [REQ-4.d] 5 shares each give the same amounts as 1 each | passed |
| unequal-req-4-split.test.tsx: [REQ-4.e] removing a person leaves the numbers of the others | passed |
| unequal-req-4-split.test.tsx: [REQ-4.e] the number of a removed person is erased from every dish | passed |
| unequal-req-6-saved-bills.test.tsx: [REQ-6.a] a bill saved before the change opens with the same people, dishes, rates and amounts | passed |
| unequal-req-6-saved-bills.test.tsx: [REQ-6.b] on a dish of an old bill every ticked person has 1 share | passed |
| unequal-req-6-saved-bills.test.tsx: [REQ-6.c] a number added to an old bill is kept and the other dishes stay equal | passed |

## Failed tests

None
