# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 34 of 34 passed
- Tests that the Builder never saw: 1 of 1 passed
- Hidden tests that run again with a later task: 2

## Acceptance tests

| Test | Result |
| --- | --- |
| req-5-wrong-entry.test.ts: req_5_a_a_rate_of_25_is_refused_and_nothing_is_shown | passed |
| req-5-wrong-entry.test.ts: req_5_b_an_empty_amount_and_letters_are_refused | passed |
| req-5-wrong-entry.test.ts: req_5_c_a_rate_of_8_555_and_a_length_of_2_5_years_are_refused | passed |
| req-5-wrong-entry.test.ts: req_5_d_correcting_the_entry_brings_the_results_back | passed |
| req-5-wrong-entry.test.ts: req_5_e_commas_in_the_amount_and_the_instalment_are_accepted | passed |
| req-8-affordability.test.ts: req_8_a_25000_a_month_pays_for_28_80_771 | passed |
| req-8-affordability.test.ts: req_8_b_an_instalment_of_500_is_refused | passed |
| req-8-affordability.test.ts: req_8_c_31_years_are_refused | passed |

## Failed tests

None
