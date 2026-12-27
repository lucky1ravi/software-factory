# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 275 of 277 passed
- Tests that the Builder never saw: 4 of 5 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| M2Req01AddPositionTest: req_1_d_two_positions_with_the_same_code_name_and_title_are_both_kept | passed |
| M2Req01AddPositionTest: req_1_e_a_delivery_manager_cannot_add_a_position | passed |
| M2Req01AddPositionTest: req_1_c_values_over_a_limit_are_refused_with_the_limit | passed |
| M2Req01AddPositionTest: req_1_b_empty_or_blank_fields_are_named_and_nothing_is_saved | passed |
| M2Req01AddPositionTest: req_1_f_the_same_form_sent_twice_adds_one_position | passed |
| M2Req01AddPositionTest: req_1_a_a_recruiter_and_an_admin_add_a_position_with_its_values | passed |
| M2Req10OpenOneTest: req_10_a_a_delivery_manager_opens_a_position_with_all_six_values | passed |
| M2Req10OpenOneTest: req_10_b_an_unknown_or_foreign_position_is_not_found | passed |
| m2-req1-add.test.tsx: [REQ-1.a] a saved position is shown with its values | passed |
| m2-req1-add.test.tsx: [REQ-1.c] a refusal lists every problem and keeps what was typed, uncut | passed |
| m2-req1-add.test.tsx: [REQ-1.f] two presses of Save add one position | passed |
| m2-req1-add.test.tsx: [REQ-1.g] without a connection the form says the save failed and never sends it later | passed |
| m2-req10-one.test.tsx: [REQ-10.a] a delivery manager opens a position, sees six values and no edit action | passed |
| m2-req10-one.test.tsx: [REQ-10.b] an address of no position says it was not found | passed |
| m2-req10-one.test.tsx: [REQ-10.c] without a connection one position says it could not load | passed |

## Failed tests

- SkillTest: a_member_and_unnamed_calls_are_refused: expected: 403 but was: 200
