# Held-out tests: Unequal shares of a dish

| Check | Test | Today |
| --- | --- | --- |
| REQ-2.b | `[REQ-2.b] on a new dish, 100, 1.0, +2 and 2e1 are refused as typed` | fails: there is no field "Shares for <name>" |
| REQ-3.b | `[REQ-3.b] on a new dish, a typed number is forgotten by unticking` | fails: there is no field "Shares for <name>" |
| REQ-4.a | `[REQ-4.a] several dishes with different sums of numbers, with tax and tip` | fails: the dishes are split equally |
| REQ-4.b | `[REQ-4.b] parts of single dishes are not rounded before they are added` | fails: the dishes are split equally, 1.50 each |
| REQ-5.a | `[REQ-5.a] names stand in the order of the people, and only ticked people count` | fails: the list shows the names without numbers |
