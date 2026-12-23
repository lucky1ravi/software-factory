# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 41 of 41 passed
- Tests that the Builder never saw: 2 of 2 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| OfferOnlyOpenableCounterTest: req_1_b_a_counter_that_is_on_with_deactivated_staff_is_not_offered | passed |
| OfferOnlyOpenableCounterTest: req_1_d_a_later_counter_that_can_be_opened_is_offered | passed |
| OfferOnlyOpenableCounterTest: req_1_f_a_counter_of_another_department_is_not_offered | passed |
| OfferOnlyOpenableCounterTest: req_1_c_a_counter_that_is_off_without_staff_is_not_offered | passed |
| OfferOnlyOpenableCounterTest: req_1_e_a_switched_off_staffed_counter_is_offered_and_opens | passed |
| OfferOnlyOpenableCounterTest: req_1_a_a_counter_that_is_on_without_staff_is_not_offered | passed |
| SayWhatIsMissingTest: req_2_a_a_counter_with_deactivated_staff_is_named_as_needing_staff | passed |
| SayWhatIsMissingTest: req_2_b_with_every_counter_open_it_still_advises_without_a_button | passed |

## Failed tests

None
