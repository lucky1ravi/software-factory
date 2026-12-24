# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 75 of 75 passed
- Tests that the Builder never saw: 8 of 8 passed
- Code that the tests reach: 58.5%, before 13.1%

## Acceptance tests

| Test | Result |
| --- | --- |
| DeletedWithTokenTest: req_10_b_deleting_the_token_record_deletes_reason_and_note | passed |
| HttpsOnlyTest: req_4_c_a_reason_and_note_over_https_are_accepted | passed |
| HttpsOnlyTest: req_4_c_a_reason_or_note_over_plain_http_is_not_accepted | passed |
| NoChangesTest: req_5_b_admin_and_staff_cannot_change_it | passed |
| NoChangesTest: req_5_h_the_record_stays_when_the_token_is_deleted | passed |
| NoChangesTest: req_5_a_the_customer_cannot_send_another_reason_or_note | passed |
| NoChangesTest: req_5_d_a_refused_change_is_not_recorded | passed |
| NoChangesTest: req_5_c_the_record_names_account_token_and_time_without_the_note | passed |
| NoteTest: req_2_a_a_note_of_200_characters_without_reason_is_saved | passed |
| NoteTest: req_2_b_a_note_of_201_characters_is_refused_and_the_token_stays | passed |
| NoteTest: req_2_c_a_note_of_only_spaces_is_no_note | passed |
| NoteTest: req_2_a_200_emoji_count_as_200_characters | passed |
| NotesNotShownTest: req_6_a_no_admin_screen_gets_the_note | passed |
| NotesNotShownTest: req_6_b_staff_get_the_token_without_the_note | passed |
| NotesNotShownTest: req_6_c_another_customer_cannot_ask_for_the_token | passed |
| OutsideServiceTest: req_6_d_the_waiting_time_service_gets_no_reason_or_note | passed |
| StoredWithTokenTest: req_4_a_the_stored_record_holds_exactly_the_reason_and_note | passed |
| StoredWithTokenTest: req_4_b_the_same_cancellation_sent_twice_is_counted_once | passed |

## Failed tests

None
