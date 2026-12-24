# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 51 of 51 passed
- Tests that the Builder never saw: 6 of 6 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| req-11-name.test.ts: req_11_a_the_page_is_titled_loan_calculator | passed |
| req-11-name.test.ts: req_11_a_every_calculator_carries_the_name | passed |
| req-14-no-sign-in.test.ts: req_14_a_the_home_loan_shows_at_once_with_no_sign_in | passed |
| req-14-no-sign-in.test.ts: req_14_b_no_calculator_has_an_account_password_or_admin_page | passed |
| req-15-nothing-kept.test.ts: req_15_a_a_reload_brings_back_the_opening_values | passed |
| req-15-nothing-kept.test.ts: req_15_b_nothing_entered_is_stored_or_put_in_the_address | passed |
| req-6-car-loan.test.ts: req_6_a_car_loan_opens_with_its_values_and_results | passed |
| req-6-car-loan.test.ts: req_6_b_8_years_are_refused_for_a_car_loan | passed |
| req-6-car-loan.test.ts: req_6_c_the_home_amount_is_still_there_after_a_visit_to_the_car_loan | passed |
| req-7-personal-loan.test.ts: req_7_a_personal_loan_opens_with_its_values_and_results | passed |
| req-7-personal-loan.test.ts: req_7_b_a_rate_of_7_is_refused_for_a_personal_loan | passed |

## Failed tests

None
