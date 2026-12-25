# Test plan: Unequal shares of a dish

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `[REQ-1.a] numbers given on a new dish are still there after the page is reloaded` | fails: there is no field "Shares for <name>" |
| REQ-1.b | `[REQ-1.b] a changed number is dropped on Cancel` | fails: there is no field "Shares for <name>" |
| REQ-1.c | `[REQ-1.c] a number given on one dish does not change another dish` | fails: there is no field "Shares for <name>" |
| REQ-1.d | `[REQ-1.d] numbers saved in a tab that is behind are dropped and the newer bill is shown` | fails: there is no field "Shares for <name>" |
| REQ-2.a | `[REQ-2.a] 1 and 20 are saved` | fails: there is no field "Shares for <name>" |
| REQ-2.b | `[REQ-2.b] 0, 21, 1.5, -1, letters and nothing are refused and the dish stays` | fails: there is no field "Shares for <name>" |
| REQ-2.b | `[REQ-2.b] saved numbers that are not allowed make the bill unreadable` | fails: a saved number of 0 is ignored and the bill opens |
| REQ-3.a | `[REQ-3.a] ticked people start at 1 and the dish is split equally` | fails: there is no field "Shares for <name>" |
| REQ-3.b | `[REQ-3.b] a person who is unticked and ticked again is back at 1` | fails: there is no field "Shares for <name>" |
| REQ-4.a | `[REQ-4.a] a dish split 2 to 1, with tax and tip following the food` | fails: the dish is split equally, 172.50 each |
| REQ-4.b | `[REQ-4.b] 100.00 split 2 to 1 adds up to 100.00` | fails: the dish is split equally, 50.00 each |
| REQ-4.c | `[REQ-4.c] a tie for the leftover paisa goes to the person added first` | fails: each pays 0.01 |
| REQ-4.d | `[REQ-4.d] 5 shares each give the same amounts as 1 each` | passes: this must stay |
| REQ-4.e | `[REQ-4.e] removing a person leaves the numbers of the others` | fails: after the removal the dish is split equally, 200.00 each |
| REQ-4.e | `[REQ-4.e] the number of a removed person is erased from every dish` | fails: the removed person's number stays in the saved bill |
| REQ-5.a | `[REQ-5.a] a dish with different numbers shows each name with its number` | fails: the list shows the names without numbers |
| REQ-5.b | `[REQ-5.b] more than 6 people with different numbers are all named` | fails: the list shows "All 7 people" |
| REQ-5.c | `[REQ-5.c] 7 people with 2 each are shown as All 7 people, without numbers` | passes: this must stay |
| REQ-6.a | `[REQ-6.a] a bill saved before the change opens with the same people, dishes, rates and amounts` | passes: this must stay |
| REQ-6.b | `[REQ-6.b] on a dish of an old bill every ticked person has 1 share` | fails: there is no field "Shares for <name>" |
| REQ-6.c | `[REQ-6.c] a number added to an old bill is kept and the other dishes stay equal` | fails: there is no field "Shares for <name>" |

## Not tested
- REQ-1.e: the dish sheet on a screen 360 px wide. The acceptance tests have no real layout, and `e2e/` is outside what the test designer may change. A person checks it on a phone in UAT; the design also asks for a Playwright test.
- REQ-5.d: long names in the dish list on a screen 360 px wide. Same reason, same check by a person.
