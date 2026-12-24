# Web-based home loan calculator

## Goal
The person who asked can work out on a web page what a loan in India would cost. They are its only user.

## What we know
- "create a home loan calculator web application" [00-request.md]
- The attached page also offers car and personal loans, downloads, sharing, affordability, articles, comments, a phone app and widgets [S1].

## Decisions
1. Users: "only i will use it".
2. Country: "india only". Rupees, Indian digit grouping and English follow from the attached page unless you say otherwise.
3. Entries: ₹1,00,000 to ₹2,00,00,000; 5% to 20%, up to 2 decimals; 1 to 30 whole years; slider or typing; opens with ₹25,00,000, 8.5%, 20 years.
4. Calculation: one fixed rate, equal monthly instalments at month end, whole rupees; no fees, taxes, insurance, prepayments or changing rates.
5. Results: monthly instalment, total interest, total payment, pie chart, yearly table.
6. Wrong entry: a message with the allowed range, no results until corrected; valid changes update at once.
7. Devices: computers and phones.
8. The attached page is an example only (no answer given, so the suggestion counts): own wording and look, results marked as estimates, not a loan offer.
9. Other things on the page: "Yes you cna implement all". See below.

## What conflicts
- "only i will use it" and "implement all": comments, sharing and widgets are for other people.

## Questions
1. Add car and personal loan calculators, worked out like the home loan? (suggested: yes. Car: ₹1,00,000 to ₹50,00,000, 5% to 20%, 1 to 7 years, opens with ₹8,00,000, 9.5%, 5 years. Personal: ₹50,000 to ₹40,00,000, 8% to 30%, 1 to 5 years, opens with ₹5,00,000, 14%, 3 years. The app is then called "Loan Calculator".)
2. Add downloads? (suggested: yes, PDF and Excel files with your entries, results and yearly table.)
3. Add an affordability calculator? (suggested: yes. You enter a monthly instalment from ₹1,000 to ₹5,00,000, a rate and years within the home loan limits, and see the loan amount it pays for. It opens with ₹25,000, 8.5%, 20 years.)
4. Add a link that shares a calculation? (suggested: no, as only you use it.)
5. Add articles and comments? (suggested: no. If yes, say who writes them.)
6. Add a separate phone app? (suggested: no. The web page works on your phone.)
7. Add a widget to put on other websites? (suggested: no.)
8. Do you need a password, or anything saved? (suggested: no. Anyone who has the address could open it, but nothing you enter is kept.)
