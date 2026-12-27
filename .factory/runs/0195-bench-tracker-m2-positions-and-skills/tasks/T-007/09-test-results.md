# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 304 of 304 passed
- Tests that the Builder never saw: 3 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| M2Req06ListTest: req_6_e_another_companys_positions_and_skills_are_not_shown | passed |
| M2Req06ListTest: req_6_d_a_member_is_refused_positions_and_skills | passed |
| M2Req06ListTest: req_6_a_fifty_newest_first_and_the_other_ten_on_page_two | passed |
| M2Req06ListTest: req_6_d_someone_not_signed_in_is_refused | passed |
| M2Req09LocationFilterTest: req_9_a_one_location_in_three_spellings_is_offered_once | passed |
| M2Req09LocationFilterTest: req_9_b_without_positions_no_location_is_offered | passed |
| m2-req6-list.test.tsx: [REQ-6.a] a delivery manager has links to Positions and Skills | passed |
| m2-req6-list.test.tsx: [REQ-6.b] with no positions the page says there are none yet | passed |
| m2-req6-list.test.tsx: [REQ-6.c] without a connection the page says it could not load | passed |
| m2-req6-list.test.tsx: [REQ-6.d] a Member gets no link to Positions or Skills | passed |

## Failed tests

None
