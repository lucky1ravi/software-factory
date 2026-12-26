# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 158 of 158 passed
- Tests that the Builder never saw: 3 of 3 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| Req04ResetAuthenticatorTest: req_4_a_reset_removes_authenticator_and_codes_and_keeps_the_password | passed |
| Req04ResetAuthenticatorTest: req_4_c_an_admin_cannot_reset_their_own_authenticator | passed |
| Req04ResetAuthenticatorTest: req_4_b_reset_ends_the_signed_in_session | passed |
| Req07LockTest: req_7_d_a_temporary_password_does_not_end_the_lock | passed |
| Req07LockTest: req_7_g_after_a_lock_ends_four_wrong_tries_do_not_lock | passed |
| Req07LockTest: req_7_a_after_five_wrong_tries_the_correct_password_is_refused | passed |
| Req07LockTest: req_7_e_tries_during_a_lock_change_nothing_and_one_lock_is_logged | passed |
| Req16TemporaryPasswordTest: req_16_b_eleven_characters_are_refused_and_the_old_password_works | passed |
| Req16TemporaryPasswordTest: req_16_c_an_admin_cannot_set_their_own_temporary_password | passed |
| Req16TemporaryPasswordTest: req_16_a_the_old_password_stops_and_the_temporary_one_must_be_replaced | passed |
| Req21EntriesTest: req_21_b_account_events_are_logged | passed |
| Req21EntriesTest: req_21_a_a_role_change_holds_who_whom_old_new_and_time | passed |
| Req21EntriesTest: req_21_d_an_edit_that_cannot_be_logged_is_not_made | passed |
| Req21EntriesTest: req_21_c_sign_ins_failed_tries_downloads_and_empty_saves_add_nothing | passed |

## Failed tests

None
