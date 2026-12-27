# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 201 of 201 passed
- Tests that the Builder never saw: 3 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| CodeBeforePasswordTest: req_7_g_deactivated_after_the_code_the_new_password_is_not_saved | passed |
| CodeBeforePasswordTest: req_7_c_a_wrong_code_does_not_open_the_new_password_and_is_counted | passed |
| CodeBeforePasswordTest: req_7_d_a_new_password_without_the_code_is_refused | passed |
| CodeBeforePasswordTest: req_7_h_a_refused_password_can_be_corrected_without_another_code | passed |
| CodeBeforePasswordTest: req_7_a_without_an_authenticator_the_new_password_still_comes_first | passed |
| CodeBeforePasswordTest: req_7_e_stopping_after_the_code_signs_nobody_in_and_asks_again | passed |
| CodeBeforePasswordTest: req_7_b_code_then_new_password_signs_in_without_a_second_code | passed |
| CodeBeforePasswordTest: req_7_a_after_the_temporary_password_comes_the_code | passed |
| RecoveryBeforePasswordTest: req_8_b_a_recovery_code_is_spent_even_when_the_user_stops | passed |
| RecoveryBeforePasswordTest: req_8_c_a_wrong_recovery_code_does_not_open_the_new_password | passed |
| RecoveryBeforePasswordTest: req_8_a_a_recovery_code_leads_to_the_new_password_and_then_signs_in | passed |
| RecoveryBeforePasswordTest: req_8_d_a_refused_password_needs_no_second_recovery_code | passed |
| Req16TemporaryPasswordTest: req_7_a_a_temporary_password_of_eleven_characters_is_refused | passed |
| Req16TemporaryPasswordTest: req_7_a_the_old_password_stops_and_the_temporary_one_is_taken | passed |
| Req16TemporaryPasswordTest: req_7_a_an_admin_cannot_set_their_own_temporary_password | passed |

## Failed tests

None
