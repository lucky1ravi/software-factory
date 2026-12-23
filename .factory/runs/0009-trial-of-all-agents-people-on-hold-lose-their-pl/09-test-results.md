# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 42 of 42 passed
- Tests that the Builder never saw: 2 of 2 passed
- Code that the tests reach: 46.7%, before 13.0%

## Acceptance tests

| Test | Result |
| --- | --- |
| HoldKeepsPlaceTest: req_1_b_recalled_customer_sees_nobody_ahead | passed |
| HoldKeepsPlaceTest: req_1_c_customer_held_during_service_keeps_the_place | passed |
| HoldKeepsPlaceTest: req_1_d_recalled_customer_stays_behind_a_checked_in_appointment | passed |
| HoldKeepsPlaceTest: req_1_a_recalled_customer_is_called_before_those_who_came_later | passed |
| SkipGoesToBackTest: req_2_a_skipped_customer_goes_to_the_back | passed |
| SkipGoesToBackTest: req_2_b_held_keeps_the_place_and_skipped_goes_to_the_back | passed |

## Failed tests

None
