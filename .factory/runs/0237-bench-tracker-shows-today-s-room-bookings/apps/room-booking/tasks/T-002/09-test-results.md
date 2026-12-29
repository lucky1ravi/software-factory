# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 238 of 238 passed
- Tests that the Builder never saw: 7 of 7 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| CallRecordTest: req_6_d_50_calls_at_once_after_99_entries_make_exactly_100 | passed |
| CallRecordTest: req_6_f_the_next_india_day_unknown_calls_are_recorded_again | passed |
| CallRecordTest: req_6_b_another_path_or_method_with_the_key_is_404_and_recorded_as_refused | passed |
| CallRecordTest: req_6_c_without_an_entry_there_are_no_bookings | passed |
| CallRecordTest: req_6_b_a_wrong_key_is_recorded_as_unknown_and_refused | passed |
| CallRecordTest: req_6_a_a_list_that_cannot_be_read_is_answered_500_and_recorded_as_failed | passed |
| CallRecordTest: req_6_a_an_answered_call_is_one_entry_with_time_app_and_result_only | passed |
| CallRecordTest: req_6_e_after_100_unknown_entries_bench_tracker_still_gets_the_list_and_an_entry | passed |
| KeysStaySecretTest: req_5_a_no_answer_holds_the_key | passed |
| KeysStaySecretTest: req_5_b_keys_names_and_titles_are_in_no_log_and_not_in_the_call_record(CapturedOutput) | passed |
| OldCallEntriesTest: req_7_b_an_entry_of_364_days_stays | passed |
| OldCallEntriesTest: req_7_a_an_entry_of_1_year_and_1_day_is_deleted_and_nothing_else | passed |

## Failed tests

None
