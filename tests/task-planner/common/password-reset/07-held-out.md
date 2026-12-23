| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `HeldAskAndLimitTest.req_1_a_the_link_never_takes_its_address_from_the_request` | fails: the request is answered with 401 |
| REQ-4.b | `HeldAskAndLimitTest.req_4_b_capitals_and_spaces_do_not_get_around_the_limit` | fails: no link can be requested |
| REQ-4.b | `HeldAskAndLimitTest.req_4_b_ten_requests_at_once_count_as_five` | fails: the requests are answered with 401 |
| REQ-4.d | `HeldAskAndLimitTest.req_4_d_refused_requests_do_not_make_the_wait_longer` | fails: no link can be requested |
| REQ-5.c | `HeldLinkAndPasswordTest.req_5_c_two_saves_at_once_change_the_password_only_once` | fails: no link can be requested |
| REQ-6.b | `HeldLinkAndPasswordTest.req_6_b_a_link_to_an_address_the_account_no_longer_has_is_refused` | fails: no link can be requested |
| REQ-7.c | `HeldLinkAndPasswordTest.req_7_c_blank_and_too_long_passwords_are_refused_like_at_registration` | fails: no link can be requested |
| REQ-8.a | `HeldAfterResetTest.req_8_a_an_admin_is_logged_out_too` | fails: no link can be requested |
| REQ-9.a | `HeldAfterResetTest.req_9_a_a_called_customer_waits_again_at_the_same_place` | fails: no link can be requested |
| REQ-11.a | `HeldAfterResetTest.req_11_a_every_active_admin_is_told_and_a_deactivated_one_is_not` | fails: no link can be requested |
| REQ-13.a | `HeldAfterResetTest.req_13_a_the_record_of_a_failure_holds_no_address_and_the_secret_is_not_saved` | fails: the request is answered with 401 |
