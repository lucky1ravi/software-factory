# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 451 of 451 passed
- Tests that the Builder never saw: 7 of 7 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| RoomsReq04KeyTest: req_4_b_with_no_usable_key_the_app_starts_people_sign_in_and_no_call_is_made | passed |
| RoomsReq04OtherKeyTest: req_4_c_when_room_booking_has_another_key_the_list_cannot_be_loaded | passed |
| RoomsReq05PlainAddressTest: req_5_d_no_key_is_sent_to_an_unencrypted_address | passed |
| RoomsReq05SecretTest: req_5_b_no_log_holds_the_key_after_an_accepted_a_refused_and_a_failed_call(CapturedOutput) | passed |
| RoomsReq05SecretTest: req_5_a_nothing_sent_to_the_browser_holds_the_key | passed |
| RoomsReq13NotSetUpTest: req_13_c_with_no_address_and_key_the_list_cannot_be_loaded | passed |
| RoomsReq13UnavailableTest: req_13_b_a_refused_call_gives_no_earlier_list | passed |
| RoomsReq13UnavailableTest: req_13_c_an_error_of_room_booking_gives_the_one_failure | passed |
| RoomsReq13UnavailableTest: req_13_c_an_unreadable_answer_gives_no_partial_list | passed |
| RoomsReq13UnavailableTest: req_13_a_positions_still_answer_while_room_booking_refuses | passed |
| RoomsReq13UnavailableTest: req_13_a_no_answer_within_5_seconds_is_given_up | passed |
| rooms-req13-failed.test.tsx: [REQ-13.a] after the server gave up waiting the message shows, and Positions opens | passed |
| rooms-req13-failed.test.tsx: [REQ-13.b] a refused list shows only the message, with no earlier booking | passed |
| rooms-req13-failed.test.tsx: [REQ-13.c] without a connection the same message shows | passed |
| rooms-req13-failed.test.tsx: [REQ-13.c] an answer of the server that can't be read gives the same message | passed |
| rooms-req13-failed.test.tsx: [REQ-13.c] a failed answer is not tried again by itself | passed |

## Failed tests

None
