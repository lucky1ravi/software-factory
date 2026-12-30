# Review of the requirements

## Issues

### 1. Should fix: A forged payment or refund message is not refused
- About: REQ-42, REQ-45
- Line: 02-prd.md, "the plan starts when the service confirms payment"
- Problem: No rule says that the app checks that a payment or refund message really comes from the payment service, so anyone who sends one could get a paid plan free or move another user to Free (lesson L17).
- Fix: On a "Suggested" line, require that a payment or refund changes a plan only after it is verified as coming from the payment service for that user and amount, with a check that a forged message changes nothing.

### 2. Should fix: One person could end up with two monthly renewals
- About: REQ-42, REQ-43
- Line: 02-prd.md, "a second press never charges twice"
- Problem: The rule covers only a second press, not buying from two devices or tabs, or buying again while a payment is still unconfirmed, so a person could be charged twice every month, and no check tests either case (lesson L17).
- Fix: On a "Suggested" line, require that an account never has more than one running renewal or unfinished payment, with a check that buys from two devices at once and sees one charge.

### 3. Should fix: A payment that arrives too late has no rule
- About: REQ-44, REQ-28, REQ-37
- Line: 02-prd.md, "When a paid month ends without a new payment, the user moves to Free at once"
- Line: 02-prd.md, "the user is told by email, and the renewal ends"
- Problem: Nothing says that the renewal is also stopped at the payment service, or what happens when the service still charges after the month ended, or for a blocked or deleted account, so money could be taken with no plan in return (lesson L17).
- Fix: On a "Suggested" line, require that ending a renewal cancels it at the payment service, and say the simplest rule for a late charge (it shows to the super admin as a payment to refund), with a check.

### 4. Should fix: Prices with paise and rounding after a discount are not decided
- About: REQ-40, REQ-47, REQ-48
- Line: 02-prd.md, "you add paid plans with a name and a monthly price"
- Line: 02-prd.md, "percentages are whole numbers 1 to 100"
- Problem: Nothing says which price entries are accepted (99, 99.50, "₹99", "1,000"), and 15% off ₹99 gives ₹84.15 with no rounding rule, so the amount charged is a guess (lesson L3).
- Fix: On a "Suggested" line, say that prices are whole rupees typed in digits, say how a discounted price is rounded, and check 15% off ₹99 with the exact amount.

### 5. Should fix: A first month at ₹0 may never start a monthly renewal
- About: REQ-48, REQ-43
- Line: 02-prd.md, "a price never goes below ₹0, and at ₹0 nothing is charged that month"
- Problem: With a coupon that brings the first payment to ₹0, nobody can tell whether the person gives payment details and is charged from the next month, or moves to Free when the month ends.
- Fix: On a "Suggested" line, choose one (simplest: the plan lasts one month and ends on Free with no renewal), show it before the person confirms, and add a check.

### 6. Should fix: Two plans can have the same name
- About: REQ-40, REQ-33, REQ-34
- Line: 02-prd.md, "there is one Free plan, and you add paid plans with a name and a monthly price"
- Problem: A withdrawn "Pro" and a new "Pro" would look alike in the totals, on a user's page and in receipts, and nothing says how to tell them apart (lesson L89).
- Fix: On a "Suggested" line, require a plan name that no other plan has, withdrawn ones included and whatever the letter case, and check that a repeat is refused.

### 7. Suggestion: Refunds of an earlier month are unclear
- About: REQ-33, REQ-45
- Line: 02-prd.md, "money is this calendar month's successful payments in India time, less refunds"
- Problem: It is open whether refunding last month's payment lowers this month's total, and whether it moves a user who has paid this month to Free.
- Fix: Say which month a refund counts in, and that only a refund of the running month's payment changes the plan.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | Answers on who can sign up, how, and the age limit |
| REQ-2 | in | Sign-in on several devices, for 30 days |
| REQ-3 | in | Accepted answer on wrong passwords |
| REQ-4 | in | Accepted answer on a forgotten password |
| REQ-5 | in | Own and shared lists, newest at the top |
| REQ-6 | in | The request: add a task |
| REQ-7 | in | The request: tick it off; unticking accepted |
| REQ-8 | in | Accepted answer: owners can change the wording |
| REQ-9 | in | The request: delete it |
| REQ-10 | in | Due date asked for; the spacing comes from the comment |
| REQ-11 | in | Accepted answer: "Overdue" |
| REQ-12 | in | Sharing asked for; long addresses from the comment |
| REQ-13 | in | The person asked for sharing modes |
| REQ-14 | in | Accepted answer: one tick for everyone |
| REQ-15 | in | Accepted answer: a notification and an email |
| REQ-16 | in | Accepted answer on ending sharing |
| REQ-17 | in | The person asked for the archived state and a notification |
| REQ-18 | in | The person asked for reminders |
| REQ-19 | in | The person named the four ways and who gets them |
| REQ-20 | in | Accepted answer: it is not sent |
| REQ-21 | in | The person asked for alarms |
| REQ-22 | in | Accepted answer: each person switches each way |
| REQ-23 | in | Accepted answers on phone numbers, and the comment on the limit per number |
| REQ-24 | in | A limit that each user sets, within the plan |
| REQ-25 | in | The person asked for a configurable contact |
| REQ-26 | in | The person said to follow the DPDP law |
| REQ-27 | in | Accepted answer on seeing and correcting data |
| REQ-28 | in | Accepted answers on deletion and payment records |
| REQ-29 | in | Accepted answer on working without internet, and the comment |
| REQ-30 | in | Accepted answer on copies staying in step |
| REQ-31 | in | Accepted answer on a failed save or read |
| REQ-32 | in | The comment asks for a separate owner login |
| REQ-33 | in | The person chose these four totals |
| REQ-34 | in | The comment and the answer on what the owner sees |
| REQ-35 | in | The person chose task wording |
| REQ-36 | in | The comment asks for user activities |
| REQ-37 | in | The person chose block and unblock |
| REQ-38 | in | The person chose a free paid plan |
| REQ-39 | in | The person chose deleting an account |
| REQ-40 | in | The person said the admin decides the plans, and chose the limits |
| REQ-41 | in | The comment: users are held to the configuration |
| REQ-42 | in | Accepted answer: payment in the app |
| REQ-43 | in | The person chose monthly renewal |
| REQ-44 | in | Accepted answer: move to Free at once |
| REQ-45 | in | Accepted answer on refunds |
| REQ-46 | in | Accepted answer: a receipt by email |
| REQ-47 | in | The person chose the three coupon kinds and both ways to limit them |
| REQ-48 | in | Using the coupons that the comment asks for |
| REQ-49 | in | Accepted answer on settings for all users |
| REQ-50 | in | Accepted answers on price changes |
| REQ-51 | in | The person chose a notice to all users |
| REQ-52 | in | The person chose seeing failed messages |
