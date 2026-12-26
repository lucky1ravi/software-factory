# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 91 of 91 passed
- Tests that the Builder never saw: 6 of 6 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| CancelOwnTest: req_14_a_a_cancelled_booking_is_marked_and_the_time_is_free | passed |
| CancelOwnTest: req_14_c_another_persons_booking_cannot_be_cancelled | passed |
| CancelOwnTest: req_14_d_cancelling_again_changes_nothing_and_says_it_is_cancelled | passed |
| CancelOwnTest: req_14_b_a_started_booking_stays | passed |
| ManagerCancelsTest: req_15_a_the_manager_cancels_a_staff_booking_and_the_time_is_free | passed |
| ManagerCancelsTest: req_15_b_the_manager_cannot_cancel_a_started_booking | passed |
| MyBookingsTest: req_13_b_a_person_without_bookings_gets_an_empty_list | passed |
| MyBookingsTest: req_13_a_own_bookings_of_two_rooms_earliest_first_and_nobody_elses | passed |
| ThreeToComeTest: req_10_b_a_cancelled_booking_no_longer_counts | passed |
| ThreeToComeTest: req_10_c_two_at_the_same_moment_with_2_bookings_make_only_one_more | passed |
| ThreeToComeTest: req_10_a_a_fourth_booking_is_refused | passed |
| ThreeToComeTest: req_10_b_an_ended_booking_no_longer_counts | passed |

## Failed tests

None
