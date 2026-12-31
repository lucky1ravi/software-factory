From lucky1ravi to agent 4 (Prototype Builder), 2026-12-31T02:18:49+00:00

Please change these points. Everything else stays as it is.
1. Is a notification enough as an alarm? REQ-21: while the app is open, a due reminder also plays a ringing sound until the person stops it, as far as the browser and device allow. Add a check for it, and change the 'Out of scope' line about a ringing alarm to cover only a closed app and an installed phone app.
2. How long may the app be down? Targets, Downtime: change to unavailable for at most 1 hour at a time, and change the matching line under 'Assumptions'.
3. Which privacy laws do you follow? Targets, Laws: follow India's DPDP law and Europe's GDPR. Update REQ-26, the 'Assumptions' line about GDPR and remove GDPR from 'Out of scope'. List the extra GDPR duties as requirements with checks, for a lawyer to confirm.
4. Is a simple receipt enough? REQ-46: send a GST invoice for each successful payment instead of the simple receipt, with your GST number, supplied at setup, and the details an accountant confirms; drop the limit of 6 details and update the checks. Remove GST invoices from 'Out of scope'.
5. What happens to the old payment on a plan switch? REQ-42: a move from one paid plan to another starts when the current paid month ends; nothing is charged until then, when the new price is charged and the old renewal is cancelled at the payment service. The page says the start date before the user confirms. Add a check.
6. Put this right. REQ-28, REQ-23, REQ-52: The rules disagree on what is left after someone deletes their account. REQ-28.a says only payment records remain, but the day's count of phone codes keeps the number and the failed-message list holds the email for 30 days. Name the code count as an exception in REQ-28.a and under "Kept for", and add a "Suggested" line that deleting an account removes its failed messages.
7. Put this right. REQ-49, REQ-24; settings, plans: After you stop offering SMS or WhatsApp, users still see limits and plan lines that promise it. The reminder settings keep the daily number, its entry box and the 'Needed for SMS and WhatsApp' text, and plan lines still list the messages, against REQ-49 and lesson L32 (worked out from the page code, not clicked). Leave a way that is not offered out of all of these, and hide the limit and phone number boxes when neither is offered.
8. Put this right. Refunding an earlier month's payment has no clear rule (REQ-33, REQ-45): it isn't said which month's money total it lowers, or whether it moves a user who has paid for the current month to Free.
9. Put this right. On "Reminder settings", the daily limit for SMS and WhatsApp and the line under the mobile number still show when the super admin no longer offers those ways. Plan descriptions still name them too.
10. Put this right. In one user's history (asha.verma@​example.com), "Reminder settings changed" is listed after "Signed out" on the same evening. Also reported as: In the sample history on 'One user', reminder settings are changed two minutes after the user signed out.
11. In my own words: Please build the prototype again with the new screen standard. Super admin: a real dashboard, and tables with search, filters, sorting and pages for users, payments, plans, coupons and messages, with one plan marked as recommended. Users: their own sign-in, a profile with photo, "My tasks" and "Shared with me" as separate places, and "Sign out" only in the account menu. Without internet, paying and cancelling must be refused.

This is decided, so don't bring it up again:
- How is your own sign-in protected? Email and password only
- Is a notification enough as an alarm? Also ring while the app is open
- How long may the app be down? Up to 1 hour
- Which privacy laws do you follow? Also GDPR
- Is a simple receipt enough? GST invoice
- What happens to the old payment on a plan switch? Switch when the month ends
