# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 329 of 329 passed
- Tests that the Builder never saw: 4 of 4 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| M2Req02DateOpenedTest: req_2_b_tomorrow_in_india_is_refused_when_adding_and_editing | passed |
| M2Req02DateOpenedTest: req_2_c_a_date_a_year_ago_and_today_are_saved | passed |
| M2Req02DateOpenedTest: req_2_d_an_empty_date_is_refused | passed |
| M2Req02DateOpenedTest: req_2_a_today_is_the_date_in_india | passed |
| M2Req03EditTest: req_3_c_a_delivery_manager_cannot_edit | passed |
| M2Req03EditTest: req_3_a_a_new_title_and_date_are_shown_after_saving | passed |
| M2Req03EditTest: req_3_b_an_edit_without_skills_or_location_changes_nothing | passed |
| M2Req04StatusTest: req_4_a_a_cancelled_position_stays_in_the_list | passed |
| M2Req04StatusTest: req_4_b_reopening_keeps_the_date_opened | passed |
| M2Req04StatusTest: req_4_d_a_delivery_manager_cannot_change_the_status | passed |
| M2Req17PositionLogTest: req_17_a_a_status_change_names_who_what_old_new_and_time | passed |
| M2Req17PositionLogTest: req_17_b_a_new_position_is_logged_with_its_six_values | passed |
| M2Req17PositionLogTest: req_17_c_a_refused_save_or_one_that_changes_nothing_adds_no_entry | passed |
| M2Req17PositionLogTest: req_17_d_a_save_that_cannot_be_logged_is_not_made | passed |
| m2-req17-log-filter.test.tsx: [REQ-17.b] the change log's kind filter offers Position and Skill | passed |
| m2-req17-log-filter.test.tsx: [REQ-17.b] the change log's kind filter still offers User | passed |
| m2-req2-date.test.tsx: [REQ-2.a] a new position shows India's date from the server, not the device's | passed |
| m2-req3-edit.test.tsx: [REQ-3.d] without a connection an edit says the save failed and keeps what was typed | passed |

## Failed tests

None
