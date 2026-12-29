# Held-back tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-1.b | `AppCallHeldOutTest.req_1_b_the_key_sent_twice_or_in_another_way_gets_401` | fails: the right key is refused too |
| REQ-2.a | `AppCallHeldOutTest.req_2_a_room_names_are_ordered_ignoring_capitals` | fails: there is no list |
| REQ-2.e | `AppCallHeldOutTest.req_2_e_two_rooms_of_one_name_and_a_switched_off_booker_show_without_a_mark` | fails: there is no list |
| REQ-3.a | `AppCallHeldOutTest.req_3_a_no_bookings_is_an_empty_list_and_texts_are_given_as_typed` | fails: there is no list |
| REQ-4.b | `ShortKeyHeldOutTest.req_4_b_a_31_character_key_is_refused_and_people_still_book` | passes: this must stay |
| REQ-6.c | `AppCallHeldOutTest.req_6_c_key_list_and_record_all_failing_are_refused_in_that_order` | fails: there is no list |
| REQ-6.d | `AppCallHeldOutTest.req_6_d_the_100_are_counted_by_the_india_day_and_only_for_unknown_callers` | fails: there is no call record |
| REQ-7.a | `AppCallHeldOutTest.req_7_a_the_apps_login_can_only_delete_old_entries_through_the_function` | fails: there is no call record |
| REQ-8.a | `bench-tracker-notice.test.tsx` `[REQ-8.a] the line stays in the Book dialog after the server refused a booking` | fails: the line is not there |
