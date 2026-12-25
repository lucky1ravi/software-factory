# Test plan: Bill Splitter

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `[REQ-1.a] an added friend appears in the list of people` | fails: there is no name field |
| REQ-1.b | `[REQ-1.b] the same name in other capitals and spaces, or an empty name, is refused with a reason` | fails: there is no name field |
| REQ-1.c | `[REQ-1.c] a 21st person is refused and the page says the limit is 20` | fails: there is no name field |
| REQ-2.a | `[REQ-2.a] a renamed person keeps their dishes and pays the same` | fails: people can't be renamed |
| REQ-2.b | `[REQ-2.b] renaming to a name already there, or to nothing, keeps the old name and says why` | fails: people can't be renamed |
| REQ-3.a | `[REQ-3.a] removing one of two sharers leaves the whole dish to the other` | fails: people can't be removed |
| REQ-3.b | `[REQ-3.b] removing the only sharer keeps the dish with nobody ticked and hides the shares` | fails: people can't be removed |
| REQ-4.a | `[REQ-4.a] an added dish is listed with its price and both sharers` | fails: there is no "Add dish" |
| REQ-4.b | `[REQ-4.b] a bad price or an empty dish name adds no dish and says why` | fails: there is no "Add dish" |
| REQ-4.c | `[REQ-4.c] a dish with nobody ticked is not added and the page asks who shared it` | fails: there is no "Add dish" |
| REQ-4.d | `[REQ-4.d] a 101st dish is refused and the page says the limit is 100` | fails: there is no "Add dish" |
| REQ-5.a | `[REQ-5.a] a changed price shows in the shares and totals` | fails: dishes can't be changed |
| REQ-5.b | `[REQ-5.b] a price of 0 or nobody ticked leaves the dish as it was and says why` | fails: dishes can't be changed |
| REQ-6.a | `[REQ-6.a] a removed dish is gone and only the other one is counted` | fails: dishes can't be removed |
| REQ-6.b | `[REQ-6.b] after the last dish is removed no shares are shown and the page asks for a dish` | fails: dishes can't be removed |
| REQ-7.a | `[REQ-7.a] tax of 5 percent on 500 shows 25.00` | fails: there is no tax field |
| REQ-7.b | `[REQ-7.b] a tax entry out of range or with letters is refused and tax stays 5` | fails: there is no tax field |
| REQ-8.a | `[REQ-8.a] a tip of 10 percent on 500 shows 50.00` | fails: there is no tip field |
| REQ-8.b | `[REQ-8.b] a tip entry out of range or with letters is refused and the tip stays 10` | fails: there is no tip field |
| REQ-9.a | `[REQ-9.a] dishes are divided equally and tax and tip follow each person's food` | fails: no shares are shown |
| REQ-9.b | `[REQ-9.b] a person ticked for no dish pays 0.00 and the others do not change` | fails: no shares are shown |
| REQ-10.a | `[REQ-10.a] 100 shared by three gives 33.34, 33.33 and 33.33` | fails: no shares are shown |
| REQ-10.b | `[REQ-10.b] the leftover paisa goes to who lost most in rounding, not to who was added first` | fails: no shares are shown |
| REQ-10.c | `[REQ-10.c] 0.02 shared by three gives a paisa to the first two added` | fails: no shares are shown |
| REQ-11.a | `[REQ-11.a] a bill entered by hand shows each share and the food, tax, tip and total` | fails: nothing can be entered |
| REQ-11.b | `[REQ-11.b] an empty bill shows no shares and says to add people and dishes` | fails: the page doesn't say what to add |
| REQ-12.a | `[REQ-12.a] with a dish that nobody shared, no shares are shown and the dish is named` | fails: there is no bill |
| REQ-12.b | `[REQ-12.b] ticking someone for the dish brings the shares back` | fails: dishes can't be changed |
| REQ-12.b | `[REQ-12.b] removing the dish brings the shares back` | fails: dishes can't be removed |
| REQ-13.a | `[REQ-13.a] the bill is still there after the page is closed and opened again` | fails: nothing can be entered |
| REQ-13.b | `[REQ-13.b] when the browser refuses to save, the person is listed and the page warns` | fails: nothing can be entered |
| REQ-13.c | `[REQ-13.c] saved data that can't be read gives an empty bill and a message` | fails: there is no message |
| REQ-13.d | `[REQ-13.d] a change in a tab that is behind is dropped and the newer bill is shown` | fails: nothing can be entered |
| REQ-14.a | `[REQ-14.a] Clear and confirm erases everything, also after reopening` | fails: there is no "Clear" |
| REQ-14.b | `[REQ-14.b] Clear and cancel changes nothing` | fails: there is no "Clear" |
| REQ-14.c | `[REQ-14.c] after a clear in another tab, a change shows the empty bill and nothing returns` | fails: nothing can be entered |
| REQ-15.a | `[REQ-15.a] entering, changing and clearing a bill makes no network request` | fails: nothing can be entered |
| REQ-15.b | `[REQ-15.b] opening a saved bill makes no network request` | fails: the saved bill is not shown |
| REQ-16.a | `[REQ-16.a] without a connection, adding, removing, working out shares and clearing still work` | fails: nothing can be entered |
| REQ-16.b | `[REQ-16.b] a change made without a connection is still there when the connection returns` | fails: nothing can be entered |
| REQ-18.a | `[REQ-18.a] the heading and the browser tab read Bill Splitter` | passes: this must stay |
| REQ-18.b | `[REQ-18.b] an empty bill still shows the name at the top` | passes: this must stay |

## Not tested
- REQ-17.a: sideways scrolling at 360 px. The tests run without a real layout. A person checks it in Chrome and Safari on phones.
- REQ-17.b: overlapping or cut-off text with 20 long names and amounts in lakhs. A person checks it on a 360 px screen.
- REQ-15.a, REQ-15.b (in part): the tests watch requests made by scripts. They don't see files that the page's HTML or CSS loads, or the CloudFront browser policy. The reviewer checks these in a real browser.
- REQ-16.a, REQ-16.b (in part): the loss of connection is simulated. A person tries it once in flight mode on a phone.
- Threat 1 (Medium, the Terraform role can widen the delivery role): it needs the real AWS roles, so no test here can show that AWS refuses. The AWS administrator tries it with each Terraform role before going live, and the security review reads the Terraform. Rule 6 in `05-architecture.md` still lets the Terraform role change the delivery role, which goes against the threat's fix.
- The design's speed targets and the checks on who can change production: no requirement check asks for them here. The reviewer and the AWS administrator check them.
