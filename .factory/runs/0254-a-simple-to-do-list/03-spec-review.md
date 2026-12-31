# Review of the requirements

## Issues

### 1. Suggestion: One check on erasing a phone number forgets the day's code count
- About: REQ-54, REQ-23
- Line: 02-prd.md, "when they remove both, then both are erased and they can still use their tasks"
- Line: 02-prd.md, "the count for a number is kept until that day ends"
- Problem: If a code was asked for on the same day, the number is still held in the count until midnight, so a tester who looks at the stored data could fail REQ-54.b.
- Fix: Add "apart from that day's count of phone codes" to REQ-54.b, as in REQ-28.a.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | Answers on who can sign up, how, and the age limit |
| REQ-2 | in | Sign-in on several devices, for 30 days; "Sign out" in the account menu from the second comment |
| REQ-3 | in | Accepted answer on wrong passwords |
| REQ-4 | in | Accepted answer on a forgotten password |
| REQ-5 | in | "My tasks" and "Shared with me" from the second comment |
| REQ-6 | in | The request: add a task |
| REQ-7 | in | The request: tick it off; unticking accepted |
| REQ-8 | in | Accepted answer: owners can change the wording |
| REQ-9 | in | The request: delete it |
| REQ-10 | in | Due date asked for; the spacing comes from the first comment |
| REQ-11 | in | Accepted answer: "Overdue" |
| REQ-12 | in | Sharing asked for; long addresses and photos from the comments |
| REQ-13 | in | The person asked for sharing modes |
| REQ-14 | in | Accepted answer: one tick for everyone |
| REQ-15 | in | Accepted answer: a notification and an email |
| REQ-16 | in | Accepted answer on ending sharing |
| REQ-17 | in | The person asked for the archived state and a notification |
| REQ-18 | in | The person asked for reminders |
| REQ-19 | in | The person named the four ways and who gets them |
| REQ-20 | in | Accepted answer: it is not sent |
| REQ-21 | in | Alarms asked for; ringing while the app is open from the second comment |
| REQ-22 | in | Accepted answer: each person switches each way |
| REQ-23 | in | Accepted answers on phone numbers, and the comment on the limit per number |
| REQ-24 | in | A limit that each user sets, within the plan; 0 on Free from the third comment |
| REQ-25 | in | The person asked for a configurable contact |
| REQ-26 | in | Both laws are decided; Hindi letters from the third comment |
| REQ-27 | in | Accepted answer on seeing and correcting data; profile with photo from the second comment |
| REQ-28 | in | Accepted answers on deletion and payment records, and the second comment |
| REQ-29 | in | Accepted answer on working without internet, and the comments |
| REQ-30 | in | Accepted answer on copies staying in step |
| REQ-31 | in | Accepted answer on a failed save or read |
| REQ-32 | in | The first comment asks for a separate owner login |
| REQ-33 | in | The person chose the four totals, and asked for a dashboard and cards that open pages |
| REQ-34 | in | The answer on what the owner sees, and the tables from the second comment |
| REQ-35 | in | The person chose task wording |
| REQ-36 | in | The first comment asks for user activities |
| REQ-37 | in | The person chose block and unblock |
| REQ-38 | in | The person chose a free paid plan |
| REQ-39 | in | The person chose deleting an account |
| REQ-40 | in | The admin decides the plans; Free limits, GST and the recommended plan are from the comments |
| REQ-41 | in | The first comment: users are held to the configuration |
| REQ-42 | in | Accepted answer: payment in the app; the plan switch is from the second comment |
| REQ-43 | in | The person chose monthly renewal |
| REQ-44 | in | Accepted answer: move to Free at once |
| REQ-45 | in | Accepted answer on refunds, and the third comment on earlier months |
| REQ-46 | in | The second comment asks for a GST invoice |
| REQ-47 | in | The person chose the three coupon kinds and both ways to limit them |
| REQ-48 | in | Using the coupons that the first comment asks for |
| REQ-49 | in | Accepted answer on settings for all users, and the second comment on ways not offered |
| REQ-50 | in | Accepted answers on price changes |
| REQ-51 | in | The person chose a notice to all users |
| REQ-52 | in | The person chose seeing failed messages; the table is from the second comment |
| REQ-53 | in | The third comment asks for "Download my data" |
| REQ-54 | in | The second comment asks for the extra GDPR duties |
| REQ-55 | in | The second comment asks for the extra GDPR duties |
| REQ-56 | in | The second comment asks for the extra GDPR duties |
| REQ-57 | in | The second comment asks for the extra GDPR duties |
| REQ-58 | in | The second comment asks for the extra GDPR duties |
| REQ-59 | in | The second comment asks for the extra GDPR duties |
| REQ-60 | in | The second comment asks for the extra GDPR duties |
| REQ-61 | in | The second comment asks for a table of payments |
