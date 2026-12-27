# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 230 of 230 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| M2Req12SkillsTest: req_12_a_skills_are_ordered_by_name_ignoring_capitals | passed |
| M2Req12SkillsTest: req_12_d_someone_not_signed_in_gets_no_skills | passed |
| m2-req12-skills.test.tsx: [REQ-12.a] a delivery manager sees the skills in order of name | passed |
| m2-req12-skills.test.tsx: [REQ-12.b] with no skills the screen says there are none yet | passed |
| m2-req12-skills.test.tsx: [REQ-12.c] without a connection the screen says it could not load | passed |
| m2-req13-add-skill.test.tsx: [REQ-13.e] without a connection the screen says the save failed and keeps the name | passed |

## Failed tests

None
