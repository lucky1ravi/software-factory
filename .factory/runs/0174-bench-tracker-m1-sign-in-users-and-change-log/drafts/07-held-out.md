# Held-out tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-7.a | `heldout.Req07CountTest.req_7_a_wrong_passwords_and_codes_count_together` | passes: the lock, this must stay |
| REQ-8.b | `heldout.Req08LongPasswordTest.req_8_b_128_characters_are_accepted_and_every_one_counts` | fails: passwords over 72 bytes are refused |
| REQ-9.a | `heldout/req9-manager.test.tsx` [REQ-9.a] a delivery manager sees their role in words, and no admin links | fails: the role is not shown |
| REQ-10.a | `heldout.Req10ManagerReadsTest.req_10_a_a_delivery_manager_is_refused_a_filtered_log_and_the_user_file` | fails: the role can not be given |
| REQ-12.c | `heldout.Req12NoMemberTest.req_12_c_a_name_of_101_characters_is_refused` | fails: a name of 101 characters is accepted |
| REQ-12.c | `heldout.Req12NoMemberTest.req_12_c_the_old_member_role_can_no_longer_be_given` | fails: a member can still be added |
| REQ-17.a | `heldout.Req17EmailChangeTest.req_17_a_a_temporary_password_ends_the_session` | fails: there is no temporary-password call |
| REQ-17.a | `heldout.Req17EmailChangeTest.req_17_a_an_email_change_ends_the_session` | fails: an email can not be changed |
| REQ-17.a | `heldout.Req17OldSessionTest.req_17_a_an_old_session_stays_ended_after_reactivation` | fails: there is no reactivate call |
| REQ-17.a | `heldout/req17-ended.test.tsx` [REQ-17.a] opening the change log shows the sign-in page | fails: the page stays and shows an error |
| REQ-20.c | `heldout.Req20BadInputTest.req_20_c_unreadable_passwords_stop_setup_without_showing_them` | fails: there is no setup command; the app keeps running |
| REQ-23.a | `heldout.Req23SystemTest.req_23_a_the_person_filter_also_finds_the_system` | fails: users can not be edited |
| REQ-24.a | `heldout.Req24FilteredCsvTest.req_24_a_the_file_holds_only_what_the_filter_matches` | fails: users can not be edited |
| REQ-26.a | `heldout.Req26LogFormulaTest.req_26_a_formulas_are_harmless_in_the_change_log_file_too` | fails: users can not be edited |
