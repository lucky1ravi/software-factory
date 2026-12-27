# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 156 of 156 passed
- Tests that the Builder never saw: 4 of 4 passed
- Hidden tests that run again with a later task: 7

## Acceptance tests

| Test | Result |
| --- | --- |
| ChangeScreenTest: req_2_b_taking_the_screen_off_leaves_the_bookings | passed |
| ChangeScreenTest: req_2_d_a_removed_room_is_not_changed | passed |
| ChangeScreenTest: req_2_c_staff_cannot_change_a_screen | passed |
| ChangeScreenTest: req_2_a_the_manager_gives_a_room_a_screen | passed |
| ScreenShownTest: req_4_a_the_day_says_for_each_room_whether_it_has_a_screen | passed |
| ScreenShownTest: req_4_d_signed_out_there_is_no_room_data | passed |
| req2-change-screen.test.tsx: changing a room's screen > [REQ-2.a] the manager gives a room a screen, and the list shows it | passed |
| req2-change-screen.test.tsx: changing a room's screen > [REQ-2.d] says that it was not saved when the room has been removed | passed |
| req2-change-screen.test.tsx: changing a room's screen > [REQ-2.e] a lost connection is not shown as saved | passed |
| req4-shown.test.tsx: which rooms have a screen > [REQ-4.a] the Rooms screen says Video screen on a room with one | passed |
| req4-shown.test.tsx: which rooms have a screen > [REQ-4.b] Manage rooms says Video screen on a room with one | passed |
| req4-shown.test.tsx: which rooms have a screen > [REQ-4.c] a room without a screen says nothing about it on either screen | passed |

## Failed tests

None
