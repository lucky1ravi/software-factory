# Test plan: screens in rooms, longer bookings for the manager

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `NewRoomScreenTest.req_1_a_a_room_added_with_a_screen_is_saved_with_one` | fails: rooms have no screen field |
| REQ-1.a | `[REQ-1.a] the manager can say that the new room has a screen` | fails: no "Has a video screen" box |
| REQ-1.b | `NewRoomScreenTest.req_1_b_a_room_added_without_saying_has_no_screen` | fails: rooms have no screen field |
| REQ-1.b | `[REQ-1.b] the screen choice starts as no screen` | fails: no "Has a video screen" box |
| REQ-1.c | `NewRoomScreenTest.req_1_c_a_name_in_use_with_a_screen_changes_nothing` | passes: this must stay |
| REQ-1.d | `NewRoomScreenTest.req_1_d_staff_cannot_add_a_room_with_a_screen` | passes: this must stay |
| REQ-2.a | `ChangeScreenTest.req_2_a_the_manager_gives_a_room_a_screen` | fails: no call to set a screen (404) |
| REQ-2.a | `[REQ-2.a] the manager gives a room a screen, and the list shows it` | fails: no "Add screen" button |
| REQ-2.b | `ChangeScreenTest.req_2_b_taking_the_screen_off_leaves_the_bookings` | fails: no call to set a screen (404) |
| REQ-2.c | `ChangeScreenTest.req_2_c_staff_cannot_change_a_screen` | passes: this must stay |
| REQ-2.d | `ChangeScreenTest.req_2_d_a_removed_room_is_not_changed` | fails: 404 instead of 409 "removed" |
| REQ-2.d | `[REQ-2.d] says that it was not saved when the room has been removed` | fails: no "Add screen" button |
| REQ-2.e | `[REQ-2.e] a lost connection is not shown as saved` | fails: no "Add screen" button |
| REQ-3.a | `ExistingRoomsScreenTest.req_3_a_old_rooms_have_no_screen_and_keep_name_size_and_bookings` | fails: no column has_screen |
| REQ-4.a | `ScreenShownTest.req_4_a_the_day_says_for_each_room_whether_it_has_a_screen` | fails: a screen can't be set |
| REQ-4.a | `[REQ-4.a] the Rooms screen says Video screen on a room with one` | fails: nothing is shown |
| REQ-4.b | `[REQ-4.b] Manage rooms says Video screen on a room with one` | fails: nothing is shown |
| REQ-4.c | `[REQ-4.c] a room without a screen says nothing about it on either screen` | passes: this must stay |
| REQ-4.d | `ScreenShownTest.req_4_d_signed_out_there_is_no_room_data` | passes: this must stay |
| REQ-5.a | `[REQ-5.a] ticked, only the room with a screen is shown, with its bookings and free times` | fails: no tick box |
| REQ-5.b | `[REQ-5.b] unticked, all rooms are shown again` | fails: no tick box |
| REQ-5.c | `[REQ-5.c] says when no room has a screen` | fails: no tick box |
| REQ-5.d | `[REQ-5.d] with no rooms at all it says No rooms yet, also when ticked` | fails: no tick box |
| REQ-5.e | `[REQ-5.e] when loading fails, nothing is shown as free` | fails: no tick box |
| REQ-6.a | `[REQ-6.a] the tick stays when another day is picked` | fails: no tick box |
| REQ-6.b | `[REQ-6.b] the tick is off after the page is loaded again` | fails: no tick box |
| REQ-6.c | `[REQ-6.c] the tick is off after leaving the Rooms screen and coming back` | fails: no tick box |
| REQ-7.a | `ManagerThreeHoursTest.req_7_a_the_manager_books_3_hours` | fails: refused, "limit is 2 hours" |
| REQ-7.b | `ManagerThreeHoursTest.req_7_b_the_manager_cannot_book_3_and_a_half_hours` | fails: the message says 2 hours, not 3 |
| REQ-7.c | `ManagerThreeHoursTest.req_7_c_staff_cannot_book_2_and_a_half_hours` | passes: this must stay |
| REQ-7.d | `ManagerThreeHoursTest.req_7_d_staff_still_book_2_hours` | passes: this must stay |
| REQ-7.e | `ManagerThreeHoursTest.req_7_e_3_hours_over_another_booking_are_refused` | fails: refused for its length, not as taken |
| REQ-7.f | `ManagerThreeHoursTest.req_7_f_the_same_3_hour_booking_sent_again_is_still_one` | fails: the first booking is refused |
| REQ-8.a | `[REQ-8.a] staff with 3 bookings are told at once, and Book can't be pressed` | fails: no message in the box |
| REQ-8.b | `[REQ-8.b] the manager with 3 bookings is told the same` | fails: no message in the box |
| REQ-8.c | `[REQ-8.c] with 2 bookings to come there is no message, and booking works` | passes: this must stay |
| REQ-8.e | `[REQ-8.e] a third booking made in another window: Book is refused by the server` | passes: this must stay |
| REQ-9.a | `LocalRunSettingsTest.req_9_a_compose_does_not_require_the_unused_settings` | fails: compose.yaml requires APP_SECRET_KEY |
| REQ-9.b | `LocalRunSettingsTest.req_9_b_compose_and_the_example_settings_do_not_name_them` | fails: both files name them |
| REQ-9.c | `LocalRunSettingsTest.req_9_c_the_app_starts_with_the_old_settings_still_there` | passes: this must stay |
| REQ-9.d | `LocalRunSettingsTest.req_9_d_the_database_passwords_are_still_required` | passes: this must stay |

## Not tested
- REQ-3.b: a real restart of the app can't be made inside a test. A person checks it on staging.
- REQ-5.f: the test tools for screens have no real width of 360 px, and the browser journey is skipped. A person checks it on a phone or a narrow window.
- REQ-8.d: no separate test here. A person checks it by cancelling one booking and opening the box again.
