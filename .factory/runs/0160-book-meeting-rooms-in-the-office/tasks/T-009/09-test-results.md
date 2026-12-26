# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 112 of 112 passed
- Tests that the Builder never saw: 4 of 4 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| RemoveRoomTest: req_18_b_without_the_confirmed_number_the_room_and_bookings_stay | passed |
| RemoveRoomTest: req_18_c_past_bookings_are_still_stored | passed |
| RemoveRoomTest: req_18_d_a_removed_room_cannot_be_booked_from_an_old_screen | passed |
| RemoveRoomTest: req_18_e_staff_cannot_remove_a_room | passed |
| RemoveRoomTest: req_18_a_the_room_goes_and_its_3_future_bookings_are_cancelled | passed |
| ShowCancellationsTest: req_16_b_a_booking_of_a_removed_room_keeps_the_rooms_name_and_is_marked | passed |
| ShowCancellationsTest: req_16_a_a_booking_cancelled_by_the_manager_is_marked_for_its_owner | passed |

## Failed tests

None
