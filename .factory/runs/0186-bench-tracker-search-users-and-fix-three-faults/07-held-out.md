# Held-out tests

| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `[REQ-1.a] the text must be one piece, not words in any order` | fails: there is no search box |
| REQ-1.b | `[REQ-1.b] the end of an email matches too` | fails: there is no search box |
| REQ-1.c | `[REQ-1.c] the accented name finds him, in small or capital letters` | fails: there is no search box |
| REQ-2.b | `[REQ-2.b] after No users match, another text lists its users without the message` | fails: there is no search box |
| REQ-7.c | `CodeBeforePasswordHeldOutTest.req_7_c_five_wrong_codes_lock_the_temporary_password_too` | fails: the new password is asked before the code |
| REQ-7.d | `CodeBeforePasswordHeldOutTest.req_7_d_an_admin_with_a_temporary_password_cannot_skip_the_code` | fails: the new password is asked before the code |
| REQ-8.c | `CodeBeforePasswordHeldOutTest.req_8_c_a_used_recovery_code_does_not_open_the_new_password` | fails: the new password is asked before the code |
| REQ-9.c | `[REQ-9.c] after Cancel, the next confirmation is for the user then chosen` | fails: Deactivate happens at once, no confirmation |
