# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 124 of 124 passed
- Tests that the Builder never saw: 2 of 2 passed
- Hidden tests that run again with a later task: 3

## Acceptance tests

| Test | Result |
| --- | --- |
| Req14DeactivateTest: req_14_a_a_deactivated_user_is_out_at_once_and_cannot_sign_in | passed |
| Req14DeactivateTest: req_14_b_a_second_deactivation_adds_no_entry | passed |
| Req23FilterTest: req_23_a_all_filters_apply_together | passed |
| Req23FilterTest: req_23_c_a_from_date_after_the_to_date_is_refused | passed |
| Req24LogCsvTest: req_24_a_the_file_holds_all_120_newest_first_in_utc | passed |
| Req24LogCsvTest: req_24_b_no_match_gives_only_the_header_row | passed |

## Failed tests

None
