# Test plan: Today's room bookings, Room Booking's side

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `AppCallAccessTest.req_1_a_the_contracts_example_call_gets_the_contracts_example_answer` | fails: the key is refused with 401 |
| REQ-1.b | `AppCallAccessTest.req_1_b_a_signed_in_browser_without_a_key_gets_401` | fails: a signed-in browser gets 404, not a refusal |
| REQ-1.b | `AppCallAccessTest.req_1_b_no_key_or_a_wrong_key_gets_401_and_no_bookings` | passes: this must stay |
| REQ-1.c | `AppCallAccessTest.req_1_c_the_key_cannot_book_or_cancel` | passes: this must stay |
| REQ-2.a | `TodaysListTest.req_2_a_earliest_first_then_by_room_name_ended_ones_too` | fails: there is no list |
| REQ-2.b | `TodaysListTest.req_2_b_no_cancelled_yesterdays_or_tomorrows_bookings` | fails: there is no list |
| REQ-2.c | `TodaysListTest.req_2_c_a_removed_rooms_ended_booking_stays_and_the_one_to_come_goes` | fails: there is no list |
| REQ-2.d | `TodaysListTest.req_2_d_just_after_midnight_in_india_it_is_the_new_day` | fails: there is no list |
| REQ-3.a | `FiveFactsTest.req_3_a_the_entry_gives_room_start_end_title_and_bookers_name` | fails: there is no list |
| REQ-3.b | `FiveFactsTest.req_3_b_no_email_password_role_lock_or_id_anywhere` | fails: there is no list |
| REQ-4.a | `KeyChangedTest.req_4_a_the_key_that_is_set_gets_the_list_and_the_old_one_is_refused` | fails: the set key is refused |
| REQ-4.b | `NoKeyTest.req_4_b_with_no_key_set_calls_are_refused_and_people_still_book` | passes: this must stay |
| REQ-5.a | `KeysStaySecretTest.req_5_a_no_answer_holds_the_key` | fails: no call is accepted |
| REQ-5.b | `KeysStaySecretTest.req_5_b_keys_names_and_titles_are_in_no_log_and_not_in_the_call_record` | fails: no call is accepted |
| REQ-6.a | `CallRecordTest.req_6_a_an_answered_call_is_one_entry_with_time_app_and_result_only` | fails: the key is refused |
| REQ-6.a | `CallRecordTest.req_6_a_a_list_that_cannot_be_read_is_answered_500_and_recorded_as_failed` | fails: 401, and nothing is recorded |
| REQ-6.b | `CallRecordTest.req_6_b_a_wrong_key_is_recorded_as_unknown_and_refused` | fails: there is no call record |
| REQ-6.b | `CallRecordTest.req_6_b_another_path_or_method_with_the_key_is_404_and_recorded_as_refused` | fails: the key is not known |
| REQ-6.c | `CallRecordTest.req_6_c_without_an_entry_there_are_no_bookings` | fails: there is no list |
| REQ-6.d | `CallRecordTest.req_6_d_50_calls_at_once_after_99_entries_make_exactly_100` | fails: there is no call record |
| REQ-6.e | `CallRecordTest.req_6_e_after_100_unknown_entries_bench_tracker_still_gets_the_list_and_an_entry` | fails: there is no call record |
| REQ-6.f | `CallRecordTest.req_6_f_the_next_india_day_unknown_calls_are_recorded_again` | fails: there is no call record |
| REQ-7.a | `OldCallEntriesTest.req_7_a_an_entry_of_1_year_and_1_day_is_deleted_and_nothing_else` | fails: there is no call record |
| REQ-7.b | `OldCallEntriesTest.req_7_b_an_entry_of_364_days_stays` | fails: there is no call record |
| REQ-8.a | `bench-tracker-notice.test.tsx` `[REQ-8.a] staff are told in the Book dialog that name and title show in Bench Tracker` | fails: the line is not there |
| REQ-8.a | `bench-tracker-notice.test.tsx` `[REQ-8.a] the office manager is told the same` | fails: the line is not there |
| REQ-8.b | `bench-tracker-notice.test.tsx` `[REQ-8.b] a person with 3 bookings to come still sees the whole line` | fails: the line is not there |

## Contract
| Call | Test |
| --- | --- |
| GET /api/apps/bookings/today | `AppCallAccessTest.req_1_a_the_contracts_example_call_gets_the_contracts_example_answer` |

## Not tested
- REQ-4.a, the part "set in both apps and both restarted": Bench Tracker meets its side (Bench Tracker's step). Whoever releases checks the two together.
- REQ-4.c: Bench Tracker meets it (its page "Today's rooms").
- REQ-5.a, what Bench Tracker's page sends to the browser: Bench Tracker meets it.
- REQ-5.b, Bench Tracker's logs: Bench Tracker meets it. Room Booking's firewall and other AWS logs leaving out the `Authorization` header, and request sampling being off, are settings in `infra/`; a person checks them at release.
- REQ-5.c, REQ-5.d: Bench Tracker meets them (it makes the call). HTTPS in front of Room Booking is checked by a person at release.
- Passing the key to the app (`compose.yaml`, `infra/`, Secrets Manager, Terraform state): settings files, checked by whoever releases.
- REQ-6.d, a real restart: the test starts with the day's entries already saved, which shows that the count is read from the database. A person can check the restart itself.
- REQ-7, that the timer fires by itself at its time: the test runs the app's Spring timers at once. A person checks the running app.
- REQ-8.b, that the line is readable at 360 px without sideways scroll: the screen tests have no layout. A person checks it.
- REQ-9.a: Bench Tracker meets it (Bench Tracker's step).
- REQ-9.b: Bench Tracker meets it (Bench Tracker's step).
- REQ-9.c: Bench Tracker meets it (Bench Tracker's step).
- REQ-9.d: Bench Tracker meets it (Bench Tracker's step).
- REQ-9.e: Bench Tracker meets it (Bench Tracker's step).
- REQ-10.a: Bench Tracker meets it (Bench Tracker's step).
- REQ-10.b: Bench Tracker meets it (Bench Tracker's step).
- REQ-10.c: Bench Tracker meets it (Bench Tracker's step).
- REQ-11.a: Bench Tracker meets it (Bench Tracker's step).
- REQ-11.b: Bench Tracker meets it (Bench Tracker's step).
- REQ-12.a: Bench Tracker meets it (Bench Tracker's step).
- REQ-12.b: Bench Tracker meets it (Bench Tracker's step).
- REQ-13.a: Bench Tracker meets it (Bench Tracker's step).
- REQ-13.b: Bench Tracker meets it (Bench Tracker's step).
- REQ-13.c: Bench Tracker meets it (Bench Tracker's step).
- The design's speed targets: a person checks them on a running app.
