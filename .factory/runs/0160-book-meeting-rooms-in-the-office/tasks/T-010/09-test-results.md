# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 125 of 125 passed
- Tests that the Builder never saw: 4 of 4 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| SwitchOffTest: req_3_c_a_switched_off_person_who_is_signed_in_cannot_book | passed |
| SwitchOffTest: req_3_d_staff_cannot_switch_off_and_the_manager_not_their_own | passed |
| SwitchOffTest: req_3_a_switching_off_cancels_the_future_bookings_and_stops_sign_in | passed |
| SwitchOffTest: req_3_b_without_the_confirmed_number_nothing_changes | passed |

## Failed tests

None
