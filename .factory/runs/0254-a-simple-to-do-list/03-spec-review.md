# Review of the requirements

## Issues

### 1. Should fix: The account deletion check says more is erased than other rules allow
- About: REQ-28, REQ-23, REQ-52
- Line: 02-prd.md, "history and unshared tasks are erased, leaving only the payment records."
- Line: 02-prd.md, "the count for a number is kept until that day ends, not linked to any account, even if an account that asked is deleted"
- Problem: The new rule for phone codes keeps a deleted person's number until the day ends, and the list of failed messages holds their email for 30 days, so one tester would fail REQ-28.a and another would pass it.
- Fix: Name the day's code count as an exception in REQ-28.a and under "Kept for", and say on a "Suggested" line that deleting an account also removes its entries from the failed messages.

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
