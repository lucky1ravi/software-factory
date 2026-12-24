# Web-based home loan calculator

## Goal
People thinking about a home loan can work out on a web page what it would cost them. This lets them compare amounts, rates and loan lengths before committing.

## What we know
- The request is to "create a home loan calculator web application" [00-request.md].
- It is a new product; no existing app is named [01-intake.yaml].
- One page is attached as a source, emicalculator.net [S1].
- No date, country, currency or audience is given.

## What similar products do
All from [S1]:

| It offers | Proposed |
|---|---|
| Amount, interest rate and length, by slider or typing | Yes |
| Monthly instalment (EMI), total interest, total payment | Yes |
| Pie chart of principal against interest | Yes |
| Payment schedule by month or year, with chart | Yearly table only |
| EMI paid in advance or in arrears (its text says car loan only) | Arrears only |
| Car and personal loans | No |
| PDF or Excel download, share link | No |
| Prepayments, taxes, insurance, affordability | No |
| Articles, comments, phone app, widgets | No |

## Questions
1. Who uses it, and is anything kept? (suggested: anyone on the public web, with no sign-in. Nothing they enter is saved, and there is no admin area.)
2. Which country and currency? (suggested: India, as on the attached page: rupees (₹), Indian digit grouping such as 25,00,000, in English.)
3. What can be entered? (suggested: amount ₹1,00,000 to ₹2,00,00,000; yearly rate 5% to 20%, up to 2 decimals; length 1 to 30 whole years. Each by slider or typing. It opens with ₹25,00,000, 8.5% and 20 years.)
4. How is the loan calculated? (suggested: one fixed rate for the whole length, equal monthly instalments paid at the end of each month, amounts rounded to whole rupees. No fees, taxes, insurance, prepayments or changing rates.)
5. What is shown as the result? (suggested: monthly instalment, total interest, total payment, a pie chart of principal against interest, and a table by loan year (Year 1, Year 2 …) with principal paid, interest paid and balance left.)
6. What if an entry is empty, not a number or out of range? (suggested: a message by that field gives the allowed range, and no results show until it is corrected. Valid changes update the results at once.)
7. Which devices must it work on? (suggested: computers and phones, down to 360 pixels wide.)
8. Is the attached page only an example of features? (suggested: yes. We use our own wording and look, call it "Home Loan Calculator", and state that results are estimates, not a loan offer.)
9. Are the other things on that page left out for now: car and personal loans, downloads, sharing, affordability, articles, comments, phone app and widgets? (suggested: yes, all left out.)
