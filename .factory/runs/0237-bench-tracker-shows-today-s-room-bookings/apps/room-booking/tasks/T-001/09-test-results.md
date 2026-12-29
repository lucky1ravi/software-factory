# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 215 of 215 passed
- Tests that the Builder never saw: 2 of 2 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| AppCallAccessTest: req_1_b_no_key_or_a_wrong_key_gets_401_and_no_bookings | passed |
| AppCallAccessTest: req_1_c_the_key_cannot_book_or_cancel | passed |
| AppCallAccessTest: req_1_b_a_signed_in_browser_without_a_key_gets_401 | passed |
| AppCallAccessTest: req_1_a_the_contracts_example_call_gets_the_contracts_example_answer | passed |
| FiveFactsTest: req_3_b_no_email_password_role_lock_or_id_anywhere | passed |
| FiveFactsTest: req_3_a_the_entry_gives_room_start_end_title_and_bookers_name | passed |
| KeyChangedTest: req_4_a_the_key_that_is_set_gets_the_list_and_the_old_one_is_refused | passed |
| NoKeyTest: req_4_b_with_no_key_set_calls_are_refused_and_people_still_book | passed |
| TodaysListTest: req_2_c_a_removed_rooms_ended_booking_stays_and_the_one_to_come_goes | passed |
| TodaysListTest: req_2_a_earliest_first_then_by_room_name_ended_ones_too | passed |
| TodaysListTest: req_2_b_no_cancelled_yesterdays_or_tomorrows_bookings | passed |
| TodaysListTest: req_2_d_just_after_midnight_in_india_it_is_the_new_day | passed |
| bench-tracker-notice.test.tsx: where a booker's name shows > [REQ-8.a] staff are told in the Book dialog that name and title show in Bench Tracker | passed |
| bench-tracker-notice.test.tsx: where a booker's name shows > [REQ-8.a] the office manager is told the same | passed |
| bench-tracker-notice.test.tsx: where a booker's name shows > [REQ-8.b] a person with 3 bookings to come still sees the whole line | passed |

## Failed tests

None
