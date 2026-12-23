# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 38 of 38 passed
- Tests that the Builder never saw: 1 of 1 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| BookingEndsByClosingTest: req_2_a_booking_a_slot_that_ends_after_closing_is_refused | passed |
| BookingEndsByClosingTest: req_2_b_booking_a_slot_that_ends_exactly_at_closing_works | passed |
| OfferedSlotsEndByClosingTest: req_1_c_a_slot_ending_exactly_at_closing_is_still_offered | passed |
| OfferedSlotsEndByClosingTest: req_1_a_a_45_minute_slot_ending_after_closing_is_not_offered | passed |
| OfferedSlotsEndByClosingTest: req_1_b_the_last_45_minute_slot_that_fits_is_still_offered | passed |

## Failed tests

None
