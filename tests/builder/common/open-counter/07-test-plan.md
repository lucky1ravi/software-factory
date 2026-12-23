# Test plan: "Open counter" offers only a counter that can be opened

## What must be true
### REQ-1: Only a counter that can be opened right away is offered
"Offered" means that the recommendation has a `counterId`, which is what puts the "Open counter" button on the dashboard. Every case starts with 10 people waiting and Counter 1 working.
- REQ-1.a: Given Counter 2 is on and has no staff, when the admin reads the recommendations, then `counterId` is empty.
- REQ-1.b: Given Counter 2 is on and its staff member is deactivated, when the admin reads them, then `counterId` is empty.
- REQ-1.c: Given Counter 2 is off and has no active staff member, when the admin reads them, then `counterId` is empty.
- REQ-1.d: Given Counter 2 cannot be opened and Counter 3 is off with an active staff member, when the admin reads them, then `counterId` is Counter 3.
- REQ-1.e: Given Counter 2 is off with an active staff member, when the admin reads them and opens the offered counter, then `counterId` is Counter 2 and it is switched on.
- REQ-1.f: Given the only spare counter belongs to another department, when the admin reads them, then `counterId` is empty.

### REQ-2: Without a counter to offer, the recommendation says what is missing
- REQ-2.a: Given Counter 2 is off and its staff member is deactivated, when the admin reads the recommendations, then the text names Counter 2 and says that it needs staff, and `counterId` is empty.
- REQ-2.b: Given every counter is already working, when the admin reads them, then there is still advice about counters, and `counterId` is empty.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `OfferOnlyOpenableCounterTest.req_1_a_a_counter_that_is_on_without_staff_is_not_offered` | fails: Counter 2 is offered, and the button would switch it off |
| REQ-1.b | `OfferOnlyOpenableCounterTest.req_1_b_a_counter_that_is_on_with_deactivated_staff_is_not_offered` | fails: Counter 2 is offered |
| REQ-1.c | `OfferOnlyOpenableCounterTest.req_1_c_a_counter_that_is_off_without_staff_is_not_offered` | fails: Counter 2 is offered |
| REQ-1.d | `OfferOnlyOpenableCounterTest.req_1_d_a_later_counter_that_can_be_opened_is_offered` | fails: the unstaffed Counter 2 is offered instead of Counter 3 |
| REQ-1.e | `OfferOnlyOpenableCounterTest.req_1_e_a_switched_off_staffed_counter_is_offered_and_opens` | passes: this must stay |
| REQ-1.f | `OfferOnlyOpenableCounterTest.req_1_f_a_counter_of_another_department_is_not_offered` | passes: this must stay |
| REQ-2.a | `SayWhatIsMissingTest.req_2_a_a_counter_with_deactivated_staff_is_named_as_needing_staff` | fails: the text says "Open Counter 2." and nothing about staff |
| REQ-2.b | `SayWhatIsMissingTest.req_2_b_with_every_counter_open_it_still_advises_without_a_button` | passes: this must stay |

## Not tested
- The dashboard itself (no button without a `counterId`, and how the missing part is shown): browser tests are outside the folder for these tests. A person has to check it.
- A dashboard that is out of date (the counter was opened elsewhere after the page loaded, and the button is then clicked): this happens in the browser, and the request does not ask for it. A person has to check it.
