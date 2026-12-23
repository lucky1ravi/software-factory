# Test plan: A note for the staff

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `NoteForStaffTest.req_1_a_note_is_shown_to_staff_next_to_the_waiting_customer` | fails: the note is dropped, staff get none |
| REQ-1.a | `NoteForStaffTest.req_1_a_note_is_shown_after_the_customer_is_called` | fails: the note is dropped, staff get none |
| REQ-1.b | `NoteForStaffTest.req_1_b_token_without_a_note_is_as_before` | passes: this must stay |
| REQ-1.b | `NoteForStaffTest.req_1_b_walk_in_customer_is_added_as_before` | passes: this must stay |
| REQ-1.b | `NoteForStaffTest.req_1_b_display_board_does_not_show_the_note` | passes: this must stay |
| REQ-1.c | `NoteForStaffTest.req_1_c_note_of_201_characters_is_refused_with_a_reason` | fails: the token is given, answer 200 |

## Not tested
- REQ-1.a: that the counter screen displays the note next to the name, and that the customer's screen has a field to type it. The tests check only what the server sends and receives, so a person has to check both screens.
- Note for the Builder, because no design names it: the tests send the note as `note` in the body of `POST /api/customer/tokens`. They accept any field name in what staff get back, as long as the text is in that customer's entry.
