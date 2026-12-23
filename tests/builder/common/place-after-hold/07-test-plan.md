# Test plan: People on hold keep their place

## What must be true
### REQ-1: A held customer keeps their place in the queue
- REQ-1.a: Given D-1, D-2 and D-3 waiting and D-1 called and put on hold, when staff recall D-1, then the waiting list is D-1, D-2, D-3 and D-1 is called next.
- REQ-1.b: Given D-1 put on hold during service and D-3 joining after that, when staff recall D-1, then the order of calls is D-1, D-2, D-3.
- REQ-1.c: Given D-2 on hold while D-3 is called, when staff recall D-2, then D-2 is at position 1, D-4 is at position 2, and D-2 is called next.
- REQ-1.d: Given two checked-in appointment customers and the first of them on hold, when staff recall that one, then they are called before the second one, and both before walk-ins.

### REQ-2: A skipped customer still goes to the back
- REQ-2.a: Given D-1, D-2 and D-3, when D-1 is called, skipped and recalled, then the order is D-2, D-3, D-1.
- REQ-2.b: Given a customer who was held and recalled earlier, when they are called, skipped and recalled, then they are last in the queue.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `HeldKeepsPlaceTest.req_1_a_recalled_customer_is_served_before_those_who_came_later` | fails: D-1 is put behind D-2 and D-3 |
| REQ-1.b | `HeldKeepsPlaceTest.req_1_b_customer_held_during_service_keeps_their_place` | fails: D-2 is called instead of D-1 |
| REQ-1.c | `HeldKeepsPlaceTest.req_1_c_recalled_customer_sees_their_old_place_after_others_were_called` | fails: D-2 is at position 2, not 1 |
| REQ-1.d | `HeldKeepsPlaceTest.req_1_d_held_appointment_customer_keeps_their_place_among_appointments` | fails: the second appointment is called first |
| REQ-2.a | `SkippedGoesBackTest.req_2_a_skipped_customer_goes_to_the_back` | passes: this must stay |
| REQ-2.b | `SkippedGoesBackTest.req_2_b_customer_who_was_held_earlier_still_goes_to_the_back_when_skipped` | passes: this must stay |

## Not tested
None
