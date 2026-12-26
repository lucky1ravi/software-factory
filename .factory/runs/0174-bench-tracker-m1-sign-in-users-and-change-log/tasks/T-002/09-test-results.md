# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 65 of 65 passed
- Tests that the Builder never saw: 5 of 5 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| Req10AdminOnlyTest: req_10_a_a_recruiter_is_refused_every_list_and_file | passed |
| Req10AdminOnlyTest: req_10_b_without_sign_in_every_list_and_file_is_refused | passed |
| Req10AdminOnlyTest: req_10_c_a_delivery_manager_cannot_add_or_change_a_user | passed |
| Req11UserListTest: req_11_a_thirty_users_are_listed_by_name_with_role_and_state | passed |
| Req12AddUserTest: req_12_c_wrong_input_adds_nobody | passed |
| Req12AddUserTest: req_12_b_an_email_in_other_capitals_is_in_use | passed |
| Req12AddUserTest: req_12_a_a_delivery_manager_is_added_as_active | passed |
| Req19NoDeleteTest: req_19_b_a_request_to_delete_a_user_is_refused | passed |
| Req30NoSignUpTest: req_30_b_a_stranger_cannot_create_a_user | passed |
| req9-home.test.tsx: [REQ-9.a] a recruiter sees name, role and sign-out, and no admin links | passed |
| req9-home.test.tsx: [REQ-9.b] an admin also sees links to user management and the change log | passed |

## Failed tests

None
