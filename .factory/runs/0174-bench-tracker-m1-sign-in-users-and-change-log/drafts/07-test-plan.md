# Test plan: Bench Tracker M1, sign-in, users and change log

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.b | `Req01SignInMessageTest.req_1_b_wrong_password_and_unknown_email_get_the_one_message` | fails: the message is the old wording |
| REQ-1.c | `Req01SignInMessageTest.req_1_c_a_deactivated_user_gets_the_one_message` | fails: the message is the old wording |
| REQ-3.b | `Req03RecoveryCodeTest.req_3_b_an_unused_recovery_code_signs_in_past_the_code_step` | passes: sign-in with a recovery code, this must stay |
| REQ-3.c | `Req03RecoveryCodeTest.req_3_c_a_used_recovery_code_is_refused` | passes: sign-in with a recovery code, this must stay |
| REQ-4.a | `Req04ResetAuthenticatorTest.req_4_a_reset_removes_authenticator_and_codes_and_keeps_the_password` | fails: there is no reset-authenticator call |
| REQ-4.b | `Req04ResetAuthenticatorTest.req_4_b_reset_ends_the_signed_in_session` | fails: there is no reset-authenticator call |
| REQ-4.c | `Req04ResetAuthenticatorTest.req_4_c_an_admin_cannot_reset_their_own_authenticator` | fails: 404, there is no such call |
| REQ-5.a | `req5-sign-out.test.tsx` [REQ-5.a] shows the sign-in page and no data of the person | passes: sign-out, this must stay |
| REQ-6.a | `req6-ended.test.tsx` [REQ-6.a] the next action shows the sign-in page | fails: the page stays and shows an error |
| REQ-7.a | `Req07LockTest.req_7_a_after_five_wrong_tries_the_correct_password_is_refused` | passes: the lock, this must stay |
| REQ-7.d | `Req07LockTest.req_7_d_a_temporary_password_does_not_end_the_lock` | fails: there is no temporary-password call |
| REQ-7.e | `Req07LockTest.req_7_e_tries_during_a_lock_change_nothing_and_one_lock_is_logged` | fails: there is no change log file |
| REQ-7.g | `Req07LockTest.req_7_g_after_a_lock_ends_four_wrong_tries_do_not_lock` | passes: the lock, this must stay |
| REQ-8.a | `Req08NewPasswordTest.req_8_a_twelve_characters_are_accepted_and_the_temporary_one_stops` | passes: the new password step, this must stay |
| REQ-8.b | `Req08NewPasswordTest.req_8_b_eleven_characters_the_temporary_one_and_129_are_refused` | passes: the new password step, this must stay |
| REQ-8.c | `Req08NewPasswordTest.req_8_c_nothing_else_works_before_the_new_password` | passes: the new password step, this must stay |
| REQ-9.a | `Req09MeTest.req_9_a_a_recruiter_and_a_delivery_manager_get_their_name_and_role` | fails: the recruiter role does not exist |
| REQ-9.a | `req9-home.test.tsx` [REQ-9.a] a recruiter sees name, role and sign-out, and no admin links | fails: the role is not shown |
| REQ-9.b | `req9-home.test.tsx` [REQ-9.b] an admin also sees links to user management and the change log | passes: the admin links, this must stay |
| REQ-10.a | `Req10AdminOnlyTest.req_10_a_a_recruiter_is_refused_every_list_and_file` | fails: the role can not be given |
| REQ-10.b | `Req10AdminOnlyTest.req_10_b_without_sign_in_every_list_and_file_is_refused` | passes: refused without sign-in, this must stay |
| REQ-10.c | `Req10AdminOnlyTest.req_10_c_a_delivery_manager_cannot_add_or_change_a_user` | fails: the role can not be given |
| REQ-11.a | `Req11UserListTest.req_11_a_thirty_users_are_listed_by_name_with_role_and_state` | fails: recruiters can not be added |
| REQ-12.a | `Req12AddUserTest.req_12_a_a_delivery_manager_is_added_as_active` | fails: the delivery manager role does not exist |
| REQ-12.b | `Req12AddUserTest.req_12_b_an_email_in_other_capitals_is_in_use` | fails: the answer has no code EMAIL_IN_USE |
| REQ-12.c | `Req12AddUserTest.req_12_c_wrong_input_adds_nobody` | passes: wrong input is refused, this must stay |
| REQ-13.a | `Req13EditUserTest.req_13_a_a_new_name_shows_and_the_user_stays_signed_in` | fails: users can not be edited |
| REQ-13.b | `Req13EditUserTest.req_13_b_an_email_in_use_is_refused_and_nothing_changes` | fails: 404, users can not be edited |
| REQ-13.c | `Req13EditUserTest.req_13_c_after_an_email_change_only_the_new_one_signs_in` | fails: users can not be edited |
| REQ-14.a | `Req14DeactivateTest.req_14_a_a_deactivated_user_is_out_at_once_and_cannot_sign_in` | passes: deactivating, this must stay |
| REQ-14.b | `Req14DeactivateTest.req_14_b_a_second_deactivation_adds_no_entry` | fails: there is no change log file |
| REQ-15.a | `Req15ReactivateTest.req_15_a_a_reactivated_user_signs_in_as_before` | fails: there is no reactivate call |
| REQ-15.b | `Req15ReactivateTest.req_15_b_reactivating_an_active_user_adds_no_entry` | fails: 404, there is no reactivate call |
| REQ-16.a | `Req16TemporaryPasswordTest.req_16_a_the_old_password_stops_and_the_temporary_one_must_be_replaced` | fails: there is no temporary-password call |
| REQ-16.b | `Req16TemporaryPasswordTest.req_16_b_eleven_characters_are_refused_and_the_old_password_works` | fails: there is no temporary-password call |
| REQ-16.c | `Req16TemporaryPasswordTest.req_16_c_an_admin_cannot_set_their_own_temporary_password` | fails: there is no temporary-password call |
| REQ-17.a | `Req17SignOutOnChangeTest.req_17_a_a_role_change_ends_the_session` | fails: a role can not be changed |
| REQ-18.a | `Req18LastAdminTest.req_18_a_the_only_admin_cannot_be_deactivated_or_given_another_role` | fails: 400 instead of 409, and a role can not be changed |
| REQ-18.b | `Req18LastAdminTest.req_18_b_two_admins_deactivating_each_other_leave_one` | fails: both admins are deactivated |
| REQ-18.c | `Req18LastAdminTest.req_18_c_a_deactivated_admin_does_not_count` | fails: 400 instead of 409 |
| REQ-19.b | `Req19NoDeleteTest.req_19_b_a_request_to_delete_a_user_is_refused` | passes: no delete, this must stay |
| REQ-20.b | `Req20SecretsTest.req_20_b_no_password_or_hash_is_in_answers_log_files_or_program_log` | fails: recruiters can not be added |
| REQ-20.c | `Req20SecretsTest.req_20_c_setup_shows_and_stores_no_supplied_password` | fails: there is no setup command; the app keeps running |
| REQ-21.a | `Req21EntriesTest.req_21_a_a_role_change_holds_who_whom_old_new_and_time` | fails: users can not be edited |
| REQ-21.b | `Req21EntriesTest.req_21_b_account_events_are_logged` | fails: the account calls are missing |
| REQ-21.c | `Req21EntriesTest.req_21_c_sign_ins_failed_tries_downloads_and_empty_saves_add_nothing` | fails: there is no change log file |
| REQ-21.d | `Req21EntriesTest.req_21_d_an_edit_that_cannot_be_logged_is_not_made` | fails: users can not be edited |
| REQ-22.a | `Req22PagesTest.req_22_a_120_entries_come_newest_first_in_pages_of_50` | fails: users can not be edited |
| REQ-23.a | `Req23FilterTest.req_23_a_all_filters_apply_together` | fails: users can not be edited |
| REQ-23.c | `Req23FilterTest.req_23_c_a_from_date_after_the_to_date_is_refused` | fails: no DATES_WRONG answer |
| REQ-24.a | `Req24LogCsvTest.req_24_a_the_file_holds_all_120_newest_first_in_utc` | fails: users can not be edited |
| REQ-24.b | `Req24LogCsvTest.req_24_b_no_match_gives_only_the_header_row` | fails: users can not be edited |
| REQ-25.a | `Req25UserCsvTest.req_25_a_the_file_holds_all_eight_with_their_state` | fails: recruiters can not be added |
| REQ-25.b | `Req25UserCsvTest.req_25_b_a_non_admin_is_refused_the_file` | passes: admin only, this must stay |
| REQ-26.a | `Req26FormulaTest.req_26_a_names_that_look_like_formulas_are_harmless_in_the_user_file` | fails: there is no user file |
| REQ-26.b | `Req26FormulaTest.req_26_b_commas_quotes_and_accents_stay_in_one_readable_cell` | fails: there is no user file |
| REQ-27.b | `Req27UnchangedLogTest.req_27_b_no_request_edits_or_deletes_an_entry` | passes: entries stay, this must stay |
| REQ-29.a | `Req29SetupTest.req_29_a_b_d_setup_makes_the_eight_users_with_the_supplied_passwords` | fails: there is no setup command; the app keeps running |
| REQ-29.c | `Req29SetupTest.req_29_c_running_setup_again_adds_nobody_and_keeps_changes` | fails: there is no setup command; the app keeps running |
| REQ-30.a | `req30-no-sign-up.test.tsx` [REQ-30.a] has no way to register | passes: no self sign-up, this must stay |
| REQ-30.b | `Req30NoSignUpTest.req_30_b_a_stranger_cannot_create_a_user` | passes: no self sign-up, this must stay |

## Not tested
- REQ-1.a: no own test. The app's `SignInTest` signs in all the way, and the tests for REQ-9.a and REQ-4.a do too.
- REQ-2.a: no own test. The app's `SignInTest` and the test for REQ-8.c cover that nothing works before the steps are done.
- REQ-2.b: no own test. The app's `SignInTest` covers refused codes, and a reviewer checks the code step.
- REQ-3.a: no own test. The test for REQ-3.b checks that setup gives 10 recovery codes.
- REQ-5.b: going back in a real browser after sign-out. A person checks it.
- REQ-6.b: needs 29 minutes to pass. A reviewer checks that the session timeout stays 30 minutes; REQ-6.a is tested only for what the screen does once the server says the sign-in ended.
- REQ-7.b: needs 15 minutes to pass. A reviewer checks the lock time.
- REQ-7.c: no own test. The app clears the count at a complete sign-in today; a reviewer checks that it stays so.
- REQ-7.f: needs 14 and 15 minutes to pass. REQ-7.e checks that a try during a lock does not move its end.
- REQ-8.d: needs 30 days to pass. A reviewer checks that temporary passwords have no end date.
- REQ-11.b: what the screen shows when the list cannot be loaded. The new screen's parts are not named; a person checks it.
- REQ-12.d: saving over a lost connection, on the screen. A person checks it; REQ-12.b proves that one email can't be added twice.
- REQ-17.b: that no message is sent. The app has no mail server in tests; a reviewer checks that account changes send nothing.
- REQ-19.a: no delete button on the screen. A person checks it; REQ-19.b tests the server.
- REQ-20.a: no own test. The app's `SignInTest` and `TeamTest` check stored hashes, and the setup test for REQ-29.a checks the set-up users.
- REQ-22.b: how an entry looks, with local time. A person checks it; REQ-21.a tests what it holds.
- REQ-22.c: the message when the log cannot be loaded. A person checks it.
- REQ-23.b: the message when nothing matches. A person checks it.
- REQ-24.c: the message when a download fails. A person checks it.
- REQ-27.a: no edit or delete button on the screen. A person checks it; REQ-27.b tests the server.
- REQ-28.a, REQ-28.b: the design does not name the methods of the shared change logging and CSV download, so a test for a made-up kind and list would not compile. A reviewer checks it, and the Builder can add such tests.
- REQ-29.b, REQ-29.d: no own test. The test for REQ-29.a checks that each user has the supplied password and must replace it.
- REQ-31.a: a 360 px screen needs a real browser. The browser tests in `e2e/` or a person check it.
- REQ-31.b: saving and signing in without a connection. A person checks it.
