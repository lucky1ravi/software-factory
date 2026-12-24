# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 13 of 13 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-1-entries.test.ts: req_1_a_home_loan_opens_with_25_lakh_at_8_5_for_20_years | passed |
| req-1-entries.test.ts: req_1_b_a_typed_amount_is_grouped_and_moves_the_slider | passed |
| req-1-entries.test.ts: req_1_c_each_slider_stops_at_both_limits | passed |
| req-1-entries.test.ts: req_1_b_a_typed_rate_with_2_decimals_and_a_length_move_their_sliders | passed |
| req-1-entries.test.ts: req_1_c_the_limits_themselves_can_be_typed | passed |
| req-2-results.test.ts: req_2_a_results_of_the_opening_loan | passed |
| req-2-results.test.ts: req_2_b_results_change_while_typing_and_sliding_with_no_button | passed |
| req-2-results.test.ts: req_2_c_results_of_1_lakh_at_5_for_1_year | passed |
| req-2-results.test.ts: req_2_b_all_results_follow_three_changed_entries | passed |
| req-2-results.test.ts: req_2_a_total_payment_uses_the_unrounded_instalment_on_the_largest_loan | passed |

## Failed tests

None
