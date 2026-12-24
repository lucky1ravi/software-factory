# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 48 of 48 passed
- Tests that the Builder never saw: 1 of 1 passed
- Code that the tests reach: 50.3%, before 13.2%

## Acceptance tests

| Test | Result |
| --- | --- |
| AskReasonTest: req_1_e_a_token_already_being_served_saves_nothing | passed |
| AskReasonTest: req_1_b_the_others_move_up_after_a_cancellation | passed |
| AskReasonTest: req_1_a_cancelling_with_plans_changed_saves_that_reason | passed |
| AskReasonTest: req_1_b_cancelling_without_a_reason_counts_as_no_reason_given | passed |
| CountsAccessTest: req_8_a_an_admin_gets_the_counts | passed |
| CountsAccessTest: req_8_b_staff_customers_and_visitors_are_refused | passed |
| TodaysCountsTest: req_7_b_a_branch_without_cancellations_shows_five_zeros | passed |
| TodaysCountsTest: req_7_d_another_organization_figures_are_never_returned | passed |
| TodaysCountsTest: req_7_c_a_cancellation_at_23_59_yesterday_is_not_counted | passed |
| TodaysCountsTest: req_7_a_each_branch_shows_its_own_counts_with_zeros | passed |
| WhichAreCountedTest: req_9_b_midnight_and_staff_cancellations_are_not_counted | passed |
| WhichAreCountedTest: req_9_c_cancelling_an_appointment_before_check_in_saves_nothing | passed |
| WhichAreCountedTest: req_9_a_a_token_from_a_check_in_is_counted | passed |
| WhichAreCountedTest: req_9_b_cancelling_by_staff_works_as_before_and_saves_nothing | passed |

## Failed tests

None
