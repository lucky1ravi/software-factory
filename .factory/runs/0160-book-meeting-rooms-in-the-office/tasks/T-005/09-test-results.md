# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 56 of 56 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| NoOverlapTest: req_8_a_an_overlapping_time_is_refused_as_taken | passed |
| NoOverlapTest: req_8_b_one_booking_may_start_when_another_ends | passed |
| NoOverlapTest: req_8_c_of_two_people_at_the_same_moment_exactly_one_gets_the_room | passed |
| NoOverlapTest: req_8_d_pressing_book_twice_makes_one_booking | passed |

## Failed tests

None
