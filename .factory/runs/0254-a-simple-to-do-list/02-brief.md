# A simple to-do list

## Goal
About 100 people each keep track of what is to be done, on several devices, and can share tasks with each other. They add, tick off and delete tasks, with due dates and reminders.

## What we know
- The request: "I want a simple to-do list app."
- "A person can share items with other persons".
- The privacy contact: "Make it configurable in the app".
- Reminders: "Notifications, email, SMS, WhatsApp".
- "In any country. The DPDP law should be followed" (India's data protection law).

## Decisions
- New app or the existing one: a new app (suggestion counts).
- Number of users: "100 people".
- Devices and sign-in: "Multiple devices, with sign-in".
- Browsers: current Chrome, Safari, Edge and Firefox, on phones and computers (suggestion counts).
- Without internet: needed to open the app; once open, it works without (suggestion counts).
- Speed: opens within 2 seconds; a change shows within 1 second (suggestion counts).
- Downtime: up to 1 day (suggestion counts).
- Task content: only the text typed, nothing sensitive expected (suggestion counts).
- Tasks are kept until deleted (suggestion counts).
- Law: "In any country. The DPDP law should be followed".
- Delete asks "Delete this task?" first (suggestion counts).
- A ticked task stays in place, crossed out, and can be unticked (suggestion counts).
- A task's wording can't be edited (suggestion counts).
- Newest task at the top (suggestion counts).
- A task has up to 200 characters; empty ones are refused; duplicates are allowed (suggestion counts).
- With no tasks: "No tasks yet" (suggestion counts).
- A failed save or read shows a message; nothing saved is erased (suggestion counts).
- Open copies stay in step within 2 seconds; deleted tasks never come back (suggestion counts).
- Extras: "Need due date, alarms, reminders, etc".
- Sharing: "A person can share items with other persons".
- Anyone who opens the app can create an account (suggestion counts).
- Sign-in with email and password, the email confirmed by a link (suggestion counts).
- Forgotten password: a reset link by email, valid for 30 minutes (suggestion counts).
- A device stays signed in for 30 days, or until sign-out (suggestion counts).
- After 5 wrong passwords, wait 15 minutes (suggestion counts).
- No screen for managing users; nobody sees another person's tasks unless shared (suggestion counts, with the sharing answer).
- Privacy contact: "Make it configurable in the app".
- Only people who confirm they are 18 or older can sign up (suggestion counts).
- People delete their own account, erasing all their data at once; unused accounts are kept (suggestion counts).
- An account page shows a person's data and lets them change their email; other requests go to the privacy contact (suggestion counts).
- Privacy notice in English and Hindi (suggestion counts).
- DPDP only, not GDPR (suggestion counts).
- A due date is optional, with an optional time, and can be changed or removed (suggestion counts).
- An unticked task past its due date is marked "Overdue" (suggestion counts).
- Alarms: a notification with the device's usual sound is enough (suggestion counts).
- Reminder channels: "Notifications, email, SMS, WhatsApp".
- A reminder is sent once, at a date and time picked for the task (suggestion counts).
- No reminder is sent for a task ticked or deleted before then (suggestion counts).
- Nothing else in this first version (suggestion counts).
- Busiest moment: all 100, in the morning (suggestion counts).
- In two years: up to 200 people with 1,000 tasks each (suggestion counts).

## Questions
1. What can someone do with a task you share with them? (suggested: See it, and tick or untick it)
2. Who gets the reminder for a shared task? (suggested: Everyone on the task, at the one time its owner sets)
3. When one person ticks a shared task, is it done for everyone? (suggested: Yes, for everyone)
4. How do you choose whom to share with? (suggested: Type the email of their account)
5. What if that email has no account? (suggested: The app says so, and nothing is sent)
6. Must the other person accept a shared task before it appears? (suggested: No, it appears at once, showing who shared it)
7. How is a person told that a task was shared with them? (suggested: A notification and an email)
8. Who can end the sharing of a task? (suggested: The owner can remove a person, and a person can remove themselves)
9. May someone you shared with share it further? (suggested: No, only the owner shares)
10. With how many people can one task be shared? (suggested: Up to 20)
11. What happens to a shared task when its owner deletes it, or deletes their account? (suggested: It is removed for everyone)
12. You want the privacy contact set in the app, but there is no managing screen yet. Who may change it? (suggested: Only one owner account, yours, which still sees no one else's tasks)
13. What happens while no privacy contact has been filled in? (suggested: Nobody else can sign up until it is filled in)
14. SMS and WhatsApp cost money for each message and need accounts with a sending service. Will you open and pay for them? (suggested: Yes, I will open and pay for them before launch)
15. Who decides which ways a reminder reaches a person? (suggested: Each person switches each way on or off for themselves)
16. SMS and WhatsApp need a phone number. How is it collected? (suggested: Optional, added by the person and confirmed with a code)
17. Which phone numbers can get SMS and WhatsApp? Cost and registration differ by country. (suggested: Indian numbers only)
18. How many SMS and WhatsApp reminders may one person get in a day? This limits your bill. (suggested: Up to 10 of each)
