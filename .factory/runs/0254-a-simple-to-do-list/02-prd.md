# A simple to-do list

## Goal
About 100 people each keep track of what they have to do, on several devices. They add, tick off and delete tasks, set due dates and reminders, and can share tasks with each other. You, the super admin, run the platform: plans, payments, coupons, users and settings.

## Users
- Person with an account: keeps their own tasks, picks a plan, and sets their own reminder ways, phone number and daily message limits.
- Task owner: the person who added a task. Only they can share or delete it.
- Person a task is shared with: can view it, update it or edit it, as the owner chose.
- Super admin (you): one account with its own sign-in page. Runs plans, coupons and settings, and sees users, their payments, their history and the wording of their tasks.

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
| Users | 100 people | Load test with 100 accounts | 00-answers.md, "100 people" |
| Busiest hour | 100 people at the same time, in the morning | Load test with 100 people signed in at once | Assumed |
| Growth | 200 people with 1,000 tasks each within two years | Load test with that amount of data | Assumed |
| Speed | The app opens within 2 seconds; adding, ticking or deleting shows within 1 second | Timed on a phone and on a computer, with the growth data loaded | Assumed |
| Downtime | Unavailable for at most 1 day at a time | The record of outages is looked at | Assumed |
| Personal data | Email, password, optional phone number, task text, dates, sharing, plan, payments and a history of actions; you can see each user's email, sign-up and last sign-in dates, number of tasks, task wording, plan, payments and history | The list of what is stored and what your screens show is looked at | Assumed |
| Kept for | Tasks until deleted; unused accounts are kept; history until the account is deleted; payment records also after that | An old task and an unused account are still there; deleted data is gone, apart from payment records | Assumed |
| Laws | India's DPDP law, for users in any country | A lawyer looks at the privacy notice and the handling of data | 00-answers.md, "In any country. The DPDP law should be followed" |
| Devices and browsers | Current Chrome, Safari, Edge and Firefox, on phones and computers | Each check is tried in each browser, on a phone and a computer | Assumed |

## Assumptions
- Busiest hour: all 100 people may use the app at the same time, in the morning.
- Growth: up to 200 people with 1,000 tasks each in two years.
- Speed: the app opens within 2 seconds, and a change shows within 1 second.
- Downtime: being unavailable for up to 1 day is acceptable.
- Personal data: tasks hold only the text people type, and nothing sensitive is expected. The app also keeps plans, payments and a history of actions. You chose to see task wording; your screens don't show phone numbers or passwords.
- Kept for: a task is kept until it is deleted, an unused account is kept, history is kept until the account is deleted, and payment records stay after that.
- Devices and browsers: current Chrome, Safari, Edge and Firefox, on phones and computers.
- The app's screens are in English. Only the privacy notice is also in Hindi.
- Only India's DPDP law is followed, not Europe's GDPR, although people may be in any country.
- You open and pay for the SMS and WhatsApp sending services before launch.
- You also open an account with a payment service before launch.

## Requirements

### REQ-1: Create an account
Anyone who opens the app can create an account with an email and a password, and confirms the email by a link. They must confirm that they are 18 or older.
- Source: 00-answers.md, "Anyone who opens the app"
- Source: 00-answers.md, "Email and password, with the email confirmed by a link"
- Source: 00-answers.md, "No, sign-up asks people to confirm they are 18 or older"
- Suggested: a password has at least 8 characters; the confirmation link works once, for 24 hours, and a new one can be requested
- Suggested: sign-up shows the privacy notice and asks the person to agree to it
- Suggested: signing up with an email that already has an account shows the same "Check your email" message, and that email is told an account exists
- Suggested: passwords and confirmation links are never printed or logged, and passwords are never stored in a readable form
- Screen: yes
- REQ-1.a: Given a new email, when the person signs up with a password of 8 characters, confirms being 18 or older, agrees to the notice and opens the link, then they can sign in.
- REQ-1.b: Given the age box or the agreement box is not ticked, when the person tries to sign up, then no account is made and the page says why.
- REQ-1.c: Given an account whose email is not confirmed, when the person tries to sign in, then they are not let in and can ask for a new link.
- REQ-1.d: Given a confirmation link older than 24 hours or already used, when it is opened, then it confirms nothing and offers a new link.
- REQ-1.e: Given a sign-up and a confirmation have been done, when the logs and the stored data are looked at, then no password or confirmation link is printed or logged, and no password can be read.

### REQ-2: Sign in and sign out
A person signs in with email and password on any of their devices. A device stays signed in for 30 days, or until they sign out.
- Source: 00-answers.md, "Multiple devices, with sign-in"
- Source: 00-answers.md, "30 days, or until they sign out"
- Suggested: the 30 days count from sign-in; signing out removes the tasks from that device, and only the sign-in page shows afterwards
- Suggested: if changes are still waiting to be saved, sign-out first warns that they will be lost
- Suggested: when a sign-in ends without sign-out (the 30 days pass or the password is reset), an open or offline device shows only the sign-in page at its next contact; its unsent changes are kept, and are sent only after the same person signs in again, never for another account and never shown to another person; if the account was deleted, they are erased
- Screen: yes
- REQ-2.a: Given a confirmed account, when the person signs in on a phone and on a computer, then both show the same tasks.
- REQ-2.b: Given a signed-in person, when they sign out and press the browser's back button, then only the sign-in page shows.
- REQ-2.c: Given a sign-in made 31 days ago, when the app is opened with internet, then it asks to sign in again.
- REQ-2.d: Given a change made without internet, when the person presses sign out, then a warning appears, and cancelling it keeps them signed in with the change.
- REQ-2.e: Given an offline device with an unsent change whose 30 days have passed, when the connection returns, then only the sign-in page shows and nothing is sent; after the same person signs in, the change is sent.
- REQ-2.f: Given such a device, when another person signs in on it, then the unsent change is neither shown nor sent.

### REQ-3: Wait after wrong passwords
After 5 wrong passwords, the person waits 15 minutes.
- Source: 00-answers.md, "After 5 wrong tries, wait 15 minutes"
- Suggested: the 5 are in a row for one email; during the wait even the right password is refused and tries are not counted; the count restarts after the wait or a successful sign-in
- Screen: yes
- REQ-3.a: Given 4 wrong tries, when the right password is entered, then the person is signed in and the count is 0.
- REQ-3.b: Given 5 wrong tries, when the right password is entered 14 minutes later, then it is refused and the page says to wait; after 15 minutes it works.

### REQ-4: Reset a forgotten password
A person who forgot their password gets a reset link by email, valid for 30 minutes.
- Source: 00-answers.md, "A reset link by email, valid for 30 minutes"
- Suggested: the link works once; a reset signs out all devices, ends a wrong-password wait and is confirmed to the person by email
- Suggested: the page shows the same message whether or not the email has an account
- Suggested: reset links and new passwords are never printed or logged; a device signed out by a reset behaves as REQ-2 says for a sign-in that ended
- Screen: yes
- REQ-4.a: Given a link sent 10 minutes ago, when the person sets a new password of 8 or more characters, then the new one works, the old one doesn't, and an email confirms the change.
- REQ-4.b: Given a link sent 31 minutes ago or already used, when it is opened, then the password stays and the page offers a new link.
- REQ-4.c: Given an email with no account, when a reset is asked for, then the page shows the usual message and no link is sent.
- REQ-4.d: Given a device that is open and signed in, when the password is reset elsewhere, then at its next contact it shows only the sign-in page.
- REQ-4.e: Given a reset has been done, when the logs are looked at, then neither the reset link nor the new password is in them.

### REQ-5: Own list of tasks
A signed-in person sees their own tasks and those shared with them, newest at the top. No other user sees a task that isn't theirs or shared with them; only the super admin can read its wording (REQ-35).
- Source: 00-answers.md, "A person can share items with other persons"
- Source: 00-answers.md, "Newest at the top"
- Source: 00-answers.md, "No tasks yet"
- Source: 00-answers.md, "nobody sees another person's tasks in the app"
- Source: 00-answers.md, "The wording of their tasks"
- Suggested: a shared task is placed by the date it was added, like any other
- Screen: yes
- REQ-5.a: Given tasks A added before B, when the list opens, then B is above A.
- REQ-5.b: Given no tasks, when the list opens, then it says "No tasks yet".
- REQ-5.c: Given a task not shared with a person, when that person tries to open it by any address or request, then nothing of it is shown.

### REQ-6: Add a task
A person adds a task of up to 200 characters.
- Source: 00-request.md, "I add a task, tick it off when it's done, and delete it."
- Source: 00-answers.md, "Up to 200 characters"
- Source: 00-answers.md, "Yes, both are listed"
- Suggested: spaces at the start and end are removed
- Suggested: a task is told apart by its wording, its due date and time if it has them, and its owner's email; lists show the owner's email on tasks shared with you (your own show none), and messages about a task always show it; tasks that are equal in all of these look alike
- Screen: yes
- REQ-6.a: Given the list, when the person adds "Buy milk", then it appears at the top, not ticked.
- REQ-6.b: Given an empty entry or only spaces, when the person adds it, then no task is made.
- REQ-6.c: Given a text of 201 characters, when the person adds it, then it is refused with the limit shown and the text stays in the box; 200 characters are accepted.
- REQ-6.d: Given a task "Buy milk", when the person adds "Buy milk" again, then both are listed, and with no due date on either they look alike.
- REQ-6.e: Given two tasks "Buy milk" shared with a person by two different owners, when that person's list opens, then each shows its own owner's email.

### REQ-7: Tick and untick a task
A ticked task stays in its place, crossed out, and can be unticked.
- Source: 00-request.md, "tick it off when it's done"
- Source: 00-answers.md, "It stays in its place, shown crossed out"
- Source: 00-answers.md, "Can you untick a task that you ticked by mistake? (suggested: Yes)"
- Screen: yes
- REQ-7.a: Given an unticked task in second place, when it is ticked, then it stays second and is crossed out.
- REQ-7.b: Given a ticked task, when it is unticked, then it is no longer crossed out.

### REQ-8: Change a task's wording
The owner can change the wording of their task.
- Source: 00-answers.md, "Yes, owners can too"
- Screen: yes
- REQ-8.a: Given a task "Buy milk", when the owner changes it to "Buy bread", then everyone on it sees "Buy bread".
- REQ-8.b: Given a task, when the owner saves it empty or with 201 characters, then the old wording stays and the page says why.

### REQ-9: Delete a task
The owner can delete their task, after the app asks "Delete this task?". It can't be brought back.
- Source: 00-request.md, "delete it"
- Source: 00-answers.md, "Delete this task?"
- Screen: yes
- REQ-9.a: Given an own task, when the owner deletes it and confirms, then it leaves the owner's list on all their devices.
- REQ-9.b: Given the question "Delete this task?", when the owner cancels, then the task stays.

### REQ-10: Due date
A task can have a due date, with a time if wanted. Both are optional and can be changed or removed.
- Source: 00-answers.md, "Need due date, alarms, reminders, etc"
- Source: 00-answers.md, "A date, with a time if they want one; both optional"
- Source: 00-answers.md, "Can a due date be changed or removed later? (suggested: Yes)"
- Source: comments/gate-1-1.md, "a task name that wraps onto two or more lines sits tight against the date line below it"
- Suggested: dates are picked with the device's date and time pickers, shown like "5 Jan 2027, 09:00" in the viewer's local time; a date without a time stays that same date for everyone
- Suggested: the space between a task's name and its date line is at least 4 px
- Screen: yes
- REQ-10.a: Given a task, when the owner sets 5 Jan 2027 at 09:00, then it shows "5 Jan 2027, 09:00".
- REQ-10.b: Given a task with a due date, when the owner removes it, then no date and no "Overdue" mark show.
- REQ-10.c: Given no date, when the owner tries to set only a time, then it is not saved.
- REQ-10.d: Given a phone 375 px wide and a task with a due date whose name wraps onto two or more lines, when any task list shows it, including shared and archived tasks, then at least 4 px of space separates the last line of the name from the date line.

### REQ-11: Overdue mark
An unticked task past its due date is marked "Overdue".
- Source: 00-answers.md, "Overdue"
- Suggested: a task with a date but no time is overdue from the next day, by the viewer's local date
- Screen: yes
- REQ-11.a: Given an unticked task due today at 09:00, when the time is 09:01, then it shows "Overdue".
- REQ-11.b: Given a ticked task past its date, when the list opens, then it has no "Overdue" mark.
- REQ-11.c: Given a task due today with no time, when it is viewed today, then it has no mark, and tomorrow it has.

### REQ-12: Share a task
The owner shares a task by typing the email of another account. It appears in that person's list at once, showing who shared it.
- Source: 00-answers.md, "A person can share items with other persons"
- Source: 00-answers.md, "Type the email of their account"
- Source: 00-answers.md, "The app says so, and nothing is sent"
- Source: 00-answers.md, "No, it appears at once, showing who shared it"
- Source: 00-answers.md, "Up to 20"
- Source: 00-answers.md, "No, only the owner shares"
- Source: comments/gate-1-1.md, "Give it a wide enough line of its own, and keep it out of the running message text or show it there on its own small line."
- Suggested: people are identified by their email; the owner's plan sets how many people (REQ-40), never more than 20, not counting the owner; only the owner sees who else is on the task
- Suggested: an address too long even for a line of its own wraps after "@" or a dot where possible, and is never cut off
- Screen: yes
- REQ-12.a: Given a confirmed account, when the owner types its email and picks a mode, then the task appears in that list at once with the owner's email.
- REQ-12.b: Given an email with no confirmed account, when the owner shares with it, then the app says so and nothing is sent.
- REQ-12.c: Given a task shared with as many people as the owner's plan allows, when the owner adds another, then it is refused with the limit shown.
- REQ-12.d: Given the owner's own email or one already on the task, when it is entered, then nothing is added and the page says why.
- REQ-12.e: Given a person the task is shared with, when they try to share it, then they can't.
- REQ-12.f: Given a phone 375 px wide, when the owner shares a task with venkatanarasimha.subramanian@example.org, then the people list shows the whole address on one line of its own, and the "Shared with" message either leaves it out or shows it on its own line in small text; in neither place is it split or cut off.

### REQ-13: Sharing modes
For each person, the owner picks "View only", "Update" or "Edit", and can change it later. "View only" sees the task. "Update" can also tick and untick it. "Edit" can also change its wording, due date and reminder time. Only the owner deletes it.
- Source: 00-answers.md, "It depends on the mode in which it is shared, like edit, update, view only"
- Source: 00-answers.md, "Tick or untick it"
- Source: 00-answers.md, "Change its wording; Change its due date and reminder time"
- Source: 00-answers.md, "For each person, and the owner can change it later"
- Suggested: "View only" is selected until the owner picks another mode
- Screen: yes
- REQ-13.a: Given a person on "View only", when they try to tick or change the task, even by a direct request, then nothing changes.
- REQ-13.b: Given a person on "Update", when they tick it, then it is ticked for everyone; they cannot change its wording or dates.
- REQ-13.c: Given a person on "Edit", when they change the wording, due date or reminder time, then everyone on the task sees the change; they cannot delete or share it.
- REQ-13.d: Given a person on "Edit" with the task open, when the owner changes them to "View only", then their next change is refused with a message.

### REQ-14: One tick for everyone
When one person ticks or unticks a shared task, it changes for everyone.
- Source: 00-answers.md, "Yes, for everyone"
- Screen: yes
- REQ-14.a: Given a shared task, when a person on "Update" ticks it, then the owner and the others see it ticked within 2 seconds while online.
- REQ-14.b: Given a task already ticked by someone else, when a second person ticks it at the same moment, then it stays ticked once.

### REQ-15: Tell a person about a share
A person gets a notification and an email when a task is shared with them.
- Source: 00-answers.md, "A notification and an email"
- Suggested: both show the task's wording, the owner's email and the due date if there is one (REQ-6)
- Screen: yes
- REQ-15.a: Given a person who allows notifications, when a task "Buy milk" due 5 Jan 2027 is shared with them, then they get one notification and one email, each showing "Buy milk", that date and the owner's email.
- REQ-15.b: Given a person who has not allowed notifications, when a task is shared with them, then they still get the email.

### REQ-16: End sharing
The owner can remove a person from a task, and a person can remove themselves.
- Source: 00-answers.md, "The owner can remove a person, and a person can remove themselves"
- Suggested: the task leaves that person's list and they get no more reminders for it; no message is sent about it
- Screen: yes
- REQ-16.a: Given a shared task, when the owner removes a person, then it leaves that person's list, and others keep it.
- REQ-16.b: Given a shared task, when a person removes themselves, then it leaves their list only.
- REQ-16.c: Given a removed person who was offline, when their device reconnects with a change to the task, then the change is refused and the task is removed from the device.

### REQ-17: Archived after the owner deletes
When the owner deletes a shared task or their account, everyone on it gets a notification. They still see the task, marked "Archived", and cannot change anything in it.
- Source: 00-answers.md, "Everyone gets a notification"
- Source: 00-answers.md, "The others can still see the task, but in an archived state. They can't change anything"
- Source: 00-answers.md, "a person can remove themselves"
- Suggested: the notice goes as a notification and an email
- Suggested: the notice shows the task's wording, the due date if there is one, and the owner's email, or "Deleted account" when the account was deleted (REQ-6); two archived tasks equal in these look alike
- Suggested: an archived task keeps its wording, tick and due date, gets no "Overdue" mark and no reminders; each person can remove it from their own list
- Suggested: after an account is deleted, its archived tasks show "Deleted account" instead of the email; a task is erased once nobody has it in their list
- Screen: yes
- REQ-17.a: Given a task shared with two people, when the owner deletes it, then it leaves the owner's list, both get a notice showing its wording, due date if any and the owner's email, and both see it marked "Archived".
- REQ-17.b: Given an archived task, when a person who had "Edit" tries to tick or change it, even by a direct request, then nothing changes.
- REQ-17.c: Given an owner with a shared task, when they delete their account, then the others get a notice and see it archived, both showing its wording, due date if any and "Deleted account", not the owner's email.
- REQ-17.d: Given a person offline with a change to a task the owner then deleted, when they reconnect, then the change is refused with a message and the task shows as archived.

### REQ-18: Set a reminder time
A task can have one reminder, at a date and time picked for it. The owner and people on "Edit" set it. It is sent once.
- Source: 00-answers.md, "At one date and time the person picks for that task"
- Source: 00-answers.md, "It is sent once only"
- Source: 00-answers.md, "Change its due date and reminder time"
- Suggested: the reminder can be set with or without a due date, changed or removed; a time in the past is refused; a new future time after sending sends once more
- Screen: yes
- REQ-18.a: Given a task, when the owner sets a reminder for tomorrow at 09:00, then it is sent once at that moment and not again.
- REQ-18.b: Given a time in the past, when it is entered, then it is refused with a message.
- REQ-18.c: Given a reminder not yet sent, when it is removed, then nothing is sent.

### REQ-19: Send the reminder
At the reminder time, the owner and everyone the task is shared with are reminded, each by the ways they switched on: notification, email, SMS and WhatsApp.
- Source: 00-answers.md, "Notifications, email, SMS, WhatsApp"
- Source: 00-answers.md, "Everyone with whom it is shared"
- Suggested: it is sent within 1 minute of the time; if one way fails, the others still go and the failed one is tried again for up to 1 hour, never delivered twice on purpose
- Suggested: each reminder shows the task's wording, the owner's email and the due date if there is one (REQ-6)
- Suggested: you supply the keys of the email, SMS and WhatsApp sending services at setup; they are never printed or logged, never put in the code and never sent to a browser
- Screen: no
- REQ-19.a: Given a task shared with two people, when the reminder time comes, then all three get it within 1 minute by their switched-on ways, each showing its wording, the owner's email and the due date if any.
- REQ-19.b: Given a failing SMS service, when the time comes, then the other ways still arrive, and after the service returns within 1 hour the SMS arrives once.
- REQ-19.c: Given the keys are set and messages have been sent or have failed, when the code, the logs and what the browser receives are looked at, then no key is in any of them.

### REQ-20: No reminder for a finished task
No reminder is sent for a task whose tick or deletion was saved online before the reminder time.
- Source: 00-answers.md, "It is not sent"
- Suggested: a tick, untick or deletion made without internet counts from when it is saved online, so a reminder due before then follows what was last saved
- Suggested: if it is unticked before the reminder time, the reminder is sent; unticking after that time sends nothing
- Screen: no
- REQ-20.a: Given a task ticked online before its reminder time, when the time comes, then nobody gets anything.
- REQ-20.b: Given a task deleted online before its reminder time, when the time comes, then nobody gets anything, including people who see it as archived.
- REQ-20.c: Given a task ticked or deleted on an offline device before its reminder time, when the connection returns only after that time, then the reminder was sent at its time.

### REQ-21: Notifications as alarms
The alarm is a notification with the device's usual sound.
- Source: 00-answers.md, "A notification with the device's usual sound is enough"
- Suggested: the app asks for permission when the person switches notifications on; they arrive on each signed-in device that allows them, also when the app is closed where the device supports it (on an iPhone the app may first need adding to the home screen)
- Suggested: after sign-in, while the person has notifications on, each device with no permission choice yet shows an "Allow notifications" button, and pressing it asks for permission; the button stays until a choice is made
- Screen: yes
- REQ-21.a: Given a device that allows notifications, when a reminder is due, then a notification appears with the device's usual sound, subject to the device's own sound settings.
- REQ-21.b: Given a device that refuses permission, when the person switches notifications on, then the page says they are blocked on this device and how to allow them.
- REQ-21.c: Given a signed-out device, when a reminder is due, then it shows no notification.
- REQ-21.d: Given a new account, when the person first signs in, then an "Allow notifications" button shows, and after they press it and allow, a due reminder appears on that device.
- REQ-21.e: Given a person who allowed notifications on a phone, when they first sign in on a computer, then the computer shows the button too, and after they press it and allow, both devices get the next reminder.

### REQ-22: Choose reminder ways
Each person switches each of the four ways on or off for themselves.
- Source: 00-answers.md, "Each person switches each way on or off for themselves"
- Suggested: at first email and notification are on, SMS and WhatsApp off; SMS and WhatsApp can be switched on only with a confirmed phone number
- Screen: yes
- REQ-22.a: Given email switched off, when a reminder is due, then that person gets no email, and others are not affected.
- REQ-22.b: Given a plan with SMS and WhatsApp reminders and no confirmed phone number, when the person tries to switch SMS or WhatsApp on, then it stays off and the page asks for a number.

### REQ-23: Phone number
A person can add an Indian phone number and confirms it with a code.
- Source: 00-answers.md, "Optional, added by the person and confirmed with a code"
- Source: 00-answers.md, "Indian numbers only"
- Suggested: accepted are 10 digits, or +91 and 10 digits, with or without spaces; it shows as "+91 98765 43210"; it can be changed or removed
- Source: comments/gate-1-1.md, "Counting the 5 per number as well would close this."
- Suggested: the code has 6 digits, is sent by SMS, works for 10 minutes and 5 tries; codes don't count toward the message limits and are never shown in logs
- Suggested: at most 5 codes a day are sent for one account, and at most 5 a day to one phone number, counted across all accounts; a day is midnight to midnight, India time; a refusal says no more codes can be sent today, without saying who asked before
- Suggested: the count for a number is kept until that day ends, not linked to any account, even if an account that asked is deleted; the privacy notice says so
- Screen: yes
- REQ-23.a: Given "98765 43210", when the person enters the right code, then "+91 98765 43210" shows as confirmed.
- REQ-23.b: Given a number starting +44, or with 9 digits, when it is entered, then it is refused with a message and no code is sent.
- REQ-23.c: Given a wrong code 5 times or a code 11 minutes old, when it is entered, then the number stays unconfirmed and a new code is needed.
- REQ-23.d: Given a removed number, when a reminder is due, then no SMS or WhatsApp is sent.
- REQ-23.e: Given "+91 98765 43210" or "+919876543210", when the person enters it, then it is accepted, a code is sent, and it shows as "+91 98765 43210".
- REQ-23.f: Given 5 codes sent today to one number, asked for by two or more accounts and typed with or without +91, when any account asks for another for that number, then none is sent and the page says to try again tomorrow.
- REQ-23.g: Given an account that has had 5 codes today, when it asks for a code for another number, then none is sent and the page says to try again tomorrow.

### REQ-24: Daily SMS and WhatsApp limit
Each person sets how many SMS and how many WhatsApp reminders they may get in a day, up to the highest their plan allows. Before they change it, it is the number the super admin set (REQ-49), which starts at 5 of each. On Free, both are 0 (REQ-40).
- Source: comments/gate-1-3.md, "show this on the plan pages, in the reminder settings and wherever Free limits are named"
- Source: 00-answers.md, "This should be configurable by each logged-in user"
- Source: 00-answers.md, "Yes, the plan sets the highest, and each person chooses up to it"
- Source: 00-answers.md, "5 of each"
- Suggested: where the plan's highest is lower than the person's number, the plan's highest applies and shows; their own number returns when the plan allows it
- Suggested: where the plan's highest is 0, the reminder settings show "0 a day" for that way and say the plan doesn't include it; it can't be switched on, and an earlier choice returns on a plan that includes it
- Suggested: the entry is a whole number, 0 or more, in digits; a day is midnight to midnight, India time; a message over the limit is not sent, then or later, while other ways still go
- Screen: yes
- REQ-24.a: Given the starting number 5 and a person who never changed theirs, on a plan whose highest is 10 of each, when their settings open, then SMS shows 5 and WhatsApp shows 5.
- REQ-24.b: Given a plan whose highest SMS number is 10, when the person enters 11, then it is refused with the highest shown; 10 is saved.
- REQ-24.c: Given -1, 2.5 or "ten", when it is entered, then it is refused and the old number stays.
- REQ-24.d: Given a plan whose highest is 10 of each, and a person's own limit of 2 SMS and 5 WhatsApp, when a third reminder is due that day, then no SMS is sent, the WhatsApp is sent, and after midnight SMS are sent again.
- REQ-24.e: Given a new user on Free with 0 of each, when their reminder settings open, then SMS and WhatsApp each show "0 a day" and that Free doesn't include them, neither can be switched on, and entering 1 is refused.

### REQ-25: Privacy contact
Only the super admin sets the privacy contact's name and email, in the super admin area. Until it is filled in, nobody can sign up.
- Source: 00-answers.md, "Make it configurable in the app"
- Source: 00-answers.md, "Only one owner account, yours"
- Source: 00-answers.md, "Nobody else can sign up until it is filled in"
- Suggested: the contact can be changed but not emptied
- Suggested: sign-up also stays closed until you have filled in the Free plan's two open limits, people per task and number of tasks (REQ-40)
- Screen: yes
- REQ-25.a: Given no contact yet, when someone tries to sign up, then they can't, and the page says sign-up isn't open yet.
- REQ-25.b: Given the super admin saves a name and a valid email, when the privacy notice opens, then it shows them.
- REQ-25.c: Given another account, when it tries to change the contact, even by a direct request, then nothing changes.
- REQ-25.d: Given an empty name or a wrongly formed email, when the super admin saves, then the old contact stays and the page says why.

### REQ-26: Privacy notice
The app shows a privacy notice, as the DPDP law requires, in English and Hindi, with the privacy contact.
- Source: 00-answers.md, "The DPDP law should be followed"
- Source: 00-answers.md, "English and Hindi"
- Source: comments/gate-1-3.md, "the Hindi button in the privacy notice shows empty boxes instead of letters"
- Suggested: the Hindi letters also show on a device that has no Hindi letters of its own
- Suggested: it says what is kept, why, who receives it (including the sending and payment services), that the super admin can read task wording and a history of actions, that payment records stay after an account is deleted, that shared tasks stay visible to others as archived, and how to see, correct, erase, withdraw consent and complain, including to India's Data Protection Board; you approve the text, checked by a lawyer, before launch
- Screen: yes
- REQ-26.a: Given someone not signed in, when they open the notice from the sign-up page, then they can read it in English or Hindi.
- REQ-26.b: Given a signed-in person, when they open the notice, then it shows the current privacy contact.
- REQ-26.c: Given a phone, a laptop and a computer with no Hindi font installed, when the notice opens on each and Hindi is chosen, then the Hindi button and the whole Hindi text show Hindi letters, with no empty boxes.

### REQ-27: Account page
A person sees the data held about them and can change their email. Other requests go to the privacy contact.
- Source: 00-answers.md, "An account page shows it and lets them change their email; other requests go to the contact email"
- Suggested: it shows email, phone number, reminder settings, whom they share tasks with, their plan and their payments (the history of actions is in the file of REQ-53); a new email takes effect after its link is opened (valid 24 hours), and the old email is told
- Source: comments/gate-1-1.md, "In the sharing list and on the account page, a very long email address can still break mid-word on a phone"
- Suggested: the current password is asked before an email change; a wrong one changes nothing and counts toward the 5 wrong tries of REQ-3
- Screen: yes
- REQ-27.a: Given a signed-in person, when they open the page, then it shows that data and the privacy contact, and nobody else's settings.
- REQ-27.b: Given a new, unused email entered with the right current password, when its link is opened, then they sign in with it, and the old email has been told.
- REQ-27.c: Given an email another account uses, when it is entered with the right current password, then the email stays and the person is told it can't be used.
- REQ-27.d: Given a signed-in device, when a new email is entered with a wrong current password, then the email stays, no link is sent and the page says why.
- REQ-27.e: Given a phone 375 px wide and the address venkatanarasimha.subramanian@example.org as the person's own email or as someone they share with, when the account page shows it, then the whole address is on one line of its own, not split or cut off.

### REQ-28: Delete the account
A person can delete their account, which erases all their data at once. Tasks they had shared stay visible to the others as archived (REQ-17). Unused accounts are kept.
- Source: 00-answers.md, "They delete it themselves, erasing all their data at once; unused accounts are kept"
- Source: 00-answers.md, "The others can still see the task, but in an archived state. They can't change anything"
- Suggested: the app asks for the password first and says that shared tasks stay visible to others; the person is told by email that the account is gone
- Source: 00-answers.md, "Use your suggested answers."
- Suggested: monthly renewal stops at once, with no refund of the running month; the record of each payment (email, plan, amount, date, receipt number) is kept as your business record
- Suggested: the renewal is cancelled at the payment service too, and a charge that still arrives for a deleted account is a late charge (REQ-44)
- Screen: yes
- REQ-28.a: Given an account, when the person confirms with their password, then they are signed out on all devices, can't sign in, nothing more is charged, and their email, phone number, settings, history and unshared tasks are erased, leaving only the payment records.
- REQ-28.b: Given a wrong password, when they try to delete, then nothing is erased.
- REQ-28.c: Given a person who has tasks shared with them, when they delete their account, then they are removed from those tasks and the tasks stay for the others.
- REQ-28.d: Given an account with a monthly renewal, when it is deleted, then the payment service shows the renewal as cancelled, and a charge it still reports for that account is listed for you to refund with its email, amount and date, while the account stays deleted.

### REQ-29: Work without internet once open
Internet is needed to open the app. Once open, a person can keep working with their tasks without it.
- Source: 00-answers.md, "Internet is needed to open it; once open, it works without"
- Suggested: without internet, a person can add, tick, edit, date and delete as their rights allow; sharing and account settings need internet; changes are saved when the connection returns
- Suggested: unsent changes are kept on the device, also when the app is closed, and are sent at the next open with internet for the same signed-in person; if their sign-in has ended, REQ-2 applies; a tick or deletion stops a reminder only once saved online (REQ-20)
- Source: comments/gate-1-1.md, "While offline, say it is removed on this device and may still be sent if the connection doesn't return in time."
- Source: comments/gate-1-3.md, "look ready to press, although sharing needs internet"
- Suggested: without internet, "Share" and "Add a person" look switched off, can't be used and have "Needs internet" beside them; the message at the top says "You're offline. Sharing needs internet.", on a phone too; both work again when the connection returns
- Screen: yes
- REQ-29.a: Given an open app with no internet, when a task is added and ticked, then it shows so, and reaches the other devices after the connection returns.
- REQ-29.b: Given an email typed for sharing, when the connection is lost before the person confirms, then the app says internet is needed, nothing is shared then or later by itself, and the typed email stays.
- REQ-29.c: Given a task added without internet, when the app is closed and later opened with internet by the same signed-in person, then the task is there and reaches their other devices.
- REQ-29.d: Given no internet and a reminder not yet due, when the person presses "Remove reminder", then the message says it is removed on this device and may still be sent if the connection doesn't return in time, and does not say that nothing will be sent.
- REQ-29.e: Given internet and a reminder not yet due, when its removal is saved online before the reminder time, then the message says "Reminder removed. Nothing will be sent." and nothing is sent.
- REQ-29.f: Given an own task open on a phone 375 px wide and on a computer, when the connection is lost, then on both "Share" and "Add a person" look switched off with "Needs internet" beside them, pressing them does nothing, and the message at the top says sharing needs internet; when the connection returns, both work again.

### REQ-30: Copies stay in step
Open copies of the list show each other's changes within 2 seconds while online, and deleted tasks never come back.
- Source: 00-answers.md, "Yes, within 2 seconds, and deleted tasks never come back"
- Suggested: a copy takes over newer changes and deletions before it saves; if the same detail of a task was changed elsewhere meanwhile, the saved one stays and the person is told theirs was not saved
- Screen: yes
- REQ-30.a: Given two online devices, when a task is ticked on one, then the other shows it within 2 seconds.
- REQ-30.b: Given an offline device holding a task deleted elsewhere, when it reconnects with a change to it, then the task stays deleted and the change is dropped with a message.
- REQ-30.c: Given an offline device that changed a task's wording, when the wording was meanwhile changed elsewhere, then on reconnect the other wording stays and the person is told.

### REQ-31: Failed save or read
If a change can't be saved or saved tasks can't be read, a message says so, and nothing already saved is erased.
- Source: 00-answers.md, "A message says so, and nothing already saved is erased"
- Screen: yes
- REQ-31.a: Given saving fails while online, when a task is added, then a message says it was not saved and the typed text is not lost.
- REQ-31.b: Given tasks can't be read, when the list opens, then it shows the message and not "No tasks yet", and the saved tasks are unchanged.

### REQ-32: Super admin sign-in
The super admin signs in with email and password on a separate page. There is one super admin account.
- Source: comments/gate-1-1.md, "we need a separate login for product who owns this"
- Source: 00-answers.md, "Email and password only"
- Source: 00-answers.md, "Only one owner account, yours"
- Suggested: the account is set up for the email you give before launch, and you choose its password through an emailed link; it is never printed or logged, never stored in a readable form and never put in the code
- Suggested: the rules of REQ-2, REQ-3 and REQ-4 apply to it; it has no task list, can't be deleted, and its email can't be used for a normal sign-up
- Screen: yes
- REQ-32.a: Given the super admin account, when you sign in on the separate page, then the super admin area opens; after sign-out, going back shows only that sign-in page.
- REQ-32.b: Given a user account or nobody signed in, when any super admin screen or action is requested, even directly, then it is refused and nothing is shown or changed.
- REQ-32.c: Given setup is done and you have signed in, when the code and the logs are looked at, then your password is in neither.

### REQ-33: Totals on the first screen
The super admin's first screen, "Overview", shows registered users, users on each plan, money received this month and users active in the last 7 days, each on a card. Pressing a card opens the page it is about.
- Source: comments/gate-1-3.md, "make the cards clickable so that theygoes to respective menus/pages"
- Source: comments/gate-1-3.md, "which month's money total it lowers"
- Source: 00-answers.md, "Registered users; Users on each plan; Money received this month; Users active in the last 7 days"
- Suggested: registered means confirmed and not deleted; active means signed in or changed a task; money is this calendar month's successful payments in India time, less the refunds made this month, whichever month the refunded payment is from; it can fall below ₹0
- Suggested: "Registered users" opens Users with everyone; "Users on each plan" opens Plans, with the number of users on each; "Money received this month" opens Payments, showing this month's payments and the refunds made this month; "Active in the last 7 days" opens Users, showing only those
- Suggested: any other card on Overview opens the page with the entries it counts; the whole card can be pressed, by mouse, touch or keyboard, and looks as if it can; going back returns to Overview
- Screen: yes
- REQ-33.a: Given 3 confirmed users, 2 on Free and 1 who paid ₹99 this month, 2 of them active in the last 7 days, when the screen opens, then it shows 3, Free 2, the paid plan 1, ₹99 and 2.
- REQ-33.b: Given no users or payments, when the screen opens, then each total shows 0, and each card still opens its page, which says there is nothing to show.
- REQ-33.c: Given the figures of REQ-33.a, when you press each card in turn, on a phone and on a computer, then Users opens with 3 users, Plans with Free 2 and the paid plan 1, Payments with the one ₹99 payment, and Users with the 2 active ones; going back returns to Overview each time.
- REQ-33.d: Given three ₹99 payments this month, when you refund a ₹99 payment of last month today, then money received this month shows ₹198, and its card opens the three payments and that refund.
- REQ-33.e: Given any card on Overview, when you reach it with the keyboard and press Enter, then the same page opens as with a click.

### REQ-34: Look up a user
The super admin sees each user's email, sign-up date, last sign-in, number of tasks, plan and payments.
- Source: comments/gate-1-1.md, "check user payments"
- Source: 00-answers.md, "Email; Sign-up date and last sign-in; Number of tasks; Plan and payments"
- Suggested: users are listed newest first, 50 to a page, and found by email; payments show date, plan, amount, coupon and whether paid, failed or refunded
- Screen: yes
- REQ-34.a: Given a user with 4 tasks who paid ₹99, when you open them, then you see their email, both dates, 4, the plan and the ₹99 payment.
- REQ-34.b: Given an email no account has, when you search for it, then the screen says no user was found.

### REQ-35: Read a user's task wording
The super admin can read the wording of a user's tasks.
- Source: 00-answers.md, "The wording of their tasks"
- Suggested: it shows the tasks the user owns now, to read only
- Screen: yes
- REQ-35.a: Given a user with a task "Buy milk", when you open their tasks, then you see "Buy milk" and no way to change, tick, delete or share it.
- REQ-35.b: Given a user with no tasks, when you open their tasks, then the screen says "No tasks yet".

### REQ-36: History of a user's actions
The super admin sees a history of each action of a user.
- Source: comments/gate-1-1.md, "look for user activities"
- Source: 00-answers.md, "A history of each action"
- Suggested: it lists, with date and time, sign-ins and sign-outs, tasks added, changed, ticked, unticked and deleted, sharing, settings changes, downloads of their data (REQ-53) and plan and payment events, newest first
- Suggested: it holds no task wording or passwords, and is kept until the account is deleted
- Screen: yes
- REQ-36.a: Given a user who signs in, adds a task and ticks it, when you open their history, then the three actions show with their times, the tick at the top.
- REQ-36.b: Given a user who deleted a task, when you open their history, then the deletion shows without the task's wording.

### REQ-37: Block and unblock a user
The super admin can block a user's account and unblock it.
- Source: 00-answers.md, "Block and unblock it"
- Suggested: blocking signs them out at their next contact, refuses sign-in and unsent changes with "This account is blocked", stops their reminders and monthly renewal, and tells them by email; no data is erased, and others keep the shared tasks
- Suggested: the renewal is cancelled at the payment service too, and a charge that still arrives for a blocked account is a late charge (REQ-44)
- Suggested: the app asks "Block this account?" first; unblocking restores sign-in, but renewal is started again only by the user
- Screen: yes
- REQ-37.a: Given a signed-in user, when you block them, then at their next contact only the sign-in page shows and they can't sign in.
- REQ-37.b: Given a blocked user with a paid monthly plan, when the renewal date comes, then nothing is charged.
- REQ-37.c: Given a blocked user, when you unblock them, then they sign in and find their tasks.
- REQ-37.d: Given a user with a monthly renewal, when you block them, then the payment service shows the renewal as cancelled, and a charge it still reports for them is listed for you to refund.

### REQ-38: Give a paid plan free
The super admin can give a user a paid plan without payment.
- Source: 00-answers.md, "Give it a paid plan free"
- Suggested: you pick the plan and an end date; any monthly renewal stops; at the end the user moves to Free; you can end it earlier, and the user is told by email at the start and end
- Screen: yes
- REQ-38.a: Given a user on Free, when you give them a paid plan until 31 Jan, then its limits apply at once and no money is counted.
- REQ-38.b: Given an end date in the past, when you save, then it is refused and the plan stays.

### REQ-39: Delete a user's account
The super admin can delete a user's account.
- Source: 00-answers.md, "Delete it"
- Suggested: the app asks you to type the user's email first and says it can't be undone; it then does what REQ-28 does, including the notices and archived tasks
- Screen: yes
- REQ-39.a: Given a user with a shared task, when you type their email and confirm, then they can't sign in, others see the task "Archived", and nothing more is charged.
- REQ-39.b: Given a wrongly typed email, when you confirm, then nothing is erased.

### REQ-40: Plans and their limits
The super admin decides the plans: their prices and, for each, the SMS and WhatsApp reminders a day, the people one task can be shared with and the number of tasks a person can have. The Free plan has 0 SMS and 0 WhatsApp reminders a day. Prices include GST.
- Source: comments/gate-1-3.md, "Set the Free plan to 0 SMS and 0 WhatsApp reminders a day in the sample plans"
- Source: comments/gate-1-3.md, "None on Free"
- Source: comments/gate-1-3.md, "GST is inside the price"
- Suggested: the 0 and 0 are set from the start, in the sample plans too, and you can change them later like any other limit
- Suggested: the plan pages say "including GST" at each paid price
- Source: 00-answers.md, "Admin will decide it"
- Source: 00-answers.md, "SMS and WhatsApp reminders a day; People one task can be shared with; Number of tasks a person can have"
- Source: 00-answers.md, "Indian rupees only"
- Suggested: there is one Free plan, and you add paid plans with a name and a monthly price; SMS and WhatsApp are set separately; people are 0 to 20; tasks are a number or "no limit"
- Suggested: a plan can be withdrawn from sale but not deleted; people already on it keep it until they cancel
- Suggested: no two plans have the same name, withdrawn plans and "Free" included, whatever the letter case or spaces at the start and end
- Suggested: a price is in whole rupees, typed in digits only, such as 99 or 1000; it shows as "₹99", but entries with "₹", a comma or a decimal point are refused
- Screen: yes
- REQ-40.a: Given you add "Pro" at ₹99 with limits, when a user opens the plans, then Pro shows with that price and those limits.
- REQ-40.b: Given an empty name, a price of 0 or less, or 21 people, when you save a paid plan, then it is refused and the page says why.
- REQ-40.c: Given a withdrawn plan, when a new buyer opens the plans, then it is not offered, and those on it keep it.
- REQ-40.d: Given a withdrawn plan "Pro", when you save a new plan named "Pro" or " pro ", then it is refused because the name is taken.
- REQ-40.e: Given a new paid plan, when you enter the price 99, then it is saved and shows "₹99"; when you enter 99.50, ₹99 or 1,000, then it is refused with a message.
- REQ-40.f: Given the plans as first set up, with SMS and WhatsApp offered, when a user opens the plans and you open your Plans page, then both show Free with "0 SMS and 0 WhatsApp reminders a day".
- REQ-40.g: Given a paid plan at ₹99, when a user buys it without a coupon, then the page says "₹99 including GST" and exactly ₹99 is charged.

### REQ-41: Plan limits apply
Each user is held to the limits of their plan. A new user is on Free.
- Source: comments/gate-1-1.md, "those config is used by user"
- Source: 00-answers.md, "The person moves to Free at once, and nothing is deleted"
- Suggested: the task limit counts tasks the user owns, ticked ones too, not tasks shared with them
- Suggested: a user over a limit keeps all tasks and shares, but can't add more until under it; a task added without internet beyond the limit is not saved on reconnect, the user is told and the text is kept
- Screen: yes
- REQ-41.a: Given a limit of 50 tasks and 50 owned, when the user adds one, then it is refused with the limit shown and the text stays.
- REQ-41.b: Given 80 tasks on a paid plan, when the user moves to a Free limit of 50, then all 80 remain and no new one can be added.
- REQ-41.c: Given a user on Free with 0 SMS and 0 WhatsApp, a confirmed phone number, and notification and email switched on, when a reminder is due, then the notification and the email are sent, and no SMS or WhatsApp.

### REQ-42: Buy a paid plan
A user pays for a paid plan online in the app, through a payment service.
- Source: 00-answers.md, "Online in the app, through a payment service that you open an account with"
- Source: 00-answers.md, "Indian rupees only"
- Suggested: the plan starts when the service confirms payment; a second press never charges twice; moving to another paid plan charges its full price at once and ends the old one without refund
- Suggested: you supply the payment service's keys; they are never printed or logged, never put in the code and never sent to a browser, except a key the service marks as public
- Suggested: a payment report changes a plan only after the app has verified that it comes from the payment service and is for that user and that amount
- Suggested: an account has at most one unfinished payment and at most one running renewal; while a payment is unconfirmed another purchase is refused, as is buying the plan that is already renewing; a new plan's renewal replaces the old one, which is cancelled at the payment service
- Suggested: a payment still unconfirmed after 15 minutes is cancelled at the payment service, and the user can then try again
- Screen: yes
- REQ-42.a: Given a user on Free, when a ₹99 payment succeeds, then the paid plan's limits apply.
- REQ-42.b: Given a payment that fails or is left unfinished, when the user returns, then they are still on their old plan and the page says it was not paid.
- REQ-42.c: Given a paid payment whose user lost the connection, when the service confirms it, then the plan starts and there is one charge.
- REQ-42.d: Given payments were made and failed, when the code, the logs and what the browser receives are looked at, then no secret key is in them.
- REQ-42.e: Given a user on Free, when a forged message reports a payment for them, or a report names another amount than the price asked, then their plan stays Free and no payment is recorded as paid.
- REQ-42.f: Given a user on Free signed in on a phone and a computer, when they buy a plan on both at once, then only one payment opens, the other device says a payment is already waiting, and there is one charge and one renewal at most.
- REQ-42.g: Given a payment unconfirmed for 5 minutes, when the user tries to buy again, then it is refused with that message; after 15 minutes they can.

### REQ-43: Monthly renewal and cancelling
A paid plan renews monthly until the user cancels.
- Source: 00-answers.md, "Yes, monthly until the person cancels"
- Suggested: a cancelled plan runs to the end of the paid month, then the user moves to Free
- Suggested: a month got at ₹0 with a coupon doesn't renew (REQ-48)
- Screen: yes
- REQ-43.a: Given a paid month ending, when the renewal payment succeeds, then the plan runs another month.
- REQ-43.b: Given a user who cancels on day 10, when the paid month ends, then nothing is charged and they are on Free; until then they keep the plan.
- REQ-43.c: Given a user who tried to buy from two devices at once and paid, when the paid month ends, then they are charged once for the next month.

### REQ-44: A missed payment
When a paid month ends without a new payment, the user moves to Free at once and nothing is deleted.
- Source: 00-answers.md, "The person moves to Free at once, and nothing is deleted"
- Suggested: the user is told by email, and the renewal ends; they buy the plan again to return
- Suggested: whenever a renewal ends, for any reason, the app cancels it at the payment service, and keeps trying until the service confirms
- Suggested: a late charge (taken after its renewal ended or its payment was cancelled, or for a blocked or deleted account) gives no plan; your area lists it as "To refund" with the email, amount and date until the refund is reported; that refund changes no plan or renewal
- Screen: yes
- REQ-44.a: Given a failed renewal, when the paid month ends, then the user is on Free, gets an email, and all tasks remain.
- REQ-44.b: Given such a user, when a later reminder is due, then the Free limits apply to it: with 0 SMS and 0 WhatsApp, neither is sent, even if both were switched on before.
- REQ-44.c: Given such a user, when you look at the payment service, then the renewal is cancelled there; if it still reports a charge, they stay on Free and your area lists the charge as "To refund".

### REQ-45: Refunds
You refund in the payment service's own site. The app then shows the payment as refunded and, if it paid for the plan month that is running now, moves the user to Free.
- Source: 00-answers.md, "In the payment service's own site; the app then shows the payment as refunded and moves the person to Free"
- Source: comments/gate-1-3.md, "whether it moves a user who has paid for the current month to Free"
- Suggested: a full refund of the payment for the running plan month also stops renewal; a part refund only lowers the money total and leaves the plan (a late charge: REQ-44)
- Suggested: a refund of any earlier payment changes neither the plan nor the renewal
- Suggested: every refund lowers the money total of the month in which it is made, not of the month in which the payment was made (REQ-33)
- Suggested: a refund report changes a payment or a plan only after the app has verified that it comes from the payment service and is for that user's payment and that amount
- Screen: yes
- REQ-45.a: Given a paid user, when you refund the whole payment for their running month in the service, then within 5 minutes it shows "Refunded", they are on Free and nothing more is charged.
- REQ-45.b: Given the same refund reported twice, when the app receives it, then it is counted once.
- REQ-45.c: Given a paid user, when a forged message reports a refund of their payment, then the payment, their plan, their renewal and the money total stay as they were.
- REQ-45.d: Given a user who paid ₹99 last month and ₹99 for the month running now, when you refund last month's payment in full, then within 5 minutes that payment shows "Refunded", they keep the plan and its renewal, and this month's money total is ₹99 lower.

### REQ-46: Receipt
A user gets 1 receipt by email for each payment, with no more than 6 details.
- Source: 00-answers.md, "A simple receipt by email"
- Suggested: the 6 details are your product's name, the date, plan, amount, receipt number and, only if one was used, the coupon; it is not a GST invoice
- Screen: no
- REQ-46.a: Given a successful first payment or renewal with a coupon, when it is confirmed, then 1 receipt with those 6 details is sent; without a coupon, it has the other 5.
- REQ-46.b: Given a failed payment, when it is reported, then no receipt is sent.

### REQ-47: Create coupons
The super admin creates coupons that give a percentage off one payment, a fixed amount off one payment, or free days on a paid plan. For each coupon you either set an end date and total uses, with one use per person, or no limits until you switch it off.
- Source: comments/gate-1-1.md, "creates coupon"
- Source: 00-answers.md, "A percentage off one payment; A fixed amount off one payment; Free days on a paid plan"
- Source: 00-answers.md, "option to configure both the above options"
- Suggested: the two options are an end date and total uses, with one use per person, or no limits until you switch the coupon off
- Suggested: each code is unique, whatever the letter case; percentages are whole numbers 1 to 100; amounts and days are whole numbers above 0; a free-days coupon names its plan; any coupon can be switched off
- Screen: yes
- REQ-47.a: Given you save a 20% coupon with an end date and 100 uses, when a user applies it to ₹100, then they pay ₹80 once and the next month is ₹100.
- REQ-47.b: Given an existing code, 101 percent or 0 days, when you save, then it is refused with a message.

### REQ-48: Use a coupon
A user enters a coupon code to get what it gives.
- Source: comments/gate-1-1.md, "creates coupon"
- Suggested: one coupon per payment; a price never goes below ₹0; free days need no payment, work only for a user on Free, and end on Free
- Suggested: a discounted price is rounded down to a whole rupee
- Suggested: a coupon that brings the price to ₹0 works only for a user on Free; no payment details are taken, the plan lasts one month and ends on Free with no renewal, and the page says this before the person confirms
- Screen: yes
- REQ-48.a: Given a ₹50-off coupon, when a user buys a ₹99 plan, then the page shows ₹49 before they pay, and ₹49 is charged.
- REQ-48.b: Given a coupon that is ended, used up, switched off, unknown, or already used by this person where it has limits, when it is entered, then it is refused with a message and the price stays.
- REQ-48.c: Given one use left, when two users apply it at once, then only one gets it; a failed payment uses up nothing.
- REQ-48.d: Given a 7-day coupon, when a user on Free applies it, then they have that plan for 7 days, then Free, with nothing charged.
- REQ-48.e: Given a 15% coupon, when a user buys a ₹99 plan, then the page shows ₹84 before they pay, and ₹84 is charged.
- REQ-48.f: Given a 100% coupon, when a user on Free applies it to a ₹99 plan, then before they confirm the page says "₹0 for one month, then Free, no renewal"; after they confirm, no payment details are asked, and one month later they are on Free with nothing charged.

### REQ-49: Settings for reminders
The super admin chooses which reminder ways are offered and the daily SMS and WhatsApp number a person starts with.
- Source: 00-answers.md, "Which reminder ways are offered; Daily SMS and WhatsApp number before a person changes it"
- Source: comments/gate-1-1.md, "configure the product, and those config is used by user"
- Suggested: all four ways start as offered; a way not offered is hidden from users and sends no reminders, and their choice returns when it is offered again; account and sharing emails still go
- Screen: yes
- REQ-49.a: Given SMS switched off by you, when a reminder is due, then no SMS is sent and users see no SMS switch; other ways still go.
- REQ-49.b: Given a plan whose highest is 10 of each and you change the starting number to 3, when a person who never changed theirs opens settings, then it shows 3; a person who chose 8 still has 8, within their plan.

### REQ-50: Changes to a plan and earlier payments
When you change a plan's price or limits, people who already paid keep what they bought until it ends.
- Source: 00-answers.md, "They keep what they bought until it ends"
- Source: 00-answers.md, "Use your suggested answers."
- Suggested: a monthly renewal keeps its old price and limits until the user cancels or it ends; new buyers get the new ones; a change to Free applies to everyone at once
- Screen: no
- REQ-50.a: Given a user paying ₹99, when you change the price to ₹149, then their renewals stay ₹99 and a new buyer pays ₹149.
- REQ-50.b: Given a user who cancelled and whose month ended, when they buy again, then the current price and limits apply.

### REQ-51: Send a notice to all users
The super admin can send a notice to all users.
- Source: 00-answers.md, "Send a notice to all users"
- Suggested: it has up to 500 characters, goes by email and shows in the app until the user closes it; you confirm before it is sent
- Screen: yes
- REQ-51.a: Given 3 users, when you write a notice and confirm, then each gets one email and sees it in the app.
- REQ-51.b: Given an empty notice or 501 characters, when you send, then nothing is sent and the page says why.
- REQ-51.c: Given you press send twice, when it goes out, then each user gets it once.

### REQ-52: See messages that failed to send
The super admin sees the messages that failed to send.
- Source: 00-answers.md, "See messages that failed to send"
- Suggested: each shows the time, the user's email, the way, the kind of message and the reason, with no links, codes or keys, newest first, for 30 days
- Screen: yes
- REQ-52.a: Given an SMS that failed after all tries, when you open the list, then it shows with its time, user and reason.
- REQ-52.b: Given no failures, when you open the list, then it says there are none.

### REQ-53: Download my data
A person can download a copy of their data with the button "Download my data" on the page "Your data" in their profile. The app asks for the password first. Other requests go to the privacy contact.
- Source: comments/gate-1-3.md, "It asks for the password and gives a file with the person's profile, own tasks, sharing, settings, plan, payments and history."
- Source: comments/gate-1-3.md, "Other requests still go to the privacy contact."
- Source: comments/gate-1-3.md, "A download button in the profile"
- Suggested: "Your data" is the page that shows the data of REQ-27; the file is one file that opens on a phone and a computer without a special program
- Suggested: own tasks come with wording, tick, due date and reminder; sharing lists the emails and modes on own tasks, and for tasks shared with the person only the owner's email and the mode, not the wording
- Suggested: the file never holds a password, link, code or key, or another person's settings, payments or history
- Suggested: a wrong password gives no file and counts toward the 5 wrong tries of REQ-3; during that wait the right one is refused too
- Suggested: it needs internet and holds what is saved online at that moment
- Screen: yes
- REQ-53.a: Given a person with an own task "Buy milk" shared with one person on "Edit" and one ₹99 payment, when they press the button and enter the right password, then the file holds their profile, "Buy milk", that person's email with "Edit", their settings, plan, the ₹99 payment and their history.
- REQ-53.b: Given a wrong password, when it is entered, then no file is given and the page says why; after 5 in a row, the right one is refused for 15 minutes.
- REQ-53.c: Given a task "Call bank" that another owner shared with the person, when the file is opened, then it shows that owner's email and the mode, but not "Call bank", and no password, link, code or key.
- REQ-53.d: Given a new account with no tasks or payments, when its file is opened, then those parts say there are none.
- REQ-53.e: Given someone not signed in or another user, when they request a person's file, even directly, then it is refused.
- REQ-53.f: Given no internet, when the person presses the button, then no file is given and the page says internet is needed.

## Must stay the same
- Nothing: this is a new app. The existing "Todo list" app is not changed.

## Out of scope
- Changes to the existing "Todo list" app: a new app was chosen.
- More than one super admin, and a code by email at your sign-in.
- Changing, ticking, deleting or sharing a user's tasks from your area.
- A refund button in the app, GST invoices and US dollars.
- A ringing alarm, or an installed phone app.
- Phone numbers outside India.
- Sign-in with Google or by phone number.
- Passing a shared task on by anyone but the owner.
- Repeated or snoozed reminders, repeating tasks, priority levels and several lists.
- Europe's GDPR.
- A tool in the app for reporting a data breach: if one happens, you must tell the affected people and the Data Protection Board yourself. A lawyer should confirm this and your other DPDP duties.

## Later
- A code by email, besides the password, for your sign-in, since your account can read users' tasks.

## Changes
- REQ-5: removed the source line "Each has their own private list", which was my suggestion and not your words. It now quotes your reply about sharing. No "Suggested" line was needed, because the requirement and its other source already say who sees which tasks.
- REQ-21, REQ-22: each device with no permission choice now offers an "Allow notifications" button after sign-in (REQ-21, checks d and e). REQ-22's default stays.
- REQ-29: unsent changes are now kept when the app closes and sent at the next open for the same person (check c).
- REQ-2, REQ-4, REQ-29: added what a device does when its sign-in ends: only the sign-in page, and unsent changes wait for the same person (REQ-2.e, 2.f, 4.d).
- REQ-20, REQ-29: the reminder rule now counts from when the change is saved online (REQ-20.c).
- REQ-27: an email change now asks for the current password (check d).
- REQ-6, REQ-15, REQ-17, REQ-19: named the fields that tell tasks apart, said when two look alike, and put them in the checks.
- REQ-1, REQ-4, REQ-19, REQ-25: added how passwords, links and service keys are handled, and that you supply the keys.
- REQ-23: added a check that enters the number as the app shows it (check e).
- Your point 1 and 4: a long email address now has its own line in the people list, on the account page and in or beside the "Shared with" message (REQ-12.f, REQ-27.e). This is written as a check; it has not been tried on a screen.
- Your point 2: offline, "Remove reminder" now says the reminder may still be sent (REQ-29.d, 29.e).
- Your point 3: the 5 codes a day are now counted for each phone number as well as for each account (REQ-23.f, 23.g).
- Your point 5: added space between a wrapped task name and its date line (REQ-10.d).
- Your point 6: now in, from your answers. Added REQ-32 to REQ-52 (your sign-in, totals, users, plans, payments, coupons, settings, notices, failed messages).
- Your point 6: brought in line the goal, users, targets, assumptions, out of scope, later, and REQ-5, 12, 24, 25, 26, 27, 28. You can now read task wording, the plan sets the highest message and sharing numbers, and your account is no longer made by the normal sign-up (check REQ-25.e is replaced by REQ-32.c).
- Your last two answers ("Use your suggested answers."): payment records stay after an account is deleted (REQ-28), and a monthly payer keeps the old price until they cancel (REQ-50). Both rules were already written; your reply is now named as a source.
- REQ-47: removed two source lines that quoted my choices as your words. Your reply "option to configure both the above options" stays, and the two options are on a "Suggested" line.
- Targets, personal data: corrected the list of what you can see, to match REQ-34 to REQ-36.
- REQ-46: replaced "simple" with a number: 1 receipt for each payment, with no more than 6 details, the coupon only if one was used (check a). The quoted source keeps its wording.
- REQ-42, REQ-45: a payment or refund report now has to be verified as from the payment service, for the right user and amount (REQ-42.e, 45.c).
- REQ-42, REQ-43: at most one unfinished payment and one running renewal per account; an unconfirmed payment is cancelled after 15 minutes (REQ-42.f, 42.g, 43.c).
- REQ-44, REQ-28, REQ-37: an ended renewal is cancelled at the payment service, and a late charge is listed for you to refund (REQ-44.c, 28.d, 37.d). REQ-45 now points to this.
- REQ-40, REQ-47, REQ-48: prices are whole rupees in digits and a discounted price is rounded down (REQ-40.e, 48.e). The rules are on REQ-40 and REQ-48; REQ-47 already takes whole numbers only.
- REQ-48, REQ-43: a ₹0 price takes no payment details, gives one month, then Free, shown before confirming; only for a user on Free (REQ-48.f).
- REQ-40, REQ-33, REQ-34: plan names are unique, withdrawn plans included (REQ-40.d).
- Third comment, point 1: Free has 0 SMS and 0 WhatsApp reminders a day, shown on the plan pages and in the reminder settings (REQ-24.e, 40.f, 41.c, 44.b). REQ-22.b, 24.a, 24.d and 49.b now name a plan that includes these messages. REQ-25 now waits only for Free's two other limits.
- Third comment, point 2: added REQ-53, "Download my data". REQ-27 now points to it for the history, and REQ-36 lists downloads.
- Third comment, point 3: a refund lowers the total of the month in which it is made. Only a full refund of the running month's payment moves the user to Free (REQ-33.d, 45.a, 45.d). You wrote "Keep this rule", but my files don't hold the text of the rule you were shown, so please compare it with the "Suggested" lines of REQ-45.
- Third comment, point 4: added a check that the Hindi button and text show Hindi letters on a phone, a laptop and a computer without a Hindi font (REQ-26.c). I have not looked at it on a device; that still has to be done.
- Third comment, point 5: without internet, "Share" and "Add a person" look switched off, and the message at the top says sharing needs internet, on a phone too (REQ-29.b, 29.f).
- Third comment, point 6: every card on Overview opens its page (REQ-33.b, 33.c, 33.e).
- Third comment, decided: prices include GST (REQ-40.g).
- Not changed: the second comment, sent to the Prototype Builder, also asks for changes to these requirements. Apart from the refund rule, they were not among the points I was asked to correct, so these are still missing here: ringing while the app is open, at most 1 hour down, GDPR, a GST invoice, a plan switch at the end of the month, what is left after an account is deleted, hiding ways that are not offered, and the new screen standard.
