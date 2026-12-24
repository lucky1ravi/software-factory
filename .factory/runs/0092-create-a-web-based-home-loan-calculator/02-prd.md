# Web-based loan calculator

## Goal
The person who asked can work out on a web page what a loan in India would cost, and what loan a monthly instalment pays for.

## Users
- Owner: the only intended user. Enters values, reads results and downloads them. No sign-in.

## Requirements

### REQ-1: Enter a home loan
The user can enter a home loan's amount (₹1,00,000 to ₹2,00,00,000), yearly rate (5% to 20%, up to 2 decimals) and length (1 to 30 whole years), each by slider or typing. It opens with ₹25,00,000, 8.5% and 20 years.
- Source: 00-request.md, "create a home loan calculator web application"
- Source: 00-answers.md, "3. suggested answer is good"
- Source: 00-answers.md, "india only"
- Suggested: amount ₹1,00,000 to ₹2,00,00,000, rate 5% to 20% with up to 2 decimals, length 1 to 30 whole years, each by slider or typing, opening with ₹25,00,000, 8.5% and 20 years; English, rupees (₹) with Indian digit grouping, amounts in whole rupees
- Screen: yes
- REQ-1.a: Given the app is newly opened, when the user looks at the home loan calculator, then the entries are ₹25,00,000, 8.5% and 20 years.
- REQ-1.b: Given the home loan calculator, when the user types 3000000 as the amount, then it shows as 30,00,000 and the amount slider moves to that value.
- REQ-1.c: Given the home loan calculator, when the user moves each slider to both ends, then the amount stops at ₹1,00,000 and ₹2,00,00,000, the rate at 5% and 20%, and the length at 1 and 30 years.

### REQ-2: Show the loan results
For a loan, the user sees the monthly instalment, total interest and total payment. They are worked out with one fixed rate for the whole length and equal monthly instalments paid at the end of each month, shown in whole rupees, with no fees, taxes, insurance, prepayments or changing rates. Valid changes update the results at once.
- Source: 00-answers.md, "One fixed rate for the whole length, equal monthly instalments paid at the end of each month, amounts rounded to whole rupees. No fees, taxes, insurance, prepayments or changing rates"
- Source: 00-answers.md, "Monthly instalment, total interest, total payment"
- Source: 00-answers.md, "Valid changes update the results at once."
- Suggested: amounts are worked out unrounded and rounded to the nearest rupee only when shown; total payment is the unrounded instalment times the number of months
- Screen: yes
- REQ-2.a: Given ₹25,00,000, 8.5% and 20 years, when the results show, then the instalment is ₹21,696, total interest ₹27,06,939 and total payment ₹52,06,939.
- REQ-2.b: Given results are showing, when the user changes a home loan entry to another valid value, then all results change within 1 second without pressing a button.
- REQ-2.c: Given ₹1,00,000, 5% and 1 year, when the results show, then the instalment is ₹8,561, total interest ₹2,729 and total payment ₹1,02,729.

### REQ-3: Show the pie chart
The user sees a pie chart of principal against interest for the loan.
- Source: 00-answers.md, "a pie chart of principal against interest"
- Screen: yes
- REQ-3.a: Given ₹25,00,000, 8.5% and 20 years, when the results show, then the chart has two labelled parts, principal ₹25,00,000 and interest ₹27,06,939.
- REQ-3.b: Given an entry is out of range, when the user looks at the results area, then no chart shows.

### REQ-4: Show the yearly table
The user sees a table by loan year (Year 1, Year 2 and so on) with principal paid, interest paid and balance left.
- Source: 00-answers.md, "a table by loan year"
- Source: 00-answers.md, "with principal paid, interest paid and balance left."
- Suggested: a yearly column may differ from the total by a few rupees because each figure is rounded on its own
- Screen: yes
- REQ-4.a: Given a 20-year loan, when the results show, then the table has rows Year 1 to Year 20 and the balance left in Year 20 is ₹0.
- REQ-4.b: Given a 1-year loan of ₹1,00,000, when the results show, then the table has one row, with principal paid ₹1,00,000 and balance left ₹0.
- REQ-4.c: Given ₹25,00,000, 8.5% and 20 years, when the results show, then Year 1 shows principal paid ₹49,756, interest paid ₹2,10,591 and balance left ₹24,50,244.

### REQ-5: Stop on a wrong entry
If an entry is empty, not a number or out of range, a message by that field gives the allowed range, and no results show until it is corrected. This applies to every calculator.
- Source: 00-answers.md, "message by that field gives the allowed range, and no results show until it is corrected."
- Suggested: amount and instalment fields accept digits with or without commas, so 30,00,000 and 3000000 are the same entry
- Screen: yes
- REQ-5.a: Given the home loan calculator, when the user types 25 as the yearly rate, then a message by the rate gives 5% to 20%, and no instalment, totals, chart or table show.
- REQ-5.b: Given the amount field is empty or holds "abc", when the user leaves it, then a message by that field gives the allowed range and no results show.
- REQ-5.c: Given a rate of 8.555 or a length of 2.5 years, when the user enters it, then a message by that field says what is allowed and no results show.
- REQ-5.d: Given a message is showing, when the user corrects the entry, then the message goes and the results show again.
- REQ-5.e: Given the home loan amount field and the affordability instalment field, when the user types 30,00,000 as the amount and 25,000 as the instalment, then no message shows and the results are the same as for 3000000 and 25000.

### REQ-6: Calculate a car loan
The user can calculate a car loan in the same way as a home loan: amount ₹1,00,000 to ₹50,00,000, rate 5% to 20%, length 1 to 7 years, opening with ₹8,00,000, 9.5% and 5 years.
- Source: 00-answers.md, "Add car and personal loan calculators, worked out like the home loan?"
- Source: 00-answers.md, "Car: ₹1,00,000 to ₹50,00,000, 5% to 20%, 1 to 7 years, opens with ₹8,00,000, 9.5%, 5 years."
- Suggested: entry by slider or typing, the same results, chart and table as the home loan, and rates up to 2 decimals
- Suggested: the app opens on the home loan, and each calculator keeps its own entries while the page stays open
- Screen: yes
- REQ-6.a: Given the car loan calculator is opened for the first time, when it shows, then the entries are ₹8,00,000, 9.5% and 5 years, the instalment is ₹16,801 and total payment ₹10,08,089.
- REQ-6.b: Given the car loan calculator, when the user types 8 years, then a message gives 1 to 7 years and no results show.
- REQ-6.c: Given the user changed the home loan amount, when they open the car loan and return, then the changed home loan amount is still there.

### REQ-7: Calculate a personal loan
The user can calculate a personal loan in the same way as a home loan: amount ₹50,000 to ₹40,00,000, rate 8% to 30%, length 1 to 5 years, opening with ₹5,00,000, 14% and 3 years.
- Source: 00-answers.md, "Add car and personal loan calculators, worked out like the home loan?"
- Source: 00-answers.md, "Personal: ₹50,000 to ₹40,00,000, 8% to 30%, 1 to 5 years, opens with ₹5,00,000, 14%, 3 years."
- Suggested: entry by slider or typing, the same results, chart and table as the home loan, and rates up to 2 decimals
- Screen: yes
- REQ-7.a: Given the personal loan calculator is opened for the first time, when it shows, then the entries are ₹5,00,000, 14% and 3 years, the instalment is ₹17,089 and total payment ₹6,15,197.
- REQ-7.b: Given the personal loan calculator, when the user types a rate of 7%, then a message gives 8% to 30% and no results show.

### REQ-8: Find the loan an instalment pays for
The user can enter a monthly instalment (₹1,000 to ₹5,00,000), a rate and years within the home loan limits, and see the loan amount it pays for. It opens with ₹25,000, 8.5% and 20 years.
- Source: 00-answers.md, "You enter a monthly instalment from ₹1,000 to ₹5,00,000, a rate and years within the home loan limits, and see the loan amount it pays for. It opens with ₹25,000, 8.5%, 20 years."
- Suggested: entry by slider or typing; only the loan amount is shown, with no chart or table
- Suggested: the loan amount is shown even if it is outside the home loan amount limits
- Screen: yes
- REQ-8.a: Given ₹25,000, 8.5% and 20 years, when the result shows, then the loan amount is ₹28,80,771.
- REQ-8.b: Given the affordability calculator, when the user types an instalment of 500, then a message gives ₹1,000 to ₹5,00,000 and no loan amount shows.
- REQ-8.c: Given the affordability calculator, when the user types 31 years, then a message gives 1 to 30 years and no loan amount shows.

### REQ-9: Download as PDF
The user can download a PDF file with their entries, results and yearly table.
- Source: 00-answers.md, "PDF and Excel files with your entries, results and yearly table."
- Suggested: downloads are on the home, car and personal loan calculators only, as affordability has no yearly table
- Suggested: no download is possible while an entry is wrong
- Screen: yes
- REQ-9.a: Given a valid car loan, when the user downloads the PDF, then it names the loan type and shows the same entries, results and yearly rows as the screen.
- REQ-9.b: Given an entry is out of range, when the user tries to download the PDF, then no file is made.
- REQ-9.c: Given unchanged entries, when the user downloads twice, then both files show the same figures.

### REQ-10: Download as Excel
The user can download an Excel file with their entries, results and yearly table.
- Source: 00-answers.md, "PDF and Excel files with your entries, results and yearly table."
- Suggested: downloads are on the home, car and personal loan calculators only, and amounts in the file are numbers that can be added up
- Screen: yes
- REQ-10.a: Given a valid home loan, when the user downloads the Excel file and opens it, then it shows the same entries, results and yearly rows as the screen.
- REQ-10.b: Given an entry is empty, when the user tries to download the Excel file, then no file is made.

### REQ-11: Name the app
The app is called "Loan Calculator", with its own wording and look, not those of the attached page.
- Source: 00-answers.md, "The app is then called ... Loan Calculator"
- Source: 00-answers.md, "We use our own wording and look"
- Screen: yes
- REQ-11.a: Given the app is opened, when the page shows, then its title reads "Loan Calculator".
- REQ-11.b: Given the app is compared with the attached page, when each screen is reviewed, then it has none of that page's name, text, logo or styling.

### REQ-12: Say that results are estimates
The app states that results are estimates, not a loan offer.
- Source: 00-answers.md, "state that results are estimates, not a loan offer."
- Screen: yes
- REQ-12.a: Given any of the four calculators, when it shows results, then a statement on the same page says they are estimates, not a loan offer.
- REQ-12.b: Given a downloaded PDF or Excel file, when it is opened, then it carries the same statement.

### REQ-13: Work on computers and phones
The app works on computers and phones.
- Source: 00-answers.md, "Computers and phones"
- Suggested: screens from 360 pixels wide, with no sideways scrolling of the page
- Screen: yes
- REQ-13.a: Given a screen 360 pixels wide, when the user uses each calculator, then every field, result, chart, table column and download button can be reached without scrolling the page sideways.
- REQ-13.b: Given a computer screen 1366 pixels wide, when the user uses each calculator, then no text or control is cut off or overlapping.

### REQ-14: Open without a password
Anyone who has the address can open the app, with no password or sign-in.
- Source: 00-answers.md, "Anyone who has the address could open it"
- Screen: yes
- REQ-14.a: Given a browser that never visited the app, when its address is opened, then the home loan calculator shows with no sign-in.
- REQ-14.b: Given the app is open, when the user looks through all calculators, then there is no account, password or admin page.

### REQ-15: Keep nothing that was entered
Nothing the user enters is kept.
- Source: 00-answers.md, "nothing you enter is kept."
- Screen: yes
- REQ-15.a: Given the user changed entries, when the page is reloaded, then every calculator shows its opening values.
- REQ-15.b: Given the user entered values, when the app is opened in another browser, then none of those values show.

## Out of scope
- A link that shares a calculation: declined, as only one person uses the app [S1].
- Articles, product reviews, news and comments: declined [S1].
- A separate phone app and a widget for other websites: declined [S1].
- Fees, taxes, insurance, prepayments and changing or floating rates: declined [S1].
- Instalments paid in advance: instalments are paid at the end of each month [S1].
- Credit card calculator, tenure and interest rate finders, monthly or calendar-year schedules and lengths in months, which are on the attached page [S1] and were not asked for.
- Countries and currencies other than India and the rupee.

## Later
None

## Changes
- REQ-1: removed the source that quoted the suggested limits. The limits and opening values are now on the "Suggested" line, as the team can't build without them, and the person's words "3. suggested answer is good" are the source. The values are unchanged.
- REQ-1: removed the source from sources/S1.md.
- REQ-4: added check REQ-4.c with the Year 1 principal, interest and balance for ₹25,00,000, 8.5% and 20 years.
- REQ-1, REQ-5: added a "Suggested" line under REQ-5, which covers every calculator, that amount and instalment fields accept digits with or without commas, and added check REQ-5.e.
