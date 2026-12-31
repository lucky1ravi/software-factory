# Notes on the prototype

## What I chose
- Name "To-do list", a blue main colour and a phone-first single column. The super admin area has a darker header.
- Sample plans: Free (3 people per task, 50 tasks, 5 SMS and 5 WhatsApp), Pro ₹99, and a withdrawn Starter ₹49. Sample coupons include SAVE50, NEWYEAR20, FREE7 and WELCOME100.
- "Money received this month" (₹198) includes a late ₹99 charge until its refund is reported.
- Plans and coupons share one screen. Some states are reached by "Sample" buttons, to stay within 20 screens.
- A long email address has its own line. On phones, boxes lose their side edges to give it room. Messages leave addresses out.
- The privacy notice in English and Hindi is a short draft. A lawyer and a Hindi reader should check it.
- The sample "now" is 29 Dec 2026, 10:00. All people and addresses are made up.
- User sample password Monsoon-42, SMS code 482913. Super admin: owner@example.com, Harbour-77.
- Dashed "Sample only" boxes stand in for email links, the payment service, lost internet and other people's actions.
- A screen picked in the dark bar starts again with fresh sample data, but keeps what the super admin changed, until the page is loaded again. A blocked or deleted user then sees only the sign-in page.

## Not in the prototype
- REQ-19: sending reminders happens in the background.
- REQ-20: stopping reminders happens in the background.
- REQ-46: receipts are sent by email.
- REQ-50: earlier payers keeping their price happens in the background; the plan form says it.
- Real emails, SMS, WhatsApp messages, device notifications and payments.

## Changes
- First version.
- On the list, the owner's email has its own full-width line.
- Without internet, ticks, saves and deletes say that others get them when the connection returns.
- The sign-out warning shows on every signed-in screen, and the offline sample buttons stay on the list.
- Sign-in follows a new password, a new account, a changed email and a deleted account.
- "Removed" and reconnect messages stay in view. Conflicts have their own sample button.
- Added a task deleted by an owner who keeps the account, with its notice.
- The sample password stands only in "Sample only" boxes.
- Long email addresses (comment 1 and 4, review 1): own line in the people list and account page; left out of messages.
- Offline "Remove reminder" no longer promises that nothing will be sent (comment 2, review 2).
- Phone codes are also counted for each number (comment 3).
- More space between a wrapped task name and its date (comment 5).
- Super admin area with its own sign-in: totals, users, plans and coupons, messages, settings (comment 6, REQ-32 to REQ-52).
- Users got a "Plan" page to buy, use coupons and cancel; plan limits and notices now apply.
- "Privacy contact" moved to the super admin's settings. The notices page is now a sample box under the shared list.
- The super admin's changes stay when the screen or role is switched (review 1).
- A reminder way that isn't offered is left out of the account page and the "Allow notifications" box (review 1).
- Email addresses in the user list and on "One user" are in normal weight, to fit a phone (review 2).
