# Test plan: Bench Tracker M2, positions and skills

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `M2Req01AddPositionTest.req_1_a_a_recruiter_and_an_admin_add_a_position_with_its_values` | fails: there is no address for skills or positions |
| REQ-1.b | `M2Req01AddPositionTest.req_1_b_empty_or_blank_fields_are_named_and_nothing_is_saved` | fails: there is no address for positions |
| REQ-1.c | `M2Req01AddPositionTest.req_1_c_values_over_a_limit_are_refused_with_the_limit` | fails: there is no address for positions |
| REQ-1.d | `M2Req01AddPositionTest.req_1_d_two_positions_with_the_same_code_name_and_title_are_both_kept` | fails: there is no address for positions |
| REQ-1.e | `M2Req01AddPositionTest.req_1_e_a_delivery_manager_cannot_add_a_position` | fails: there is no address for skills or positions |
| REQ-1.f | `M2Req01AddPositionTest.req_1_f_the_same_form_sent_twice_adds_one_position` | fails: there is no address for positions |
| REQ-1.a | `[REQ-1.a] a saved position is shown with its values` | fails: there is no position form |
| REQ-1.c | `[REQ-1.c] a refusal lists every problem and keeps what was typed, uncut` | fails: there is no position form |
| REQ-1.f | `[REQ-1.f] two presses of Save add one position` | fails: there is no position form |
| REQ-1.g | `[REQ-1.g] without a connection the form says the save failed and never sends it later` | fails: there is no position form |
| REQ-2.a | `M2Req02DateOpenedTest.req_2_a_today_is_the_date_in_india` | fails: there is no address for today's date |
| REQ-2.b | `M2Req02DateOpenedTest.req_2_b_tomorrow_in_india_is_refused_when_adding_and_editing` | fails: there is no address for positions |
| REQ-2.c | `M2Req02DateOpenedTest.req_2_c_a_date_a_year_ago_and_today_are_saved` | fails: there is no address for positions |
| REQ-2.d | `M2Req02DateOpenedTest.req_2_d_an_empty_date_is_refused` | fails: there is no address for positions |
| REQ-2.a | `[REQ-2.a] a new position shows India's date from the server, not the device's` | fails: there is no position form |
| REQ-3.a | `M2Req03EditTest.req_3_a_a_new_title_and_date_are_shown_after_saving` | fails: there is no address for positions |
| REQ-3.b | `M2Req03EditTest.req_3_b_an_edit_without_skills_or_location_changes_nothing` | fails: there is no address for positions |
| REQ-3.c | `M2Req03EditTest.req_3_c_a_delivery_manager_cannot_edit` | fails: there is no address for positions |
| REQ-3.d | `[REQ-3.d] without a connection an edit says the save failed and keeps what was typed` | fails: there is no edit form |
| REQ-4.a | `M2Req04StatusTest.req_4_a_a_cancelled_position_stays_in_the_list` | fails: there is no address for positions |
| REQ-4.b | `M2Req04StatusTest.req_4_b_reopening_keeps_the_date_opened` | fails: there is no address for positions |
| REQ-4.d | `M2Req04StatusTest.req_4_d_a_delivery_manager_cannot_change_the_status` | fails: there is no address for positions |
| REQ-5.a | `M2Req05TwoEditorsTest.req_5_a_the_second_save_is_refused_and_changes_nothing` | fails: there is no address for positions |
| REQ-5.b | `M2Req05TwoEditorsTest.req_5_b_after_loading_the_new_values_the_save_succeeds` | fails: there is no address for positions |
| REQ-5.c | `M2Req05TwoEditorsTest.req_5_c_a_renamed_skill_does_not_count_as_a_change` | fails: there is no address for skills |
| REQ-5.a | `[REQ-5.a] the second save is refused and offers to load the new values` | fails: there is no edit form |
| REQ-5.b | `[REQ-5.b] after loading the new values, a new save succeeds` | fails: there is no edit form |
| REQ-6.a | `M2Req06ListTest.req_6_a_fifty_newest_first_and_the_other_ten_on_page_two` | fails: there is no address for positions |
| REQ-6.d | `M2Req06ListTest.req_6_d_a_member_is_refused_positions_and_skills` | fails: a Member gets 404, not 403 |
| REQ-6.d | `M2Req06ListTest.req_6_d_someone_not_signed_in_is_refused` | passes: this must stay |
| REQ-6.e | `M2Req06ListTest.req_6_e_another_companys_positions_and_skills_are_not_shown` | fails: there is no address for skills |
| REQ-6.a | `[REQ-6.a] a delivery manager has links to Positions and Skills` | fails: there are no such links |
| REQ-6.b | `[REQ-6.b] with no positions the page says there are none yet` | fails: there is no Positions screen |
| REQ-6.c | `[REQ-6.c] without a connection the page says it could not load` | fails: there is no Positions screen |
| REQ-6.d | `[REQ-6.d] a Member gets no link to Positions or Skills` | passes: this must stay |
| REQ-7.a | `M2Req07StatusFilterTest.req_7_a_picking_open_lists_only_open_positions` | fails: there is no address for positions |
| REQ-7.d | `M2Req07StatusFilterTest.req_7_d_an_empty_status_lists_every_status` | fails: there is no address for positions |
| REQ-7.b | `[REQ-7.b] a status that no position has shows that none match` | fails: there is no Positions screen |
| REQ-7.c | `[REQ-7.c] picking a status on page 2 shows page 1 of the matches` | fails: there is no Positions screen |
| REQ-7.d | `[REQ-7.d] back on all statuses, every status is listed again` | fails: there is no Positions screen |
| REQ-8.a | `M2Req08SkillFilterTest.req_8_a_picking_a_skill_lists_the_positions_that_have_it` | fails: there is no address for positions |
| REQ-8.b | `M2Req08SkillFilterTest.req_8_b_a_skill_no_position_has_matches_nothing` | fails: there is no address for positions |
| REQ-8.b | `[REQ-8.b] the filter offers a skill that no position has, and then none match` | fails: there is no Positions screen |
| REQ-9.a | `M2Req09LocationFilterTest.req_9_a_one_location_in_three_spellings_is_offered_once` | fails: there is no address for locations |
| REQ-9.b | `M2Req09LocationFilterTest.req_9_b_without_positions_no_location_is_offered` | fails: there is no address for locations |
| REQ-10.a | `M2Req10OpenOneTest.req_10_a_a_delivery_manager_opens_a_position_with_all_six_values` | fails: there is no address for positions |
| REQ-10.b | `M2Req10OpenOneTest.req_10_b_an_unknown_or_foreign_position_is_not_found` | fails: there is no address for positions |
| REQ-10.a | `[REQ-10.a] a delivery manager opens a position, sees six values and no edit action` | fails: there is no Positions screen |
| REQ-10.b | `[REQ-10.b] an address of no position says it was not found` | fails: the home page is shown |
| REQ-10.c | `[REQ-10.c] without a connection one position says it could not load` | fails: there is no position screen |
| REQ-11.a | `M2Req11CsvTest.req_11_a_the_file_holds_every_open_position_with_six_columns` | fails: there is no positions file |
| REQ-11.b | `M2Req11CsvTest.req_11_b_a_formula_title_is_made_harmless` | fails: there is no positions file |
| REQ-11.c | `M2Req11CsvTest.req_11_c_filters_that_match_nothing_give_only_the_header` | fails: there is no positions file |
| REQ-11.e | `M2Req11CsvTest.req_11_e_someone_not_signed_in_gets_no_file` | passes: this must stay |
| REQ-11.d | `[REQ-11.d] without a connection the page says the download failed` | fails: there is no Positions screen |
| REQ-12.a | `M2Req12SkillsTest.req_12_a_skills_are_ordered_by_name_ignoring_capitals` | fails: there is no address for skills |
| REQ-12.d | `M2Req12SkillsTest.req_12_d_someone_not_signed_in_gets_no_skills` | passes: this must stay |
| REQ-12.a | `[REQ-12.a] a delivery manager sees the skills in order of name` | fails: there is no Skills screen |
| REQ-12.b | `[REQ-12.b] with no skills the screen says there are none yet` | fails: there is no Skills screen |
| REQ-12.c | `[REQ-12.c] without a connection the screen says it could not load` | fails: there is no Skills screen |
| REQ-13.a | `M2Req13AddSkillTest.req_13_a_a_delivery_manager_adds_a_skill_that_a_position_can_have` | fails: there is no address for skills |
| REQ-13.b | `M2Req13AddSkillTest.req_13_b_the_same_name_in_other_capitals_is_refused` | fails: there is no address for skills |
| REQ-13.c | `M2Req13AddSkillTest.req_13_c_an_empty_or_too_long_name_is_refused` | fails: 404, not 400 |
| REQ-13.d | `M2Req13AddSkillTest.req_13_d_two_adds_at_the_same_moment_make_one_skill` | fails: both get 404 |
| REQ-13.e | `[REQ-13.e] without a connection the screen says the save failed and keeps the name` | fails: there is no Skills screen |
| REQ-14.a | `[REQ-14.a] a skill added on the form is selected, and what was typed stays` | fails: there is no position form |
| REQ-14.b | `[REQ-14.b] a skill that is there already is not made again on the form` | fails: there is no position form |
| REQ-15.a | `M2Req15RenameTest.req_15_a_a_renamed_skill_shows_on_the_list_and_on_three_positions` | fails: there is no address for skills |
| REQ-15.b | `M2Req15RenameTest.req_15_b_a_rename_to_another_skills_name_is_refused` | fails: there is no address for skills |
| REQ-15.c | `M2Req15RenameTest.req_15_c_only_the_admin_renames` | fails: there is no address for skills |
| REQ-15.e | `M2Req15RenameTest.req_15_e_a_rename_of_a_name_that_has_changed_is_refused` | fails: there is no address for skills |
| REQ-15.a | `[REQ-15.a] the admin renames a skill on the Skills screen` | fails: there is no Skills screen |
| REQ-15.c | `[REQ-15.c] a delivery manager is offered no rename` | fails: there is no Skills screen |
| REQ-15.e | `[REQ-15.e] a rename overtaken by another offers to load the new name` | fails: there is no Skills screen |
| REQ-16.b | `M2Req16NoDeleteTest.req_16_b_delete_calls_are_refused_and_the_records_stay` | fails: there are no positions or skills to keep |
| REQ-16.a | `[REQ-16.a] an admin is offered no delete on a position or on the Skills screen` | fails: there is no position screen |
| REQ-17.a | `M2Req17PositionLogTest.req_17_a_a_status_change_names_who_what_old_new_and_time` | fails: there is no address for positions |
| REQ-17.b | `M2Req17PositionLogTest.req_17_b_a_new_position_is_logged_with_its_six_values` | fails: there is no address for positions |
| REQ-17.c | `M2Req17PositionLogTest.req_17_c_a_refused_save_or_one_that_changes_nothing_adds_no_entry` | fails: there is no address for positions |
| REQ-17.d | `M2Req17PositionLogTest.req_17_d_a_save_that_cannot_be_logged_is_not_made` | fails: there is no address for positions |
| REQ-17.b | `[REQ-17.b] the change log's kind filter offers Position and Skill` | fails: it offers only User |
| REQ-17.b | `[REQ-17.b] the change log's kind filter still offers User` | passes: this must stay |
| REQ-18.a | `M2Req18SkillLogTest.req_18_a_an_added_skill_is_logged_with_who_name_and_time` | fails: there is no address for skills |
| REQ-18.b | `M2Req18SkillLogTest.req_18_b_a_rename_of_a_used_skill_makes_one_entry` | fails: there is no address for skills |

## Not tested
- REQ-6.f: how the list looks at 360 px. The screen tests have no real layout; the browser tests (Playwright) or a person check it.
