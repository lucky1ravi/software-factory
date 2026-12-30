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

## What conflicts
- "look for user activities" may clash with the accepted rule that the owner "still sees no one else's tasks" (question 12).
- Plans that limit messages would clash with "There is no limit" (question 3).

## Questions
These are only about the super admin's side.
1. What plans should exist at launch, with what price and limits? (suggested: Free with no SMS or WhatsApp; Pro at ₹99 a month with up to 10 of each a day)
2. What may differ between plans? (suggested: SMS and WhatsApp reminders a day)
3. You said there is no limit on a person's daily SMS and WhatsApp number. May a plan now set a highest number? (suggested: Yes, the plan sets the highest, and each person chooses up to it)
4. How do users pay? (suggested: Online in the app, through a payment service that you open an account with)
5. Does a paid plan renew by itself? (suggested: No, each payment buys one month and the person pays again)
6. In which money do they pay? (suggested: Indian rupees only)
7. What happens when a paid month ends without a new payment? (suggested: The person moves to Free at once, and nothing is deleted)
8. How are refunds made? (suggested: In the payment service's own site; the app then shows the payment as refunded and moves the person to Free)
9. What proof of payment does a user get? (suggested: A simple receipt by email)
10. If you change a plan's price or limits, what about people who already paid? (suggested: They keep what they bought until it ends)
11. What can a coupon give? (suggested: A percentage off one payment)
12. What may you see about each user? (suggested: Email; Sign-up date and last sign-in; Number of tasks; Plan and payments)
13. What limits a coupon? (suggested: You set its end date and total uses; each person can use it once)
14. What can you do to a user's account? (suggested: Block and unblock it)
15. Which totals should your first screen show? (suggested: Registered users; Users on each plan; Money received this month)
16. Which settings do you change for all users? (suggested: Privacy contact; Which reminder ways are offered; Daily SMS and WhatsApp number before a person changes it)
17. What else do you need to maintain the product? (suggested: Nothing else)
18. How do you sign in as super admin, on your separate page? (suggested: Password and a code sent to your email)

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
