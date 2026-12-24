# Test plan: Loan Calculator

## What must be true
See 02-prd.md.

## Tests
| Check | Test | Today |
| --- | --- | --- |
| REQ-1.a | `src/acceptance/req-1-entries.test.ts.req_1_a_home_loan_opens_with_25_lakh_at_8_5_for_20_years` | fails: the page has no entry fields or sliders |
| REQ-1.b | `src/acceptance/req-1-entries.test.ts.req_1_b_a_typed_amount_is_grouped_and_moves_the_slider` | fails: the page has no entry fields or sliders |
| REQ-1.b | `src/acceptance/req-1-entries.test.ts.req_1_b_a_typed_rate_with_2_decimals_and_a_length_move_their_sliders` | fails: the page has no entry fields or sliders |
| REQ-1.c | `src/acceptance/req-1-entries.test.ts.req_1_c_each_slider_stops_at_both_limits` | fails: the page has no entry fields or sliders |
| REQ-1.c | `src/acceptance/req-1-entries.test.ts.req_1_c_the_limits_themselves_can_be_typed` | fails: the page has no entry fields or sliders |
| REQ-2.a | `src/acceptance/req-2-results.test.ts.req_2_a_results_of_the_opening_loan` | fails: no results are shown |
| REQ-2.a | `src/acceptance/req-2-results.test.ts.req_2_a_total_payment_uses_the_unrounded_instalment_on_the_largest_loan` | fails: the page has no entry fields or sliders |
| REQ-2.b | `src/acceptance/req-2-results.test.ts.req_2_b_all_results_follow_three_changed_entries` | fails: the page has no entry fields or sliders |
| REQ-2.b | `src/acceptance/req-2-results.test.ts.req_2_b_results_change_while_typing_and_sliding_with_no_button` | fails: the page has no entry fields or sliders |
| REQ-2.c | `src/acceptance/req-2-results.test.ts.req_2_c_results_of_1_lakh_at_5_for_1_year` | fails: the page has no entry fields or sliders |
| REQ-3.a | `src/acceptance/req-3-chart.test.ts.req_3_a_chart_labels_follow_the_entries` | fails: the page has no entry fields or sliders |
| REQ-3.a | `src/acceptance/req-3-chart.test.ts.req_3_a_pie_chart_has_labelled_principal_and_interest` | fails: there is no chart |
| REQ-3.b | `src/acceptance/req-3-chart.test.ts.req_3_b_no_chart_while_an_entry_is_out_of_range` | fails: there is no chart |
| REQ-4.a | `src/acceptance/req-4-table.test.ts.req_4_a_20_years_give_20_rows_and_end_at_0` | fails: there is no yearly table |
| REQ-4.b | `src/acceptance/req-4-table.test.ts.req_4_b_a_1_year_loan_gives_one_row` | fails: the page has no entry fields or sliders |
| REQ-4.c | `src/acceptance/req-4-table.test.ts.req_4_c_year_1_of_the_opening_loan` | fails: there is no yearly table |
| REQ-5.a | `src/acceptance/req-5-wrong-entry.test.ts.req_5_a_a_rate_of_25_is_refused_and_nothing_is_shown` | fails: the page has no entry fields or sliders |
| REQ-5.b | `src/acceptance/req-5-wrong-entry.test.ts.req_5_b_an_empty_amount_and_letters_are_refused` | fails: the page has no entry fields or sliders |
| REQ-5.c | `src/acceptance/req-5-wrong-entry.test.ts.req_5_c_a_rate_of_8_555_and_a_length_of_2_5_years_are_refused` | fails: the page has no entry fields or sliders |
| REQ-5.d | `src/acceptance/req-5-wrong-entry.test.ts.req_5_d_correcting_the_entry_brings_the_results_back` | fails: the page has no entry fields or sliders |
| REQ-5.e | `src/acceptance/req-5-wrong-entry.test.ts.req_5_e_commas_in_the_amount_and_the_instalment_are_accepted` | fails: the page has no entry fields or sliders |
| REQ-6.a | `src/acceptance/req-6-car-loan.test.ts.req_6_a_car_loan_opens_with_its_values_and_results` | fails: there are no calculators to choose |
| REQ-6.b | `src/acceptance/req-6-car-loan.test.ts.req_6_b_8_years_are_refused_for_a_car_loan` | fails: there are no calculators to choose |
| REQ-6.c | `src/acceptance/req-6-car-loan.test.ts.req_6_c_the_home_amount_is_still_there_after_a_visit_to_the_car_loan` | fails: the page has no entry fields or sliders |
| REQ-7.a | `src/acceptance/req-7-personal-loan.test.ts.req_7_a_personal_loan_opens_with_its_values_and_results` | fails: there are no calculators to choose |
| REQ-7.b | `src/acceptance/req-7-personal-loan.test.ts.req_7_b_a_rate_of_7_is_refused_for_a_personal_loan` | fails: there are no calculators to choose |
| REQ-8.a | `src/acceptance/req-8-affordability.test.ts.req_8_a_25000_a_month_pays_for_28_80_771` | fails: there are no calculators to choose |
| REQ-8.b | `src/acceptance/req-8-affordability.test.ts.req_8_b_an_instalment_of_500_is_refused` | fails: there are no calculators to choose |
| REQ-8.c | `src/acceptance/req-8-affordability.test.ts.req_8_c_31_years_are_refused` | fails: there are no calculators to choose |
| REQ-9.a | `src/acceptance/req-9-pdf.test.ts.req_9_a_the_car_loan_pdf_shows_what_the_screen_shows` | fails: there are no calculators to choose |
| REQ-9.b | `src/acceptance/req-9-pdf.test.ts.req_9_b_no_pdf_while_an_entry_is_out_of_range` | fails: there is no download button |
| REQ-9.c | `src/acceptance/req-9-pdf.test.ts.req_9_c_two_downloads_show_the_same_figures` | fails: there is no download button |
| REQ-10.a | `src/acceptance/req-10-excel.test.ts.req_10_a_the_home_loan_excel_shows_what_the_screen_shows_as_numbers` | fails: there is no download button |
| REQ-10.b | `src/acceptance/req-10-excel.test.ts.req_10_b_no_excel_file_while_an_entry_is_empty` | fails: there is no download button |
| REQ-11.a | `src/acceptance/req-11-name.test.ts.req_11_a_every_calculator_carries_the_name` | fails: there are no calculators to choose |
| REQ-11.a | `src/acceptance/req-11-name.test.ts.req_11_a_the_page_is_titled_loan_calculator` | passes: this must stay |
| REQ-12.a | `src/acceptance/req-12-estimates.test.ts.req_12_a_all_four_calculators_say_results_are_estimates` | fails: the page has no estimate statement |
| REQ-12.b | `src/acceptance/req-12-estimates.test.ts.req_12_b_the_pdf_and_the_excel_file_say_it_too` | fails: there is no download button |
| REQ-14.a | `src/acceptance/req-14-no-sign-in.test.ts.req_14_a_the_home_loan_shows_at_once_with_no_sign_in` | fails: no results are shown |
| REQ-14.b | `src/acceptance/req-14-no-sign-in.test.ts.req_14_b_no_calculator_has_an_account_password_or_admin_page` | fails: there are no calculators to choose |
| REQ-15.a | `src/acceptance/req-15-nothing-kept.test.ts.req_15_a_a_reload_brings_back_the_opening_values` | fails: the page has no entry fields or sliders |
| REQ-15.b | `src/acceptance/req-15-nothing-kept.test.ts.req_15_b_nothing_entered_is_stored_or_put_in_the_address` | fails: the page has no entry fields or sliders |

## Not tested
- REQ-11.b: whether each screen has none of the attached page's name, text, logo or styling. A person compares the screens before go-live. No blue theme (comment at gate 1) is checked by the same look.
- REQ-13.a: no sideways scrolling at 360 pixels. These tests run without a real layout. A person checks it in a browser, or a Playwright test in `e2e/`, which the test designer may not change here.
- REQ-13.b: nothing cut off or overlapping at 1366 pixels. Same reason and same check as REQ-13.a.
