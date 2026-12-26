# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 113 of 116 passed
- Tests that the Builder never saw: 2 of 4 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| Req13EditUserTest: req_13_b_an_email_in_use_is_refused_and_nothing_changes | passed |
| Req13EditUserTest: req_13_a_a_new_name_shows_and_the_user_stays_signed_in | passed |
| Req13EditUserTest: req_13_c_after_an_email_change_only_the_new_one_signs_in | passed |
| Req17SignOutOnChangeTest: req_17_a_a_role_change_ends_the_session | passed |
| Req18LastAdminTest: req_18_c_a_deactivated_admin_does_not_count | passed |
| Req18LastAdminTest: req_18_b_two_admins_deactivating_each_other_leave_one | passed |
| Req18LastAdminTest: req_18_a_the_only_admin_cannot_be_deactivated_or_given_another_role | passed |
| Req22PagesTest: req_22_a_120_entries_come_newest_first_in_pages_of_50 | passed |

## Failed tests

- TeamTest: aSwitchedOffPersonIsOutAtOnce: Status expected:<400> but was:<409>
