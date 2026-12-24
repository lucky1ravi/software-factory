# Review of the requirements

## Issues

### 1. Should fix: No check proves the figures in the yearly table
- About: REQ-4
- Line: 02-prd.md, "the table has rows Year 1 to Year 20 and the balance left in Year 20 is ₹0."
- Problem: A table that repays ₹1,25,000 of principal every year would pass REQ-4.a and REQ-4.b, although its yearly principal, interest and balance are wrong.
- Fix: Add a check that for ₹25,00,000, 8.5% and 20 years, Year 1 shows principal paid ₹49,756, interest paid ₹2,10,591 and balance left ₹24,50,244.

### 2. Should fix: It is not said whether an amount typed with commas is valid
- About: REQ-1, REQ-5
- Line: 02-prd.md, "then it shows as 30,00,000 and the amount slider moves to that value."
- Line: 02-prd.md, "If an entry is empty, not a number or out of range"
- Problem: The fields show amounts with commas, so the user may type or edit "30,00,000", and one team would accept it while another would reject it as not a number.
- Fix: Say on a "Suggested" line that amount and instalment fields accept digits with or without commas, and add a check for it.

### 3. Suggestion: Say when a typed value is checked
- About: REQ-2, REQ-5
- Line: 02-prd.md, "when the user leaves it, then a message by that field gives the allowed range"
- Problem: If each keystroke is checked, typing 3000000 shows an error and hides the results until the last digits are in.
- Fix: Say on a "Suggested" line that a valid value updates the results as it is typed, and that the message for a wrong value appears when the user leaves the field or presses Enter.

### 4. Suggestion: "Out of scope" names the wrong source for what was declined
- About: Out of scope
- Line: 02-prd.md, "A link that shares a calculation: declined, as only one person uses the app [S1]."
- Problem: The attached page declines nothing. These items were declined in the person's answers.
- Fix: Name 00-answers.md as the source of each decline, and keep [S1] only for what the attached page shows.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for a home loan calculator, and the limits were accepted |
| REQ-2 | in | The answers ask for these results and this way of calculating |
| REQ-3 | in | The answers ask for the pie chart |
| REQ-4 | in | The answers ask for the yearly table |
| REQ-5 | in | The answers ask for messages on wrong entries |
| REQ-6 | in | Car loan accepted in the second round |
| REQ-7 | in | Personal loan accepted in the second round |
| REQ-8 | in | Affordability calculator accepted in the second round |
| REQ-9 | in | PDF download accepted in the second round |
| REQ-10 | in | Excel download accepted in the second round |
| REQ-11 | in | Own wording and look, and the name "Loan Calculator", were accepted |
| REQ-12 | in | The estimate statement was suggested and not rejected |
| REQ-13 | in | The answers ask for computers and phones |
| REQ-14 | in | No password was accepted in the second round |
| REQ-15 | in | Keeping nothing was accepted in the second round |
