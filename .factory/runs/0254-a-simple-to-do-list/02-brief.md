# A simple to-do list

## Goal
About 100 people each keep track of what is to be done, on several devices, after signing in. They add, tick off and delete tasks, and get due dates and reminders.

## What we know
- The request: "I want a simple to-do list app."
- Users: "100 people".
- "Multiple devices, with sign-in".
- "In any country. The DPDP law should be followed" (India's data protection law).
- "Need due date, alarms, reminders, etc".

## What conflicts
- "100 people" and the earlier suggestion for the busiest moment, "1 person", which was not answered. Question 23 settles it.
- "100 people" and the earlier suggestion for growth, "still 1 user". Question 24 settles it.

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

## Size and rules
| Topic | Where it is settled |
| --- | --- |
| Users | 00-answers.md, "100 people" |
| Users | Question 1 |
| Busiest hour | Question 23 |
| Growth | Question 24 |
| Speed | Decisions, suggestion counts |
| Downtime | Decisions, suggestion counts |
| Personal data | Decisions, suggestion counts (task text) |
| Personal data | Question 3 (sign-in details) |
| Kept for | Decisions, suggestion counts (tasks) |
| Kept for | Question 10 (accounts) |
| Laws | 00-answers.md, "The DPDP law should be followed" |
| Devices and browsers | Decisions, suggestion counts |

## Questions
1. Does each person have their own private list? (suggested: Each has their own private list)
2. Who can create an account? (suggested: Anyone who opens the app)
3. How do people sign in? (suggested: Email and password, with the email confirmed by a link)
4. What if someone forgets their password? (suggested: A reset link by email, valid for 30 minutes)
5. How long does a device stay signed in? (suggested: 30 days, or until they sign out)
6. What happens after repeated wrong passwords? (suggested: After 5 wrong tries, wait 15 minutes)
7. Does anyone manage the users inside the app? (suggested: No admin screen, and nobody sees another person's tasks in the app)
8. The DPDP law needs a contact for privacy questions and complaints. What name and email should the app show? (suggested: Your name and email, which you give before launch)
9. The DPDP law needs a parent's verified consent for anyone under 18. May under-18s use the app? (suggested: No, sign-up asks people to confirm they are 18 or older)
10. How can a person remove their account, and how long is an unused one kept? (suggested: They delete it themselves, erasing all their data at once; unused accounts are kept)
11. How does a person see and correct the data held about them, as the DPDP law requires? (suggested: An account page shows it and lets them change their email; other requests go to the contact email)
12. The DPDP law lets people read the privacy notice in English or a listed Indian language. Which languages do you want? (suggested: English and Hindi)
13. You said any country. Must laws besides DPDP be followed, such as Europe's GDPR? (suggested: DPDP only)
14. Does a due date have a time? (suggested: A date, with a time if they want one; both optional)
15. Can a due date be changed or removed later? (suggested: Yes)
16. What should happen when a task passes its due date without being ticked? (suggested: It is marked "Overdue")
17. An app opened in a browser can't promise a ringing alarm when it is closed or the phone is silent. What do you need for "alarms"? (suggested: A notification with the device's usual sound is enough)
18. How should a reminder reach a person? (suggested: Notification on their devices; Email)
19. When is a reminder sent? (suggested: At one date and time the person picks for that task)
20. If nobody reacts to a reminder, what then? (suggested: It is sent once only)
21. What happens to the reminder when its task is ticked or deleted before then? (suggested: It is not sent)
22. You wrote "etc". Is anything else needed in this first version? (suggested: Nothing else)
23. Of the 100 people, how many may use it at the same moment? (suggested: All 100, in the morning)
24. How big could it be in two years? (suggested: Up to 200 people with 1,000 tasks each)
