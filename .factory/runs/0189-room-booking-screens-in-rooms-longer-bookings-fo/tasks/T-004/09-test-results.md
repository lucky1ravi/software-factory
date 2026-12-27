# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 178 of 178 passed
- Tests that the Builder never saw: 5 of 5 passed
- Hidden tests that run again with a later task: 6

## Acceptance tests

| Test | Result |
| --- | --- |
| ManagerThreeHoursTest: req_7_f_the_same_3_hour_booking_sent_again_is_still_one | passed |
| ManagerThreeHoursTest: req_7_d_staff_still_book_2_hours | passed |
| ManagerThreeHoursTest: req_7_c_staff_cannot_book_2_and_a_half_hours | passed |
| ManagerThreeHoursTest: req_7_b_the_manager_cannot_book_3_and_a_half_hours | passed |
| ManagerThreeHoursTest: req_7_a_the_manager_books_3_hours | passed |
| ManagerThreeHoursTest: req_7_e_3_hours_over_another_booking_are_refused | passed |

## Failed tests

None
