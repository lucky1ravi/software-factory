# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 290 of 290 passed
- Tests that the Builder never saw: 1 of 1 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| M2Req07StatusFilterTest: req_7_a_picking_open_lists_only_open_positions | passed |
| M2Req07StatusFilterTest: req_7_d_an_empty_status_lists_every_status | passed |
| M2Req08SkillFilterTest: req_8_b_a_skill_no_position_has_matches_nothing | passed |
| M2Req08SkillFilterTest: req_8_a_picking_a_skill_lists_the_positions_that_have_it | passed |
| m2-req7-status.test.tsx: [REQ-7.b] a status that no position has shows that none match | passed |
| m2-req7-status.test.tsx: [REQ-7.c] picking a status on page 2 shows page 1 of the matches | passed |
| m2-req7-status.test.tsx: [REQ-7.d] back on all statuses, every status is listed again | passed |
| m2-req8-skill.test.tsx: [REQ-8.b] the filter offers a skill that no position has, and then none match | passed |

## Failed tests

None
