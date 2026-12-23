# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 39 of 39 passed
- Tests that the Builder never saw: 2 of 2 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| OtherCountersStayTest: req_2_a_two_cash_counters_still_give_18_minutes | passed |
| OtherCountersStayTest: req_2_c_a_counter_of_another_department_does_not_count | passed |
| OtherCountersStayTest: req_2_b_a_shared_counter_that_is_not_open_does_not_count | passed |
| SharedCounterWaitTest: req_1_b_a_customer_behind_six_gets_18_minutes_on_their_token | passed |
| SharedCounterWaitTest: req_1_a_six_waiting_for_cash_are_told_18_minutes_on_the_branch_page | passed |

## Failed tests

None
