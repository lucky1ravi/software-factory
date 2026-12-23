# Test plan: Counters for all departments count in the waiting time

## What must be true
### REQ-1: A counter that serves all departments shortens the wait
- REQ-1.a: Given an open counter for Cash and an open counter for all departments, 6 minutes a customer and 6 people waiting for cash (nobody else waiting), when somebody looks at the branch, then Cash shows 18 minutes and 2 counters. Every open counter for all departments in the branch counts.
- REQ-1.b: Given the same counters and 6 people waiting, when a seventh customer joins, then the wait promised and shown on their token is 18 minutes. A counter that is busy counts from when it is free.

### REQ-2: Counters that can't serve the department still don't count
- REQ-2.a: Given two open Cash counters, 6 minutes a customer and 6 people ahead, then the wait is 18 minutes.
- REQ-2.b: Given one open Cash counter, and counters for all departments that are switched off, without staff or with deactivated staff, then the wait for 6 people ahead is 36 minutes.
- REQ-2.c: Given one open Cash counter and one open counter of another department, then the wait for 6 people ahead is 36 minutes.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `SharedCounterWaitTest.req_1_a_six_waiting_for_cash_are_told_18_minutes_on_the_branch_page` | fails: 36 minutes and 1 counter |
| REQ-1.b | `SharedCounterWaitTest.req_1_b_a_customer_behind_six_gets_18_minutes_on_their_token` | fails: 36 minutes is promised |
| REQ-2.a | `OtherCountersStayTest.req_2_a_two_cash_counters_still_give_18_minutes` | passes: this must stay |
| REQ-2.b | `OtherCountersStayTest.req_2_b_a_shared_counter_that_is_not_open_does_not_count` | passes: this must stay |
| REQ-2.c | `OtherCountersStayTest.req_2_c_a_counter_of_another_department_does_not_count` | passes: this must stay |

## Not tested
- How a counter for all departments is shared when several departments have people waiting at the same time. The request doesn't say, so any way of doing it is accepted. A person decides whether it needs its own change.
- The correction by the machine-learning service: the tests use the formula alone.
