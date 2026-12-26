# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 87 of 87 passed
- Tests that the Builder never saw: 1 of 1 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| Req01SignInMessageTest: req_1_b_wrong_password_and_unknown_email_get_the_one_message | passed |
| Req01SignInMessageTest: req_1_c_a_deactivated_user_gets_the_one_message | passed |
| Req03RecoveryCodeTest: req_3_b_an_unused_recovery_code_signs_in_past_the_code_step | passed |
| Req03RecoveryCodeTest: req_3_c_a_used_recovery_code_is_refused | passed |
| Req08NewPasswordTest: req_8_a_twelve_characters_are_accepted_and_the_temporary_one_stops | passed |
| Req08NewPasswordTest: req_8_b_eleven_characters_the_temporary_one_and_129_are_refused | passed |
| Req08NewPasswordTest: req_8_c_nothing_else_works_before_the_new_password | passed |
| req30-no-sign-up.test.tsx: [REQ-30.a] has no way to register | passed |
| req5-sign-out.test.tsx: [REQ-5.a] shows the sign-in page and no data of the person | passed |
| req6-ended.test.tsx: [REQ-6.a] the next action shows the sign-in page | passed |

## Failed tests

None
