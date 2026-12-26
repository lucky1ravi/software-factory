# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 136 of 136 passed
- Tests that the Builder never saw: 2 of 2 passed
- Hidden tests that run again with a later task: 2

## Acceptance tests

| Test | Result |
| --- | --- |
| Req15ReactivateTest: req_15_a_a_reactivated_user_signs_in_as_before | passed |
| Req15ReactivateTest: req_15_b_reactivating_an_active_user_adds_no_entry | passed |
| Req25UserCsvTest: req_25_a_the_file_holds_all_eight_with_their_state | passed |
| Req25UserCsvTest: req_25_b_a_non_admin_is_refused_the_file | passed |
| Req26FormulaTest: req_26_a_names_that_look_like_formulas_are_harmless_in_the_user_file | passed |
| Req26FormulaTest: req_26_b_commas_quotes_and_accents_stay_in_one_readable_cell | passed |

## Failed tests

None
