# Test results

The control program ran all tests of the app on a clean machine.

- All tests: 38 of 38 passed
- Tests that the Builder never saw: 0 of 0 passed

## Acceptance tests

| Test | Result |
| --- | --- |
| AddPersonTest: req_2_c_an_empty_name_or_email_or_7_characters_are_refused | passed |
| AddPersonTest: req_2_d_staff_and_strangers_cannot_add_people | passed |
| AddPersonTest: req_2_b_an_email_address_in_use_is_refused | passed |
| AddPersonTest: req_2_a_a_person_added_with_8_characters_can_sign_in | passed |
| SignInRuleTest: req_1_c_nothing_is_shown_to_someone_not_signed_in | passed |
| SignInRuleTest: req_1_b_a_wrong_password_and_an_unknown_email_get_the_same_refusal | passed |
| SignInRuleTest: req_1_a_email_and_password_sign_in_and_open_todays_rooms | passed |
| SignInRuleTest: req_1_d_after_signing_out_the_session_shows_nothing | passed |

## Failed tests

None
