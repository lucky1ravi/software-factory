# Test plan: search users and fix three faults

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `[REQ-1.a] part of a name lists only that user, while typing` | fails: there is no search box |
| REQ-1.b | `[REQ-1.b] part of an email matches, whatever the capitals and the spaces at the ends` | fails: there is no search box |
| REQ-1.c | `[REQ-1.c] accents count: Jose does not find José` | fails: there is no search box |
| REQ-1.d | `[REQ-1.d] a deactivated user is found and shown as Deactivated` | fails: there is no search box |
| REQ-1.e | `[REQ-1.e] an emptied box, or one with only spaces, lists everyone again` | fails: there is no search box |
| REQ-1.g | `[REQ-1.g] a recruiter gets no search box and no user` | passes: this must stay |
| REQ-1.h | `[REQ-1.h] without a connection the page says that loading failed` | passes: this must stay |
| REQ-2.a | `[REQ-2.a] a search that matches nobody says No users match` | fails: there is no search box |
| REQ-2.b | `[REQ-2.b] emptying the box takes the message away and lists everyone` | fails: there is no search box |
| REQ-3.a | `[REQ-3.a] after the Edit page the box is empty and everyone is listed` | fails: there is no search box |
| REQ-3.b | `[REQ-3.b] after a reload the box is empty and everyone is listed` | fails: there is no search box |
| REQ-4.a | `[REQ-4.a] during a search, Download CSV asks for the whole list` | fails: there is no search box |
| REQ-4.b | `[REQ-4.b] with No users match, Download CSV still asks for the whole list` | fails: there is no search box |
| REQ-4.c | `[REQ-4.c] without a connection during a search, the page says the download failed` | fails: there is no search box |
| REQ-6.c | `[REQ-6.c] the confirmation shows a very long name in full, with both buttons` | fails: Deactivate happens at once, no confirmation |
| REQ-7.a | `CodeBeforePasswordTest.req_7_a_after_the_temporary_password_comes_the_code` | fails: the new password is asked before the code |
| REQ-7.a | `CodeBeforePasswordTest.req_7_a_without_an_authenticator_the_new_password_still_comes_first` | passes: this must stay |
| REQ-7.a | `Req16TemporaryPasswordTest.req_7_a_the_old_password_stops_and_the_temporary_one_is_taken` | passes: this must stay |
| REQ-7.a | `Req16TemporaryPasswordTest.req_7_a_a_temporary_password_of_eleven_characters_is_refused` | passes: this must stay |
| REQ-7.a | `Req16TemporaryPasswordTest.req_7_a_an_admin_cannot_set_their_own_temporary_password` | passes: this must stay |
| REQ-7.b | `CodeBeforePasswordTest.req_7_b_code_then_new_password_signs_in_without_a_second_code` | fails: the new password is asked before the code |
| REQ-7.c | `CodeBeforePasswordTest.req_7_c_a_wrong_code_does_not_open_the_new_password_and_is_counted` | fails: the new password is asked before the code |
| REQ-7.d | `CodeBeforePasswordTest.req_7_d_a_new_password_without_the_code_is_refused` | fails: the new password is asked before the code |
| REQ-7.e | `CodeBeforePasswordTest.req_7_e_stopping_after_the_code_signs_nobody_in_and_asks_again` | fails: the new password is asked before the code |
| REQ-7.g | `CodeBeforePasswordTest.req_7_g_deactivated_after_the_code_the_new_password_is_not_saved` | fails: the new password is asked before the code |
| REQ-7.h | `CodeBeforePasswordTest.req_7_h_a_refused_password_can_be_corrected_without_another_code` | fails: the new password is asked before the code |
| REQ-8.a | `RecoveryBeforePasswordTest.req_8_a_a_recovery_code_leads_to_the_new_password_and_then_signs_in` | fails: the new password is asked before the code |
| REQ-8.b | `RecoveryBeforePasswordTest.req_8_b_a_recovery_code_is_spent_even_when_the_user_stops` | fails: the new password is asked before the code |
| REQ-8.c | `RecoveryBeforePasswordTest.req_8_c_a_wrong_recovery_code_does_not_open_the_new_password` | fails: the new password is asked before the code |
| REQ-8.d | `RecoveryBeforePasswordTest.req_8_d_a_refused_password_needs_no_second_recovery_code` | fails: the new password is asked before the code |
| REQ-9.a | `[REQ-9.a] Deactivate asks first, and nothing happens yet` | fails: Deactivate happens at once, no confirmation |
| REQ-9.b | `[REQ-9.b] the confirmation's Deactivate deactivates that user` | fails: Deactivate happens at once, no confirmation |
| REQ-9.c | `[REQ-9.c] Cancel closes the confirmation and changes nothing` | fails: Deactivate happens at once, no confirmation |
| REQ-9.d | `[REQ-9.d] pressing Deactivate twice in the confirmation sends it once` | fails: Deactivate happens at once, no confirmation |
| REQ-9.e | `[REQ-9.e] without a connection the page says saving failed, and she stays active` | fails: Deactivate happens at once, no confirmation |
| REQ-9.g | `[REQ-9.g] the search stays after Cancel and after Deactivate` | fails: there is no search box |

## Not tested
- REQ-1.f: the tests take the screen to search the users that `GET /api/team` already gives, which holds one company only. `CompanySeparationTest` checks that list; the reviewer checks that no other source of users is added.
- REQ-5.a: the screen tests can't measure layout. A person checks User management on a 360 px screen.
- REQ-5.b: layout. A person opens every page of each role and the sign-in pages at 360 px.
- REQ-5.c: layout. A person checks the Change log and its filters at 360 px.
- REQ-5.d: layout. A person checks Edit user and the confirmation at 360 px.
- REQ-6.a: wrapping is layout. A person checks it at 360 px.
- REQ-6.b: wrapping and cut-off text are layout. A person checks the 254-character email at 360 px.
- REQ-6.c: only that the whole name and both buttons are there is tested. A person checks that they can be read and reached at 360 px.
- REQ-6.d: layout. A person checks Edit user and the "changed by" filter at 360 px.
- REQ-7.f: a test can't move the clock of a half-finished sign-in from outside. The reviewer checks that the 10-minute limit still holds at the new-password step.
- REQ-9.b: that sessions end and one log entry is written is server behaviour that does not change; `Req14DeactivateTest` checks it. The test above checks the confirmation.
- REQ-9.f: a server rule that does not change; `Req18LastAdminTest` checks it.
