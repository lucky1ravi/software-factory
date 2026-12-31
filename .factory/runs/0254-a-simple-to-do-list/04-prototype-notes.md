# Notes on the prototype

## What I chose
- Two kinds of user: a person with an account, and the super admin. "Task owner" and "Person a task is shared with" are the same person, in "My tasks" and "Shared with me".
- Task lists open with "All", because a ticked task stays in its place. "To do", "Overdue" and "Done" are beside it.
- Sample plans: Free, Pro ₹99 (recommended), Max ₹199, and three withdrawn ones. You can change which one is recommended.
- "Needs you now" lists at most five things, late charges first, and links to all of them. Overview opens with the chart of the last 30 days; 12 weeks and 12 months are beside it.
- When a list is opened from a card, an earlier search in it is cleared, so that it shows what the card counts.
- "Download my data" shows what is in the file. The prototype saves nothing on the device.
- Hindi: where a device has no Hindi letters, the button says "Hindi" and the page says so, instead of empty boxes. The finished app must bring its own Hindi letters (REQ-26.c). I have not looked at this on a real phone or laptop.
- Samples to confirm: GST number, address, tax code and rate (accountant); the representative in Europe, the countries and the legal reasons in the notice (lawyer); the Hindi text (a Hindi reader).
- Passwords (user Monsoon-42, super admin Harbour-77) and the SMS code 482913 are filled in until somebody signs out. "Try", "I sign in again" fills them in again.
- "Try what happens when" in the dark bar plays lost internet, a ringing reminder, email links and a refund.

## Not in the prototype
- REQ-19, REQ-20: sending and stopping reminders happens in the background.
- REQ-46: the invoice goes by email. It can be opened under the payments.
- REQ-50: old prices for earlier payers are in the data; the page "Plans" says the rule.
- REQ-56 to REQ-59: duties on paper, outside the app.
- Targets, such as at most 1 hour of downtime, can't be shown.

## Changes
- First version, corrections from two reviews and the first comment; then built anew with the screen standard (comment 2), and improved after three more reviews.
- Comment 3, point 1: Free has 0 SMS and 0 WhatsApp a day on the plan pages, in the reminder settings, before cancelling and in your settings (new page "Reminder settings: on Free").
- Comment 3, point 2: "Download my data" on "Your data" asks for the password, then shows the file. "Your data" lists the seven rights.
- Comment 3, point 3: the refund rule stays as it was, and is on the page of each paid payment.
- Comment 3, point 4: no empty boxes on the Hindi button (see "What I chose").
- Comment 3, point 5: without internet, "Share" and "Add a person" are switched off with "Needs internet", and the message at the top says so, on a phone too. An email typed before stays.
- Comment 3, point 6: every card on Overview opens its page, with the entries that it counts.
- New requirements: change against 30 days ago on the cards, "Needs you now", more filters and 50 rows in your tables, "This month" and the invoice number in Payments, no invoice for a late charge, a name at sign-up, and a privacy notice with both laws and a legal reason for each use.
- New page "Plan: the connection is lost while cancelling": it doesn't say "Cancelled" until that is known.
- "Your file is ready": each email has a line of its own, with "Edit", "Update" or "View only" below it. "Plan the family lunch on Sunday" is now also shared with the longest sample address.
- Second look: portraits fit the names, the super admin's sign-in has a picture, the privacy notice before signing in shows the app's name and a way back at the top, a ringing reminder is one that is due now, and "Delete account" also names the photo.
- Last review: "a reminder is due now" rings only while notifications are offered, switched on and online, and otherwise says why nothing rings. "This device" in the reminder settings says so too (new page "Reminder settings: notifications switched off").
- Last review: failed messages show the user's email below the name on a phone, and "Coming up" and "Also coming up" show the owner's name and email at each shared task.
- Latest look at all pictures: "Latest payments" keeps its heading in a new app, a coupon's list is headed "Who used it", a user's page shows six latest actions, and the privacy notice names the services in one clear list (Hindi too).
- After looking at all pictures: the page of a task lists the next tasks with a date ("Also coming up"), the money chart on Overview fills its card, a coupon also shows when it was made, and the click path for a plan without internet looks for the words that are on the page.
