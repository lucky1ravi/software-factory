# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 49 of 49 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| BookARoomTest: req_7_a_a_booking_appears_on_the_day_under_the_persons_name | passed |
| BookARoomTest: req_7_b_a_bad_title_or_time_is_refused_with_a_reason | passed |
| OfficeTimeTest: req_12_a_10_00_is_india_time_even_on_a_machine_in_another_zone | passed |
| RoomsForADayTest: req_5_a_the_three_rooms_are_there_with_their_sizes_and_free | passed |
| RoomsForADayTest: req_5_b_a_booked_hour_shows_with_its_start_and_end | passed |
| WhoBookedTest: req_6_b_a_stranger_sees_no_names_or_titles | passed |
| WhoBookedTest: req_6_a_a_colleagues_name_and_title_are_shown | passed |

## Failed tests

None
