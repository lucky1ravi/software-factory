# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 351 of 351 passed
- Tests that the Builder never saw: 4 of 4 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| M2Req05TwoEditorsTest: req_5_c_a_renamed_skill_does_not_count_as_a_change | passed |
| M2Req05TwoEditorsTest: req_5_a_the_second_save_is_refused_and_changes_nothing | passed |
| M2Req05TwoEditorsTest: req_5_b_after_loading_the_new_values_the_save_succeeds | passed |
| M2Req15RenameTest: req_15_b_a_rename_to_another_skills_name_is_refused | passed |
| M2Req15RenameTest: req_15_a_a_renamed_skill_shows_on_the_list_and_on_three_positions | passed |
| M2Req15RenameTest: req_15_c_only_the_admin_renames | passed |
| M2Req15RenameTest: req_15_e_a_rename_of_a_name_that_has_changed_is_refused | passed |
| M2Req16NoDeleteTest: req_16_b_delete_calls_are_refused_and_the_records_stay | passed |
| M2Req18SkillLogTest: req_18_a_an_added_skill_is_logged_with_who_name_and_time | passed |
| M2Req18SkillLogTest: req_18_b_a_rename_of_a_used_skill_makes_one_entry | passed |
| m2-req15-rename.test.tsx: [REQ-15.a] the admin renames a skill on the Skills screen | passed |
| m2-req15-rename.test.tsx: [REQ-15.c] a delivery manager is offered no rename | passed |
| m2-req15-rename.test.tsx: [REQ-15.e] a rename overtaken by another offers to load the new name | passed |
| m2-req16-no-delete.test.tsx: [REQ-16.a] an admin is offered no delete on a position or on the Skills screen | passed |
| m2-req5-two-editors.test.tsx: [REQ-5.a] the second save is refused and offers to load the new values | passed |
| m2-req5-two-editors.test.tsx: [REQ-5.b] after loading the new values, a new save succeeds | passed |

## Failed tests

None
