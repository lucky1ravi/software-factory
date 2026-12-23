# Test plan: Choose a new password by yourself

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `Req01AskForLinkTest.req_1_a_a_customer_gets_one_email_with_a_link` | fails: the request is answered with 401 |
| REQ-1.b | `Req01AskForLinkTest.req_1_b_staff_and_admin_get_a_link_with_the_same_steps` | fails: the request is answered with 401 |
| REQ-1.b | `Req01AskForLinkTest.req_1_b_login_with_the_existing_password_still_works` | passes: this must stay |
| REQ-1.c | `Req01AskForLinkTest.req_1_c_an_empty_or_incomplete_address_is_refused` | fails: 401 instead of 400 |
| REQ-2.a | `Req02NoAccountHintTest.req_2_a_an_unknown_address_gets_no_email` | fails: the request is answered with 401 |
| REQ-2.b | `Req02NoAccountHintTest.req_2_b_the_answer_is_the_same_with_and_without_an_account` | fails: the request is answered with 401 |
| REQ-3.a | `Req03DeactivatedTest.req_3_a_a_deactivated_account_gets_the_same_answer_and_no_email` | fails: the request is answered with 401 |
| REQ-3.b | `Req03DeactivatedTest.req_3_b_a_link_stops_working_when_the_account_is_deactivated` | fails: no link can be requested |
| REQ-4.a | `Req04LimitTest.req_4_a_the_fifth_request_still_sends_an_email` | fails: no link can be requested |
| REQ-4.b | `Req04LimitTest.req_4_b_the_sixth_request_sends_nothing_and_the_last_link_still_works` | fails: no link can be requested |
| REQ-4.c | `Req04LimitTest.req_4_c_the_limit_counts_each_address_by_itself` | fails: no link can be requested |
| REQ-4.d | `Req04LimitTest.req_4_d_a_new_email_is_sent_60_minutes_after_the_first_request` | fails: no link can be requested |
| REQ-5.a | `Req05ExpiryTest.req_5_a_a_link_works_after_59_minutes` | fails: no link can be requested |
| REQ-5.b | `Req05ExpiryTest.req_5_b_a_link_is_refused_after_61_minutes` | fails: no link can be requested |
| REQ-5.c | `Req05ExpiryTest.req_5_c_a_used_link_changes_nothing` | fails: no link can be requested |
| REQ-5.d | `Req05ExpiryTest.req_5_d_a_link_opened_in_time_is_refused_when_saved_too_late` | fails: no link can be requested |
| REQ-6.a | `Req06ReplaceTest.req_6_a_the_newer_link_works` | fails: no link can be requested |
| REQ-6.b | `Req06ReplaceTest.req_6_b_the_older_link_is_refused` | fails: no link can be requested |
| REQ-7.a | `Req07NewPasswordTest.req_7_a_the_new_password_replaces_the_old_one` | fails: no link can be requested |
| REQ-7.b | `Req07NewPasswordTest.req_7_b_two_different_passwords_are_refused_and_the_link_still_works` | fails: no link can be requested |
| REQ-7.c | `Req07NewPasswordTest.req_7_c_a_password_that_breaks_a_rule_is_refused_with_the_rule` | fails: no link can be requested |
| REQ-7.c | `Req07NewPasswordTest.req_7_c_registration_keeps_its_password_rule` | passes: this must stay |
| REQ-8.a | `Req08LogoutTest.req_8_a_both_devices_of_a_customer_are_logged_out` | fails: no link can be requested |
| REQ-8.a | `Req08LogoutTest.req_8_a_a_password_set_by_the_admin_still_ends_no_session` | passes: this must stay |
| REQ-8.b | `Req08LogoutTest.req_8_b_only_the_new_password_logs_in_again` | fails: no link can be requested |
| REQ-8.c | `Req08LogoutTest.req_8_c_a_refused_password_logs_nobody_out` | fails: no link can be requested |
| REQ-9.a | `Req09QueuePlaceTest.req_9_a_the_customer_being_served_waits_again_at_the_same_place` | fails: no link can be requested |
| REQ-9.a | `Req09QueuePlaceTest.req_9_a_deactivating_a_staff_member_still_frees_the_customer` | passes: this must stay |
| REQ-9.b | `Req09QueuePlaceTest.req_9_b_without_a_current_customer_the_queue_stays_as_it_is` | fails: no link can be requested |
| REQ-10.a | `Req10TellOwnerTest.req_10_a_customer_staff_and_admin_each_get_one_notice` | fails: no link can be requested |
| REQ-10.b | `Req10TellOwnerTest.req_10_b_a_refused_password_sends_no_notice` | fails: no link can be requested |
| REQ-10.c | `Req10TellOwnerTest.req_10_c_a_failed_notice_is_recorded_and_the_new_password_counts` | fails: no link can be requested |
| REQ-11.a | `Req11TellAdminTest.req_11_a_the_admin_gets_one_email_that_names_the_staff_member` | fails: no link can be requested |
| REQ-11.b | `Req11TellAdminTest.req_11_b_the_admin_of_another_organization_gets_nothing` | fails: no link can be requested |
| REQ-11.c | `Req11TellAdminTest.req_11_c_a_customer_reset_tells_no_admin` | fails: no link can be requested |
| REQ-12.a | `Req12EmailOffTest.req_12_a_with_email_off_no_link_can_be_requested` | fails: 401 instead of 200 for the status |
| REQ-12.b | `Req12EmailSwitchTest.req_12_b_with_email_on_a_link_can_be_requested` | fails: 401 instead of 200 for the status |
| REQ-13.a | `Req13FailedEmailTest.req_13_a_a_failed_email_is_recorded_without_the_link` | fails: the request is answered with 401 |
| REQ-13.b | `Req13FailedEmailTest.req_13_b_asking_again_after_a_failure_sends_a_working_link` | fails: the request is answered with 401 |

## Not tested
- REQ-1.a, REQ-2, REQ-3.a, REQ-13.a: the words "If this address has an account, we have sent a link" on the page. The tests only check that the answers are the same. There are no browser tests in this folder, so a person has to check the page.
- REQ-1.c, REQ-5, REQ-6.b, REQ-7.b, REQ-7.c: how the pages show the reason or ask for a new link. The tests check the answer of the call only. A person checks the pages.
- REQ-8.a, REQ-8.b: that the page then goes to the login page. The tests check that the old login is refused. A person checks the page.
- REQ-12.a, REQ-12.b: the text "a reset by email isn't available" on the page. A person checks it.
- Design: the "Forgot your password?" link on the login page, and closing live connections after a reset. A person checks both.
- Design: the speed targets, and real delivery through Amazon SES. Whoever runs the app checks these.
- Note for the Builder, setting name: the design doesn't name the setting for the public web address. The tests set `app.public-url`, so the app must read that name. The link in the email starts with its value and has the secret after a `#`.
- Note for the Builder, database: the tests read and age rows in `password_link` and `password_email` with the table and column names of 05-data-model.md, on H2.
- Note on run time: the tests wait for the real email job, so a full run takes about 7 minutes.
