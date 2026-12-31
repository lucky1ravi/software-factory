# Notes on the prototype

## What I chose
- Two kinds of user: a person with an account, and the super admin. "Task owner" and "Person a task is shared with" are the same person, in "My tasks" and "Shared with me".
- Task lists open with "All", because a ticked task stays in its place. "To do", "Overdue" and "Done" are beside it.
- People have a name and a photo in their profile, and you see both. A new name starts as the part before the "@".
- Sample plans: Free, Pro ₹99 (recommended), Max ₹199, and three withdrawn ones. You can change which one is recommended.
- A refund lowers the money of the month in which it is reported. Only a full refund of the current month's payment moves a user to Free; one of an earlier month doesn't.
- A move to another paid plan can be undone until it starts. A coupon can be used with it; its price is charged on the start day.
- Prices include 18% GST. The GST number, the rate and the lines on the invoice are samples: your accountant should confirm them.
- Without internet you can add, tick, change and delete tasks. Everything else is refused, and says that nothing was changed.
- GDPR duties shown: the ground for each use, copy, correction, erasure, limiting, objection, withdrawal of consent, an answer within a month, and complaints. People ask through the privacy contact. A lawyer should check them, and a Hindi reader the Hindi text.
- Passwords (user Monsoon-42, super admin Harbour-77) are filled in until somebody signs out, then both sign-in pages stay empty. "Try", "I sign in again" fills them in. The SMS code 482913 is filled in too. Other sample people can sign in with Monsoon-42 too, such as rahul.nair@example.com.
- "Try what happens when" in the dark bar plays lost internet, a ringing reminder, email links and a refund.

## Not in the prototype
- REQ-19, REQ-20: sending and stopping reminders happens in the background.
- REQ-46: the invoice goes by email. It can be opened under the payments.
- REQ-50: old prices for earlier payers are in the data; the page "Plans" says the rule.
- Targets, such as at most 1 hour of downtime, can't be shown.

## Changes
- First version, then corrections from two reviews and the first comment.
- Built anew with the screen standard (comment 2, point 11): dashboard, tables with search, filters, sorting and pages, a recommended plan, profile with photo, "My tasks" apart from "Shared with me", "Sign out" only in the account menu, paying and cancelling refused without internet.
- A due reminder rings while the app is open, until it is stopped (point 1).
- Privacy notice for DPDP and GDPR (point 3). GST invoice instead of the receipt (point 4).
- A plan switch starts when the paid month ends, with the date shown first (point 5).
- Deleting an account also removes its failed messages; the count of phone codes is named as an exception (point 6).
- A way that isn't offered is gone from limits, number box, plans, profile and privacy notice (points 7 and 9).
- Second look, tasks: messages lie in one slim block, so the list starts higher. "Shared with me" has the owner in a column. One task is one card. Clear messages when saving fails and when the plan is full.
- Second look, super admin: monthly renewals on the overview, a chart of use for each user, readable form widths. Sample times lie by day, and more users have SMS and WhatsApp on.
- Review, phone: a new task is one line with "+", one message shows at a time with "1 more", and search, "Filter" and "Select" share one row. Order is in the filter sheet.
- Review: "Select" ticks, unticks, deletes or leaves many tasks after one question. A full plan offers "See done tasks".
- Review: lists of users, payments, messages, coupons and history have cards of their own on a phone; so do plans, notices and the tasks of one user.
- Review: a long email address has a line of its own in shared tasks, notifications and the question before deleting.
- Review: plan buttons are switched off while a payment waits, and without internet with "Needs internet".
- Last look: users show a state only when blocked, and "Paid so far" instead. "Needs you" has more room. Some early users are on withdrawn plans. On a phone, the plan page without internet and the date on the invoice no longer break.
- Third review: a phone asks for notifications before it shows a notice, and only those who had an account see a notice. "Nothing yet" shows a new account. Blocking has no "Undo".
- Third review: a coupon is given back when its planned move is called off, also by blocking, a refund, a free plan or deleting. On Free, the last paid month is over.
- Third review: without internet, no message says that others have a change already, and the reminder line says what may still be sent (new page "One task: ticked without internet").
- Latest look: "Shared with me" says "You can update" or "You can edit" in plain words, because the old sign looked like a button. "What you use" also shows the most people on one task. Sample renewals no longer pile up on the 28th.
- Clear rule for refunds of earlier months (point 8). In a history, nothing happens between "Signed out" and "Signed in" (point 10).
