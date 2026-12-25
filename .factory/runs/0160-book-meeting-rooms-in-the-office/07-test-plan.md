# Test plan: Room Booking

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `SignInRuleTest.req_1_a_email_and_password_sign_in_and_open_todays_rooms` | fails: sign-in with email and password is refused (415) |
| REQ-1.b | `SignInRuleTest.req_1_b_a_wrong_password_and_an_unknown_email_get_the_same_refusal` | fails: sign-in with email and password is refused (415) |
| REQ-1.c | `SignInRuleTest.req_1_c_nothing_is_shown_to_someone_not_signed_in` | passes: this must stay |
| REQ-1.d | `SignInRuleTest.req_1_d_after_signing_out_the_session_shows_nothing` | fails: sign-in with email and password is refused (415) |
| REQ-2.a | `AddPersonTest.req_2_a_a_person_added_with_8_characters_can_sign_in` | fails: sign-in with email and password is refused (415) |
| REQ-2.b | `AddPersonTest.req_2_b_an_email_address_in_use_is_refused` | fails: sign-in with email and password is refused (415) |
| REQ-2.c | `AddPersonTest.req_2_c_an_empty_name_or_email_or_7_characters_are_refused` | fails: sign-in with email and password is refused (415) |
| REQ-2.d | `AddPersonTest.req_2_d_staff_and_strangers_cannot_add_people` | fails: sign-in with email and password is refused (415) |
| REQ-3.a | `SwitchOffTest.req_3_a_switching_off_cancels_the_future_bookings_and_stops_sign_in` | fails: sign-in with email and password is refused (415) |
| REQ-3.b | `SwitchOffTest.req_3_b_without_the_confirmed_number_nothing_changes` | fails: sign-in with email and password is refused (415) |
| REQ-3.c | `SwitchOffTest.req_3_c_a_switched_off_person_who_is_signed_in_cannot_book` | fails: sign-in with email and password is refused (415) |
| REQ-3.d | `SwitchOffTest.req_3_d_staff_cannot_switch_off_and_the_manager_not_their_own` | fails: sign-in with email and password is refused (415) |
| REQ-4.a | `NewPasswordTest.req_4_a_only_the_new_password_works_and_old_sessions_end` | fails: sign-in with email and password is refused (415) |
| REQ-4.b | `NewPasswordTest.req_4_b_a_password_of_7_characters_is_refused_and_the_old_one_works` | fails: sign-in with email and password is refused (415) |
| REQ-4.c | `NewPasswordTest.req_4_c_staff_cannot_set_a_password` | fails: sign-in with email and password is refused (415) |
| REQ-5.a | `RoomsForADayTest.req_5_a_the_three_rooms_are_there_with_their_sizes_and_free` | fails: sign-in with email and password is refused (415) |
| REQ-5.b | `RoomsForADayTest.req_5_b_a_booked_hour_shows_with_its_start_and_end` | fails: sign-in with email and password is refused (415) |
| REQ-6.a | `WhoBookedTest.req_6_a_a_colleagues_name_and_title_are_shown` | fails: sign-in with email and password is refused (415) |
| REQ-6.b | `WhoBookedTest.req_6_b_a_stranger_sees_no_names_or_titles` | fails: sign-in with email and password is refused (415) |
| REQ-7.a | `BookARoomTest.req_7_a_a_booking_appears_on_the_day_under_the_persons_name` | fails: sign-in with email and password is refused (415) |
| REQ-7.b | `BookARoomTest.req_7_b_a_bad_title_or_time_is_refused_with_a_reason` | fails: sign-in with email and password is refused (415) |
| REQ-8.a | `NoOverlapTest.req_8_a_an_overlapping_time_is_refused_as_taken` | fails: sign-in with email and password is refused (415) |
| REQ-8.b | `NoOverlapTest.req_8_b_one_booking_may_start_when_another_ends` | fails: sign-in with email and password is refused (415) |
| REQ-8.c | `NoOverlapTest.req_8_c_of_two_people_at_the_same_moment_exactly_one_gets_the_room` | fails: sign-in with email and password is refused (415) |
| REQ-8.d | `NoOverlapTest.req_8_d_pressing_book_twice_makes_one_booking` | fails: sign-in with email and password is refused (415) |
| REQ-9.a | `LongestBookingTest.req_9_a_two_hours_can_be_booked` | fails: sign-in with email and password is refused (415) |
| REQ-9.b | `LongestBookingTest.req_9_b_two_and_a_half_hours_are_refused` | fails: sign-in with email and password is refused (415) |
| REQ-10.a | `ThreeToComeTest.req_10_a_a_fourth_booking_is_refused` | fails: sign-in with email and password is refused (415) |
| REQ-10.b | `ThreeToComeTest.req_10_b_a_cancelled_booking_no_longer_counts` | fails: sign-in with email and password is refused (415) |
| REQ-10.b | `ThreeToComeTest.req_10_b_an_ended_booking_no_longer_counts` | fails: sign-in with email and password is refused (415) |
| REQ-10.c | `ThreeToComeTest.req_10_c_two_at_the_same_moment_with_2_bookings_make_only_one_more` | fails: sign-in with email and password is refused (415) |
| REQ-11.a | `DaysToBookTest.req_11_a_the_14th_day_and_a_sunday_can_be_booked` | fails: sign-in with email and password is refused (415) |
| REQ-11.b | `DaysToBookTest.req_11_b_the_15th_day_and_yesterday_are_refused` | fails: sign-in with email and password is refused (415) |
| REQ-12.a | `OfficeTimeTest.req_12_a_10_00_is_india_time_even_on_a_machine_in_another_zone` | fails: sign-in with email and password is refused (415) |
| REQ-13.a | `MyBookingsTest.req_13_a_own_bookings_of_two_rooms_earliest_first_and_nobody_elses` | fails: sign-in with email and password is refused (415) |
| REQ-13.b | `MyBookingsTest.req_13_b_a_person_without_bookings_gets_an_empty_list` | fails: sign-in with email and password is refused (415) |
| REQ-14.a | `CancelOwnTest.req_14_a_a_cancelled_booking_is_marked_and_the_time_is_free` | fails: sign-in with email and password is refused (415) |
| REQ-14.b | `CancelOwnTest.req_14_b_a_started_booking_stays` | fails: sign-in with email and password is refused (415) |
| REQ-14.c | `CancelOwnTest.req_14_c_another_persons_booking_cannot_be_cancelled` | fails: sign-in with email and password is refused (415) |
| REQ-14.d | `CancelOwnTest.req_14_d_cancelling_again_changes_nothing_and_says_it_is_cancelled` | fails: sign-in with email and password is refused (415) |
| REQ-15.a | `ManagerCancelsTest.req_15_a_the_manager_cancels_a_staff_booking_and_the_time_is_free` | fails: sign-in with email and password is refused (415) |
| REQ-15.b | `ManagerCancelsTest.req_15_b_the_manager_cannot_cancel_a_started_booking` | fails: sign-in with email and password is refused (415) |
| REQ-16.a | `ShowCancellationsTest.req_16_a_a_booking_cancelled_by_the_manager_is_marked_for_its_owner` | fails: sign-in with email and password is refused (415) |
| REQ-16.b | `ShowCancellationsTest.req_16_b_a_booking_of_a_removed_room_keeps_the_rooms_name_and_is_marked` | fails: sign-in with email and password is refused (415) |
| REQ-17.a | `AddRoomTest.req_17_a_a_new_room_is_shown_to_everyone_and_can_be_booked` | fails: sign-in with email and password is refused (415) |
| REQ-17.b | `AddRoomTest.req_17_b_no_name_a_name_in_use_or_size_0_are_refused` | fails: sign-in with email and password is refused (415) |
| REQ-17.c | `AddRoomTest.req_17_c_staff_cannot_add_a_room` | fails: sign-in with email and password is refused (415) |
| REQ-18.a | `RemoveRoomTest.req_18_a_the_room_goes_and_its_3_future_bookings_are_cancelled` | fails: sign-in with email and password is refused (415) |
| REQ-18.b | `RemoveRoomTest.req_18_b_without_the_confirmed_number_the_room_and_bookings_stay` | fails: sign-in with email and password is refused (415) |
| REQ-18.c | `RemoveRoomTest.req_18_c_past_bookings_are_still_stored` | fails: sign-in with email and password is refused (415) |
| REQ-18.d | `RemoveRoomTest.req_18_d_a_removed_room_cannot_be_booked_from_an_old_screen` | fails: sign-in with email and password is refused (415) |
| REQ-18.e | `RemoveRoomTest.req_18_e_staff_cannot_remove_a_room` | fails: sign-in with email and password is refused (415) |

## Not tested
- REQ-5.c, REQ-12.b and the "time today that has already started" part of REQ-11.b: the design names no way to set the app's clock, so a test would depend on the time of day. The Builder's own tests with a set clock, and a reviewer, check them.
- REQ-5.d, REQ-5.e, REQ-7.c: what the screen says with no rooms or a lost connection. A person checks it against the prototype.
- REQ-19.a, REQ-19.b: phone and laptop widths need a real browser. A person or the browser run of the design checks them.
- The screen part of the other checks (pages, messages, confirmation dialogs, going back after signing out): the tests check the calls behind them. A person checks the screens.
- REQ-16.a, "no email was sent": a reviewer checks that no cancellation sends mail.
- The design's limit of 30 sign-in tries a minute: not a check in 02-prd.md, and the threats it relates to are Low. The Builder's own tests cover it.
