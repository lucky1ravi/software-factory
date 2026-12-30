# Test plan: Club things

## What must be true
| Check | Test in `frontend/src/acceptance/club-things.test.tsx` | Today |
| --- | --- | --- |
| REQ-1.a | `REQ-1.a adds a thing` | fails: there is no list |
| REQ-1.b | `REQ-1.b changes a thing` | fails: there is no such page |
| REQ-2.a, REQ-2.c | `REQ-2.a REQ-2.c shows where each thing is, and what is late` | fails: there is no list |
| REQ-2.b | `REQ-2.b finds things by borrower, and only the late ones` | fails: there is no list |
| REQ-3.a | `REQ-3.a lends a thing until a day that isn't over` | fails: there is no such page |
| REQ-4.a | `REQ-4.a takes a thing back` | fails: there is no such page |
| REQ-5.a | `REQ-5.a deletes a thing` | fails: there is no such page |
| REQ-6.a | `REQ-6.a shows all loans, the newest first` | fails: there is no such page |

## Not tested
- REQ-3.b on the screen: a lent thing has no button to lend it.
- How the pages look: compare them with the prototype's pictures.
