# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 139 of 139 passed
- Tests that the Builder never saw: 0 of 0 passed
- Hidden tests that run again with a later task: 7

## Acceptance tests

| Test | Result |
| --- | --- |
| ExistingRoomsScreenTest: req_3_a_old_rooms_have_no_screen_and_keep_name_size_and_bookings | passed |
| LocalRunSettingsTest: req_9_b_compose_and_the_example_settings_do_not_name_them | passed |
| LocalRunSettingsTest: req_9_d_the_database_passwords_are_still_required | passed |
| LocalRunSettingsTest: req_9_a_compose_does_not_require_the_unused_settings | passed |
| LocalRunSettingsTest: req_9_c_the_app_starts_with_the_old_settings_still_there | passed |
| NewRoomScreenTest: req_1_a_a_room_added_with_a_screen_is_saved_with_one | passed |
| NewRoomScreenTest: req_1_c_a_name_in_use_with_a_screen_changes_nothing | passed |
| NewRoomScreenTest: req_1_b_a_room_added_without_saying_has_no_screen | passed |
| NewRoomScreenTest: req_1_d_staff_cannot_add_a_room_with_a_screen | passed |
| req1-new-room.test.tsx: adding a room > [REQ-1.a] the manager can say that the new room has a screen | passed |
| req1-new-room.test.tsx: adding a room > [REQ-1.b] the screen choice starts as no screen | passed |

## Failed tests

None
