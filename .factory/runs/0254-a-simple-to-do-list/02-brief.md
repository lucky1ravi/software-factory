# A simple to-do list

## Goal
About 100 people each keep track of what is to be done, on several devices, and can share tasks with each other. They add, tick off and delete tasks, with due dates and reminders.

## What we know
- The request: "I want a simple to-do list app."
- "A person can share items with other persons".
- The privacy contact: "Make it configurable in the app".
- Reminders: "Notifications, email, SMS, WhatsApp".
- "In any country. The DPDP law should be followed" (India's data protection law).
- What a person can do with a shared task "depends on the mode in which it is shared, like edit, update, view only".

- There are two kinds of people: the "super admin/owner of this app who controls the platform" and the users.
- The super admin has a separate login, decides plans, checks payments and user activity, sees how many users are registered, creates coupons, and configures and maintains the product.

## Questions
1. When an account is deleted, what happens to the records of its payments? You accepted earlier that deleting erases all data. (suggested: Keep each payment's email, plan, amount, date and receipt number)
2. If you raise a plan's price, what does someone already renewing monthly pay? (suggested: The old price until they cancel)

## Decisions
- Plans and prices: "Admin will decide it".
- Plans differ in SMS and WhatsApp a day, people per task and number of tasks.
- The plan sets the highest daily message number; this replaces "There is no limit" (suggestion counts).
- Payment: online in the app, through a payment service (suggestion counts), in Indian rupees (suggestion counts).
- Renewal: "Yes, monthly until the person cancels".
- A missed payment moves the person to Free; nothing is deleted (suggestion counts).
- Refunds are made in the payment service's site; the app shows them and moves the person to Free (suggestion counts).
- A simple receipt by email (suggestion counts).
- After a plan changes, people keep what they bought until it ends (suggestion counts).
- Coupons: percentage off, fixed amount off, or free days; with limits or without, chosen for each.
- You see email, dates, number of tasks, plan, payments, history and task wording. This replaces "sees no one else's tasks".
- You can block, unblock, give a paid plan free and delete an account.
- First screen: registered users, users per plan, money this month, active in 7 days.
- Settings: privacy contact, reminder ways offered, starting message number (suggestion counts).
- You can send a notice to all and see failed messages.
- Your sign-in: "Email and password only".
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
- People delete their own account, erasing all their data at once; unused accounts are kept (suggestion counts). Shared tasks: see the archived answer below.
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
- Sharing modes: "like edit, update, view only".
- A shared task's reminder goes to "Everyone with whom it is shared".
- When the owner deletes a shared task or their account: "Everyone gets a notification".
- When one person ticks a shared task, it is done for everyone (suggestion counts).
- People to share with are chosen by typing their account's email; an email with no account is refused with a message (suggestion counts).
- A shared task appears at once, showing who shared it, with a notification and an email (suggestion counts).
- The owner can remove a person, and a person can remove themselves; only the owner shares; up to 20 people per task (suggestion counts).
- Only your one owner account sets the privacy contact; nobody else can sign up until it is filled in (suggestion counts).
- You open and pay for the SMS and WhatsApp sending services before launch (suggestion counts).
- Each person switches each reminder way on or off (suggestion counts).
- Phone number: optional, confirmed with a code; Indian numbers only (suggestion counts).
- Daily SMS and WhatsApp limit: "configurable by each logged-in user".
- "Update": tick or untick the task (suggestion counts).
- "Edit": also change its wording, due date and reminder time (suggestion counts).
- Owners can change the wording of their own tasks (suggestion counts). This replaces the earlier "no editing".
- The mode is chosen for each person, and the owner can change it later (suggestion counts).
- After the owner deletes a shared task or account: "The others can still see the task, but in an archived state. They can't change anything".
- Highest daily SMS and WhatsApp number: "There is no limit".
- Daily number before a person changes it: 5 of each (suggestion counts).
