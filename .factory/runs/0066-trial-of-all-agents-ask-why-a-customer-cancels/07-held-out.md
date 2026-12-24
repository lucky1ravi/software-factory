# Held-out tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `HeldOutCancellationTest.req_1_a_called_held_and_skipped_tokens_keep_their_reason_too` | fails: no reason is saved |
| REQ-1.a | `HeldOutCancellationTest.req_1_a_an_unknown_reason_is_refused_and_nothing_changes` | fails: the token is cancelled |
| REQ-2.b | `HeldOutCancellationTest.req_2_b_a_refused_note_is_neither_echoed_nor_logged` | fails: the token is cancelled |
| REQ-2.c | `HeldOutCancellationTest.req_2_c_300_spaces_are_no_note_and_not_too_long` | fails: nothing is saved |
| REQ-4.c | `HeldOutProxyTest.req_4_c_https_ended_at_a_load_balancer_is_accepted` | fails: nothing is saved |
| REQ-5.f | `HeldOutCancellationTest.req_5_f_a_correction_outside_the_app_is_possible_and_shows_in_the_counts` | fails: nothing is saved |
| REQ-6.b | `HeldOutCancellationTest.req_6_b_the_customers_own_token_data_holds_no_note` | fails: no note is saved |
| REQ-7.c | `HeldOutCancellationTest.req_7_c_the_day_starts_at_midnight_in_the_branch_zone` | fails: nothing is saved |
| REQ-7.c | `HeldOutBranchZoneTest.req_7_c_today_is_the_branchs_day_not_the_servers` | fails: nothing is saved |
