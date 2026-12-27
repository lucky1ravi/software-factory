# Held-out tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-2.a | `ChangeScreenHeldOutTest.req_2_a_saying_the_same_twice_does_not_turn_it_back` | fails: no call to set a screen (404) |
| REQ-2.a | `ChangeScreenHeldOutTest.req_2_a_a_call_without_a_value_changes_nothing` | fails: no call to set a screen (404) |
| REQ-2.e | `[REQ-2.e] a lost connection while taking it off keeps the tag and says not saved` | fails: no "Take screen off" button |
| REQ-3.b | `ChangeScreenHeldOutTest.req_3_b_a_screen_set_in_the_app_is_saved_in_the_database` | fails: a screen can't be set |
| REQ-5.a | `[REQ-5.a] the manager can tick it too, and the tick calls nothing` | fails: no tick box |
| REQ-7.a | `ThreeHoursHeldOutTest.req_7_a_the_last_3_hours_of_the_day_can_be_booked_by_the_manager` | fails: refused, "limit is 2 hours" |
| REQ-7.a | `[REQ-7.a] the manager reads 3 hours, on the screen and in the booking box` | fails: says 2 hours |
| REQ-7.b | `ThreeHoursHeldOutTest.req_7_b_the_manager_is_told_3_hours_when_far_too_long` | fails: the message says 2 hours |
| REQ-7.b | `ThreeHoursHeldOutTest.req_7_b_the_database_still_refuses_a_cancelled_booking_without_a_reason` | passes: this must stay |
| REQ-8.a | `[REQ-8.a] a third booking made on another device is seen when the box is opened` | fails: no message in the box |
| REQ-8.d | `[REQ-8.d] a booking cancelled on another device is seen when the box is opened` | passes: this must stay |
| REQ-8.e | `[REQ-8.e] after a lost answer, the same booking can be tried again` | passes: this must stay |
| REQ-9.b | `LocalRunHeldOutTest.req_9_b_the_readme_does_not_name_them` | fails: the README names APP_SECRET_KEY |
| REQ-7.d | `BookingRulesHeldOutTest.req_7_d_the_first_and_last_step_and_100_characters_are_allowed` | passes: this must stay |
| REQ-7.e | `BookingRulesHeldOutTest.req_7_e_a_booking_around_or_inside_another_is_refused` | passes: this must stay |
| REQ-7.f | `BookingRulesHeldOutTest.req_7_f_a_repeated_third_booking_is_not_refused_by_the_limit` | passes: this must stay |
| REQ-8.b | `BookingRulesHeldOutTest.req_8_b_the_manager_has_the_same_limit_of_3` | passes: this must stay |
| REQ-7.b | `BookingRulesHeldOutTest.req_7_b_the_manager_cannot_book_the_15th_day` | passes: this must stay |
