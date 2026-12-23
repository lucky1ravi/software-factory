# Test plan: People on hold keep their place

## What must be true
### REQ-1: A customer who was put on hold keeps their place
- REQ-1.a: Given customers A, B, C and D where A is on hold and B has been served, when staff recall A, then the queue is A, C, D, and A is called next.
- REQ-1.b: Given A is on hold with two customers who came later, when staff recall A, then A sees 0 people ahead and position 1.
- REQ-1.c: Given A is put on hold while being served, and C joins during the hold, when staff recall A, then the queue is A, B, C.
- REQ-1.d: Given a walk-in is on hold and an appointment customer checks in, when staff recall the walk-in, then the appointment customer is still first.

### REQ-2: A skipped customer still goes to the back
- REQ-2.a: Given customers A, B and C, when A is skipped and recalled, then the queue is B, C, A.
- REQ-2.b: Given A is on hold, B is skipped and C is waiting, when both are recalled (B first), then the queue is A, C, B.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `HoldKeepsPlaceTest.req_1_a_recalled_customer_is_called_before_those_who_came_later` | fails: A is put behind C and D |
| REQ-1.b | `HoldKeepsPlaceTest.req_1_b_recalled_customer_sees_nobody_ahead` | fails: 2 people are ahead of A |
| REQ-1.c | `HoldKeepsPlaceTest.req_1_c_customer_held_during_service_keeps_the_place` | fails: A is put at the back |
| REQ-1.d | `HoldKeepsPlaceTest.req_1_d_recalled_customer_stays_behind_a_checked_in_appointment` | passes: this must stay |
| REQ-2.a | `SkipGoesToBackTest.req_2_a_skipped_customer_goes_to_the_back` | passes: this must stay |
| REQ-2.b | `SkipGoesToBackTest.req_2_b_held_keeps_the_place_and_skipped_goes_to_the_back` | fails: the held customer ends up last |

## Not tested
None
