# Held-out tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-1.b | `AccountsHeldOutTest.req_1_b_a_switched_off_account_gets_the_same_refusal` | fails: sign-in with email and password is refused (415) |
| REQ-2.b | `AccountsHeldOutTest.req_2_b_the_same_email_in_capitals_is_refused` | fails: sign-in with email and password is refused (415) |
| REQ-2.d | `AccountsHeldOutTest.req_2_d_an_account_added_in_the_app_is_staff_whatever_is_sent` | fails: sign-in with email and password is refused (415) |
| REQ-3.a | `AccountsHeldOutTest.req_3_a_the_email_can_be_used_again_and_old_bookings_stay_cancelled` | fails: sign-in with email and password is refused (415) |
| REQ-7.a | `BookingRulesHeldOutTest.req_7_a_the_first_and_last_step_and_100_characters_are_allowed` | fails: sign-in with email and password is refused (415) |
| REQ-8.a | `BookingRulesHeldOutTest.req_8_a_a_booking_around_or_inside_another_is_refused` | fails: sign-in with email and password is refused (415) |
| REQ-8.d | `BookingRulesHeldOutTest.req_8_d_a_repeated_third_booking_is_not_refused_by_the_limit` | fails: sign-in with email and password is refused (415) |
| REQ-9.b | `BookingRulesHeldOutTest.req_9_b_the_manager_cannot_book_longer_either` | fails: sign-in with email and password is refused (415) |
| REQ-10.a | `BookingRulesHeldOutTest.req_10_a_the_manager_has_the_same_limit_of_3` | fails: sign-in with email and password is refused (415) |
| REQ-11.b | `BookingRulesHeldOutTest.req_11_b_the_manager_cannot_book_the_15th_day` | fails: sign-in with email and password is refused (415) |
| REQ-13.a | `CancelAndRoomsHeldOutTest.req_13_a_bookings_of_past_days_are_not_listed` | fails: sign-in with email and password is refused (415) |
| REQ-14.b | `CancelAndRoomsHeldOutTest.req_14_b_an_ended_booking_cannot_be_cancelled` | fails: sign-in with email and password is refused (415) |
| REQ-17.b | `CancelAndRoomsHeldOutTest.req_17_b_the_name_of_a_removed_room_can_be_used_again` | fails: sign-in with email and password is refused (415) |
| REQ-18.a | `CancelAndRoomsHeldOutTest.req_18_a_a_booking_that_is_going_on_is_not_cancelled` | fails: sign-in with email and password is refused (415) |
