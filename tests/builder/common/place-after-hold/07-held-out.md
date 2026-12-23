# Held-out tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `HeldKeepsPlaceHeldOutTest.req_1_a_several_held_customers_come_back_in_arrival_order_at_any_counter` | fails: they come back in the reverse of the recall order, behind D-3 |
| REQ-1.c | `HeldKeepsPlaceHeldOutTest.req_1_c_hold_keeps_the_place_a_skip_gave_and_not_the_arrival_place` | fails: recalled customers go behind D-4, who came during the hold |
