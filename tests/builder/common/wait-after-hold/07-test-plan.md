# Test plan: The wait ends at the first call

## What must be true
### REQ-1: A customer's wait ends when they are called for the first time
- REQ-1.a: Given a customer who waited 10 minutes and was called, when they are on hold for 20 minutes and called again, then the dashboard's average waiting time is 10, not 30.
- REQ-1.b: Given a customer who waited 10 minutes and was called, when they are transferred and called again 20 minutes later, then the average is 10.
- REQ-1.c: Given the customer of REQ-1.a, then the hourly waiting-time chart and the branch comparison show 10 too.
- REQ-1.d: Given the customer of REQ-1.a at the counter, then the counter screen shows that they waited 10 minutes.

### REQ-2: What is right today stays right
- REQ-2.a: Given customers who waited 10 and 20 minutes and were called once, and one who was not called yet, then the average is 15.
- REQ-2.b: Given an older record that has a call time but no separate first call time (as in the demo history), then its wait of 12 minutes still counts.
- REQ-2.c: Given a held customer who is called again after somebody else was called, then "now serving" names the customer called again.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `WaitEndsAtFirstCallTest.req_1_a_time_on_hold_is_not_waiting_time` | fails: shows 30 instead of 10 |
| REQ-1.b | `WaitEndsAtFirstCallTest.req_1_b_time_after_a_transfer_is_not_waiting_time` | fails: shows 30 instead of 10 |
| REQ-1.c | `WaitEndsAtFirstCallTest.req_1_c_hourly_chart_and_branch_comparison_end_the_wait_at_the_first_call` | fails: the chart shows 30 |
| REQ-1.d | `WaitEndsAtFirstCallTest.req_1_d_counter_screen_shows_the_wait_up_to_the_first_call` | fails: shows 30 minutes |
| REQ-2.a | `WaitingTimeKeptTest.req_2_a_average_of_customers_called_once_and_without_those_not_called` | passes: this must stay |
| REQ-2.b | `WaitingTimeKeptTest.req_2_b_older_record_without_a_first_call_still_counts` | passes: this must stay |
| REQ-2.c | `WaitingTimeKeptTest.req_2_c_now_serving_names_the_customer_who_was_called_last` | passes: this must stay |

## Not tested
- The waiting-time model also learns from measured waits. The tests run with the model service switched off, so a reviewer should check that it gets the wait up to the first call.
- What the counter screen shows for a customer who is back in the queue after a first call: the request does not say, so it is left open.
