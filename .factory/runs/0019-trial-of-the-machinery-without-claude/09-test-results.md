# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 39 of 39 passed
- Tests that the Builder never saw: 2 of 2 passed
- Code that the tests reach: 49.7%, before 13.0%

## Acceptance tests

| Test | Result |
| --- | --- |
| HeldKeepsPlaceTest: req_1_c_recalled_customer_sees_their_old_place_after_others_were_called | passed |
| HeldKeepsPlaceTest: req_1_a_recalled_customer_is_served_before_those_who_came_later | passed |
| HeldKeepsPlaceTest: req_1_b_customer_held_during_service_keeps_their_place | passed |
| HeldKeepsPlaceTest: req_1_d_held_appointment_customer_keeps_their_place_among_appointments | passed |
| SkippedGoesBackTest: req_2_a_skipped_customer_goes_to_the_back | passed |
| SkippedGoesBackTest: req_2_b_customer_who_was_held_earlier_still_goes_to_the_back_when_skipped | passed |

## Failed tests

None
