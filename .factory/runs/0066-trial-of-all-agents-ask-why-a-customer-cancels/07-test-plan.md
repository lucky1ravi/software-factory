# Test plan: ask why a customer cancels

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `AskReasonTest.req_1_a_cancelling_with_plans_changed_saves_that_reason` | fails: no reason is saved |
| REQ-1.b | `AskReasonTest.req_1_b_cancelling_without_a_reason_counts_as_no_reason_given` | fails: there is no counts call |
| REQ-1.b | `AskReasonTest.req_1_b_the_others_move_up_after_a_cancellation` | passes: this must stay |
| REQ-1.e | `AskReasonTest.req_1_e_a_token_already_being_served_saves_nothing` | passes: this must stay |
| REQ-2.a | `NoteTest.req_2_a_a_note_of_200_characters_without_reason_is_saved` | fails: no note is saved |
| REQ-2.a | `NoteTest.req_2_a_200_emoji_count_as_200_characters` | fails: no note is saved |
| REQ-2.b | `NoteTest.req_2_b_a_note_of_201_characters_is_refused_and_the_token_stays` | fails: the token is cancelled |
| REQ-2.c | `NoteTest.req_2_c_a_note_of_only_spaces_is_no_note` | fails: nothing is saved |
| REQ-4.a | `StoredWithTokenTest.req_4_a_the_stored_record_holds_exactly_the_reason_and_note` | fails: nothing is saved |
| REQ-4.b | `StoredWithTokenTest.req_4_b_the_same_cancellation_sent_twice_is_counted_once` | fails: nothing is saved |
| REQ-4.c | `HttpsOnlyTest.req_4_c_a_reason_or_note_over_plain_http_is_not_accepted` | fails: the token is cancelled |
| REQ-4.c | `HttpsOnlyTest.req_4_c_a_reason_and_note_over_https_are_accepted` | fails: nothing is saved |
| REQ-5.a | `NoChangesTest.req_5_a_the_customer_cannot_send_another_reason_or_note` | fails: the first reason is never saved |
| REQ-5.b | `NoChangesTest.req_5_b_admin_and_staff_cannot_change_it` | fails: the first reason is never saved |
| REQ-5.c | `NoChangesTest.req_5_c_the_record_names_account_token_and_time_without_the_note` | fails: there is no record |
| REQ-5.d | `NoChangesTest.req_5_d_a_refused_change_is_not_recorded` | fails: there is no record |
| REQ-5.h | `NoChangesTest.req_5_h_the_record_stays_when_the_token_is_deleted` | fails: there is no record |
| REQ-6.a | `NotesNotShownTest.req_6_a_no_admin_screen_gets_the_note` | fails: no note is saved |
| REQ-6.b | `NotesNotShownTest.req_6_b_staff_get_the_token_without_the_note` | fails: no note is saved |
| REQ-6.c | `NotesNotShownTest.req_6_c_another_customer_cannot_ask_for_the_token` | passes: this must stay |
| REQ-6.d | `OutsideServiceTest.req_6_d_the_waiting_time_service_gets_no_reason_or_note` | fails: no note is saved |
| REQ-7.a | `TodaysCountsTest.req_7_a_each_branch_shows_its_own_counts_with_zeros` | fails: there is no counts call |
| REQ-7.b | `TodaysCountsTest.req_7_b_a_branch_without_cancellations_shows_five_zeros` | fails: there is no counts call |
| REQ-7.c | `TodaysCountsTest.req_7_c_a_cancellation_at_23_59_yesterday_is_not_counted` | fails: nothing is saved |
| REQ-7.d | `TodaysCountsTest.req_7_d_another_organization_figures_are_never_returned` | fails: there is no counts call |
| REQ-8.a | `CountsAccessTest.req_8_a_an_admin_gets_the_counts` | fails: there is no counts call |
| REQ-8.b | `CountsAccessTest.req_8_b_staff_customers_and_visitors_are_refused` | passes: this must stay |
| REQ-9.a | `WhichAreCountedTest.req_9_a_a_token_from_a_check_in_is_counted` | fails: there is no counts call |
| REQ-9.b | `WhichAreCountedTest.req_9_b_midnight_and_staff_cancellations_are_not_counted` | fails: there is no counts call |
| REQ-9.b | `WhichAreCountedTest.req_9_b_cancelling_by_staff_works_as_before_and_saves_nothing` | passes: this must stay |
| REQ-9.c | `WhichAreCountedTest.req_9_c_cancelling_an_appointment_before_check_in_saves_nothing` | passes: this must stay |
| REQ-10.b | `DeletedWithTokenTest.req_10_b_deleting_the_token_record_deletes_reason_and_note` | fails: nothing is saved |

What the tests rely on:
- The tables and columns of `05-data-model.md`. An empty reason or note may be NULL or an empty text.
- The design names no fields for the answer of `GET /api/admin/cancellation-counts`. Each branch must be identified by its name. Its five counts are either fields named after the reason codes (or the labels), with a name containing `noReason` (or `none`) for "No reason given", or entries `{"reason": ..., "count": ...}` with a null or missing reason for "No reason given".
- The settings `app.require-https-for-reasons` and `app.branch-time-zone`, as in the design.
- The development database (H2) counts an emoji as two characters in a column's length. A `varchar(200)` column, as in the data model, refuses 200 emoji there, so the column has to be longer. The limit of 200 is checked in the app.

## Not tested
- REQ-1.c: closing the question happens in the browser. These tests can't run a browser, so a person checks it.
- REQ-1.d: the message after a lost connection. A person checks it in the browser.
- REQ-3.a: the whole notice is visible before confirming. A person compares it with the text in the PRD.
- REQ-3.b: no sideways scrolling at 360 pixels. A person checks it on a phone.
- REQ-4.d: encryption of the live database and backups. Whoever sets up the installation checks it.
- REQ-5.e: an entry that is 364 days old is still there. No time can pass in a test; a code review checks that nothing deletes entries.
- REQ-5.g: the same after 2 years, checked by code review.
- REQ-6.e: the waiting-time service unreachable. The other tests run with it switched off, not unreachable; a code review checks that nothing is sent to it.
- REQ-10.a: reason and note stay as time passes. A code review checks that nothing deletes them.
- Screens of REQ-1, REQ-2, REQ-7 and REQ-8, including "Couldn't load the counts": a person compares them with the prototype.
- The duty P3 is not fully met, and P5 is not met for the record of who saved. A person has to accept or change this before real customers use the feature.
- The setting in Docker Compose (`APP_REQUIRE_HTTPS_FOR_REASONS`): a person checks it with Compose and nothing set.
