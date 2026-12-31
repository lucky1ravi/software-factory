# Review of the requirements

## Issues

### 1. Blocker: Europe's GDPR is still left out
- About: REQ-26, Targets, Assumptions, Out of scope
- Line: 02-prd.md, "Only India's DPDP law is followed, not Europe's GDPR, although people may be in any country."
- Line: comments/gate-1-2.md, "follow India's DPDP law and Europe's GDPR"
- Problem: The person decided to follow both laws. The target, the assumption, the privacy notice and "Out of scope" still say the opposite, and none of the extra duties is written down.
- Fix: Name both laws under "Targets" and "Assumptions" and in REQ-26, take GDPR out of "Out of scope", and add the extra GDPR duties as requirements with checks, for a lawyer to confirm.

### 2. Blocker: Users get a simple receipt instead of a GST invoice
- About: REQ-46, Out of scope
- Line: 02-prd.md, "it is not a GST invoice"
- Line: comments/gate-1-2.md, "send a GST invoice for each successful payment instead of the simple receipt"
- Problem: The person decided on a GST invoice. REQ-46 and "Out of scope" rule it out.
- Fix: Rewrite REQ-46 and its checks for a GST invoice with the GST number supplied at setup and the details that an accountant confirms, drop the limit of 6 details, and take GST invoices out of "Out of scope".

### 3. Blocker: A switch to another paid plan is charged at once
- About: REQ-42
- Line: 02-prd.md, "moving to another paid plan charges its full price at once and ends the old one without refund"
- Line: comments/gate-1-2.md, "a move from one paid plan to another starts when the current paid month ends; nothing is charged until then"
- Problem: Users would pay twice for the same days, which the person decided against.
- Fix: Let the move start when the paid month ends, charge the new price and cancel the old renewal at the payment service only then, show the start date before the user confirms, and add a check.

### 4. Blocker: Reminders don't ring while the app is open
- About: REQ-21, Out of scope
- Line: 02-prd.md, "A ringing alarm, or an installed phone app."
- Line: comments/gate-1-2.md, "while the app is open, a due reminder also plays a ringing sound until the person stops it"
- Problem: The person decided on ringing while the app is open. REQ-21 has only a notification, and "Out of scope" excludes any ringing.
- Fix: Add the ringing and a check to REQ-21, and limit the "Out of scope" line to ringing with the app closed and an installed phone app.

### 5. Blocker: The app may still be down for a whole day
- About: Targets, Assumptions
- Line: 02-prd.md, "Unavailable for at most 1 day at a time"
- Line: comments/gate-1-2.md, "change to unavailable for at most 1 hour at a time"
- Problem: The person decided on 1 hour, so the operation would be planned for the wrong target.
- Fix: Write 1 hour in the "Downtime" target, with the comment as its source, and in the matching line under "Assumptions".

### 6. Blocker: Own and shared tasks are still in one list
- About: REQ-5
- Line: 02-prd.md, "a shared task is placed by the date it was added, like any other"
- Line: comments/gate-1-2.md, "as separate places"
- Problem: REQ-5 describes one list with own and shared tasks mixed, but the person asked for two places.
- Fix: Let REQ-5 name "My tasks" and "Shared with me" as separate lists, each newest at the top, with a check that a shared task shows only in the second.

### 7. Should fix: Paying and cancelling without internet has no rule
- About: REQ-29, REQ-42, REQ-43
- Line: comments/gate-1-2.md, "Without internet, paying and cancelling must be refused."
- Problem: REQ-29 names only sharing and account settings as needing internet, so a cancellation could wait on the device while the next month is charged.
- Fix: Say in REQ-29 that buying, changing and cancelling a plan are refused without internet and never sent later by themselves, with a check for each.

### 8. Should fix: The account deletion check says more is erased than other rules allow
- About: REQ-28, REQ-23, REQ-52, Targets
- Line: 02-prd.md, "history and unshared tasks are erased, leaving only the payment records."
- Line: comments/gate-1-2.md, "Name the code count as an exception in REQ-28.a"
- Problem: This is still open from the last review, and the person asked for it too. The day's code count keeps the phone number, and the failed messages keep the email for 30 days, so testers would disagree on REQ-28.a.
- Fix: Name the code count as an exception in REQ-28.a and under "Kept for", and add a "Suggested" line that deleting an account removes its failed messages.

### 9. Should fix: Limits and plans still name SMS and WhatsApp when they aren't offered
- About: REQ-49, REQ-24, REQ-23, REQ-40
- Line: comments/gate-1-2.md, "Leave a way that is not offered out of all of these, and hide the limit and phone number boxes when neither is offered."
- Problem: REQ-49 hides the way itself, but no rule or check covers the daily limits, the phone number box and the plan descriptions, so users could pay for messages that never come.
- Fix: Add this rule to REQ-49, with one check for a single way switched off and one for both.

### 10. Should fix: Name and photo are missing from the profile and the personal data
- About: REQ-27, REQ-12, REQ-28, REQ-53, Targets
- Line: comments/gate-1-2.md, "a profile with photo"
- Line: 02-prd.md, "people are identified by their email"
- Problem: No requirement says that a person has a name and a photo, who sees them, or that they are erased. The list of personal data leaves them out too.
- Fix: Add the name and the optional photo to REQ-27 (upload, change, remove, accepted files and size, who sees them), to the "Personal data" target, to the erasure in REQ-28 and to the file in REQ-53, and show them beside the email in REQ-12.

### 11. Should fix: The dashboard, the tables and the recommended plan are not written down
- About: REQ-33, REQ-34, REQ-40, REQ-47, REQ-52, REQ-2
- Line: comments/gate-1-2.md, "a real dashboard, and tables with search, filters, sorting and pages for users, payments, plans, coupons and messages, with one plan marked as recommended"
- Problem: The requirements have four totals and a user list found by email. Nobody could test the rest of what the person asked for, nor that "Sign out" is only in the account menu.
- Fix: Add the dashboard to REQ-33, the table functions to the five lists, the recommended mark that buyers see to REQ-40, and the place of "Sign out" to REQ-2, each with a check.

### 12. Should fix: One check of the overview cards can't be met
- About: REQ-33
- Line: 02-prd.md, "each card still opens its page, which says there is nothing to show"
- Line: 02-prd.md, "opens Plans, with the number of users on each"
- Problem: There is always a Free plan, so the page "Plans" is never empty, and REQ-33.b would fail even when the app is right.
- Fix: In REQ-33.b, let Plans show each plan with 0 users, and let only Users and Payments say that there is nothing to show.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | Answers on who can sign up, how, and the age limit |
| REQ-2 | in | Sign-in on several devices, for 30 days |
| REQ-3 | in | Accepted answer on wrong passwords |
| REQ-4 | in | Accepted answer on a forgotten password |
| REQ-5 | in | Own and shared tasks, newest at the top |
| REQ-6 | in | The request: add a task |
| REQ-7 | in | The request: tick it off; unticking accepted |
| REQ-8 | in | Accepted answer: owners can change the wording |
| REQ-9 | in | The request: delete it |
| REQ-10 | in | Due date asked for; the spacing comes from the first comment |
| REQ-11 | in | Accepted answer: "Overdue" |
| REQ-12 | in | Sharing asked for; long addresses from the first comment |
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
| REQ-24 | in | A limit that each user sets, within the plan; 0 on Free from the third comment |
| REQ-25 | in | The person asked for a configurable contact |
| REQ-26 | in | The person said to follow the DPDP law; Hindi letters from the third comment |
| REQ-27 | in | Accepted answer on seeing and correcting data |
| REQ-28 | in | Accepted answers on deletion and payment records |
| REQ-29 | in | Accepted answer on working without internet, and the comments |
| REQ-30 | in | Accepted answer on copies staying in step |
| REQ-31 | in | Accepted answer on a failed save or read |
| REQ-32 | in | The first comment asks for a separate owner login |
| REQ-33 | in | The person chose these four totals and asked for cards that open pages |
| REQ-34 | in | The comment and the answer on what the owner sees |
| REQ-35 | in | The person chose task wording |
| REQ-36 | in | The first comment asks for user activities |
| REQ-37 | in | The person chose block and unblock |
| REQ-38 | in | The person chose a free paid plan |
| REQ-39 | in | The person chose deleting an account |
| REQ-40 | in | The admin decides the plans; 0 on Free and GST inside the price are decided |
| REQ-41 | in | The first comment: users are held to the configuration |
| REQ-42 | in | Accepted answer: payment in the app |
| REQ-43 | in | The person chose monthly renewal |
| REQ-44 | in | Accepted answer: move to Free at once |
| REQ-45 | in | Accepted answer on refunds, and the third comment on earlier months |
| REQ-46 | in | A document for each payment is wanted, but as a GST invoice (issue 2) |
| REQ-47 | in | The person chose the three coupon kinds and both ways to limit them |
| REQ-48 | in | Using the coupons that the first comment asks for |
| REQ-49 | in | Accepted answer on settings for all users |
| REQ-50 | in | Accepted answers on price changes |
| REQ-51 | in | The person chose a notice to all users |
| REQ-52 | in | The person chose seeing failed messages |
| REQ-53 | in | The third comment asks for "Download my data" |
