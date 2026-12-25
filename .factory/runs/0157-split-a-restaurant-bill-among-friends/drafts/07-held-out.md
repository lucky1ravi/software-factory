# Held-out tests: Bill Splitter

| Check | Test | Today |
| --- | --- | --- |
| REQ-1.c | `[REQ-1.c] the 20th person is still added, and a name of 31 characters is not` | fails: there is no name field |
| REQ-2.b | `[REQ-2.b] renaming to another person's name in capitals, or to only spaces, is refused` | fails: people can't be renamed |
| REQ-4.b | `[REQ-4.b] the lowest and highest price are accepted and written in rupees with lakh grouping` | fails: there is no "Add dish" |
| REQ-5.b | `[REQ-5.b] a change to a price with 3 decimals or to an empty name keeps the earlier dish` | fails: dishes can't be changed |
| REQ-7.b | `[REQ-7.b] an emptied tax field counts as 0 and 100 is accepted` | fails: there is no tax field |
| REQ-9.a | `[REQ-9.a] tax and tip are rounded each on its own, half a paisa going up` | fails: no shares are shown |
| REQ-10.a | `[REQ-10.a] a share of a dish is not rounded before the final share` | fails: no shares are shown |
| REQ-10.a | `[REQ-10.a] among equal losses the leftover paisa goes to the person added first` | fails: no shares are shown |
| REQ-10.a | `[REQ-10.a] the largest bill adds up exactly` | fails: no shares are shown |
| REQ-13.c | `[REQ-13.c] saved data that breaks the bill's rules counts as unreadable` | fails: there is no message |
| REQ-13.d | `[REQ-13.d] removing a person in a tab that is behind is dropped` | fails: people can't be removed |
| REQ-14.c | `[REQ-14.c] a dish form left open in the other tab does not bring a cleared bill back` | fails: there is no "Add dish" |
| REQ-14.c | `[REQ-14.c] a tax change in a tab that is behind does not bring a cleared bill back` | fails: there is no tax field |
| REQ-14.a | `[REQ-14.a] people added after a clear get no dishes from the erased bill` | fails: there is no "Clear" |
