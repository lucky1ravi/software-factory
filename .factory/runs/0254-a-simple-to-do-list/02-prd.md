# A simple to-do list

## Goal
About 100 people each keep track of what they have to do, on several devices. They add, tick off and delete tasks, set due dates and reminders, and can share tasks with each other.

## Users
- Person with an account: keeps their own tasks, and sets their own reminder ways, phone number and daily message limits.
- Task owner: the person who added a task. Only they can share or delete it.
- Person a task is shared with: can view it, update it or edit it, as the owner chose.
- App owner (you): one account that also sets the privacy contact. It sees no one else's tasks.

## Targets
| Topic | Target | How it is measured | From |
| --- | --- | --- | --- |
| Users | 100 people | Load test with 100 accounts | 00-answers.md, "100 people" |
| Busiest hour | 100 people at the same time, in the morning | Load test with 100 people signed in at once | Assumed |
| Growth | 200 people with 1,000 tasks each within two years | Load test with that amount of data | Assumed |
| Speed | The app opens within 2 seconds; adding, ticking or deleting shows within 1 second | Timed on a phone and on a computer, with the growth data loaded | Assumed |
| Downtime | Unavailable for at most 1 day at a time | The record of outages is looked at | Assumed |
| Personal data | Email, password, optional phone number, task text, dates and sharing; nothing sensitive expected | The list of what is stored is looked at | Assumed |
| Kept for | Tasks until deleted; unused accounts are kept | An old task and an unused account are still there; deleted data is gone | Assumed |
| Laws | India's DPDP law, for users in any country | A lawyer looks at the privacy notice and the handling of data | 00-answers.md, "In any country. The DPDP law should be followed" |
| Devices and browsers | Current Chrome, Safari, Edge and Firefox, on phones and computers | Each check is tried in each browser, on a phone and a computer | Assumed |

## Assumptions
- Busiest hour: all 100 people may use the app at the same time, in the morning.
- Growth: up to 200 people with 1,000 tasks each in two years.
- Speed: the app opens within 2 seconds, and a change shows within 1 second.
- Downtime: being unavailable for up to 1 day is acceptable.
- Personal data: tasks hold only the text people type, and nothing sensitive is expected.
- Kept for: a task is kept until it is deleted, and an unused account is kept.
- Devices and browsers: current Chrome, Safari, Edge and Firefox, on phones and computers.
- The app's screens are in English. Only the privacy notice is also in Hindi.
- Only India's DPDP law is followed, not Europe's GDPR, although people may be in any country.
- You open and pay for the SMS and WhatsApp sending services before launch.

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
A signed-in person sees their own tasks and those shared with them, newest at the top. Nobody sees a task that isn't theirs or shared with them.
- Source: 00-answers.md, "A person can share items with other persons"
- Source: 00-answers.md, "Newest at the top"
- Source: 00-answers.md, "No tasks yet"
- Source: 00-answers.md, "No admin screen, and nobody sees another person's tasks in the app"
- Suggested: a shared task is placed by the date it was added, like any other
- Screen: yes
- REQ-5.a: Given tasks A added before B, when the list opens, then B is above A.
- REQ-5.b: Given no tasks, when the list opens, then it says "No tasks yet".
- REQ-5.c: Given a task not shared with a person, when that person or the app owner tries to open it by any address or request, then nothing of it is shown.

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
- Suggested: people are identified by their email; the 20 do not include the owner; only the owner sees who else is on the task
- Suggested: an address too long even for a line of its own wraps after "@" or a dot where possible, and is never cut off
- Screen: yes
- REQ-12.a: Given a confirmed account, when the owner types its email and picks a mode, then the task appears in that list at once with the owner's email.
- REQ-12.b: Given an email with no confirmed account, when the owner shares with it, then the app says so and nothing is sent.
- REQ-12.c: Given a task shared with 20 people, when the owner adds another, then it is refused with the limit shown.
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
- REQ-22.b: Given no confirmed phone number, when the person tries to switch SMS or WhatsApp on, then it stays off and the page asks for a number.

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
Each person sets how many SMS and how many WhatsApp reminders they may get in a day. There is no highest number. Before they change it, it is 5 of each.
- Source: 00-answers.md, "This should be configurable by each logged-in user"
- Source: 00-answers.md, "There is no limit"
- Source: 00-answers.md, "5 of each"
- Suggested: the entry is a whole number, 0 or more, in digits; a day is midnight to midnight, India time; a message over the limit is not sent, then or later, while other ways still go
- Screen: yes
- REQ-24.a: Given a new account, when the settings open, then SMS shows 5 and WhatsApp shows 5.
- REQ-24.b: Given a person, when they enter 500 for SMS, then it is saved.
- REQ-24.c: Given -1, 2.5 or "ten", when it is entered, then it is refused and the old number stays.
- REQ-24.d: Given an SMS limit of 2 and WhatsApp of 5, when a third reminder is due that day, then no SMS is sent, the WhatsApp is sent, and after midnight SMS are sent again.

### REQ-25: Privacy contact
Only the app owner's account sets the privacy contact's name and email in the app. Until it is filled in, nobody else can sign up.
- Source: 00-answers.md, "Make it configurable in the app"
- Source: 00-answers.md, "Only one owner account, yours, which still sees no one else's tasks"
- Source: 00-answers.md, "Nobody else can sign up until it is filled in"
- Suggested: the owner account is the one whose email you give before launch, made by the normal sign-up with your own password; it can't be deleted in the app, and the contact can be changed but not emptied
- Suggested: your password for this account is typed only by you; it is never printed or logged, never stored in a readable form and never put in the code
- Screen: yes
- REQ-25.a: Given no contact yet, when someone other than the owner tries to sign up, then they can't, and the page says sign-up isn't open yet.
- REQ-25.b: Given the owner saves a name and a valid email, when the privacy notice opens, then it shows them.
- REQ-25.c: Given another account, when it tries to change the contact, even by a direct request, then nothing changes.
- REQ-25.d: Given an empty name or a wrongly formed email, when the owner saves, then the old contact stays and the page says why.
- REQ-25.e: Given the owner account has been made and used, when the code and the logs are looked at, then its password is in neither.

### REQ-26: Privacy notice
The app shows a privacy notice, as the DPDP law requires, in English and Hindi, with the privacy contact.
- Source: 00-answers.md, "The DPDP law should be followed"
- Source: 00-answers.md, "English and Hindi"
- Suggested: it says what is kept, why, who receives it (including the sending services), that shared tasks stay visible to others as archived, and how to see, correct, erase, withdraw consent and complain, including to India's Data Protection Board; you approve the text, checked by a lawyer, before launch
- Screen: yes
- REQ-26.a: Given someone not signed in, when they open the notice from the sign-up page, then they can read it in English or Hindi.
- REQ-26.b: Given a signed-in person, when they open the notice, then it shows the current privacy contact.

### REQ-27: Account page
A person sees the data held about them and can change their email. Other requests go to the privacy contact.
- Source: 00-answers.md, "An account page shows it and lets them change their email; other requests go to the contact email"
- Suggested: it shows email, phone number, reminder settings and whom they share tasks with; a new email takes effect after its link is opened (valid 24 hours), and the old email is told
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
- Screen: yes
- REQ-28.a: Given an account, when the person confirms with their password, then they are signed out on all devices, can't sign in, and their email, phone number, settings and unshared tasks are erased.
- REQ-28.b: Given a wrong password, when they try to delete, then nothing is erased.
- REQ-28.c: Given a person who has tasks shared with them, when they delete their account, then they are removed from those tasks and the tasks stay for the others.

### REQ-29: Work without internet once open
Internet is needed to open the app. Once open, a person can keep working with their tasks without it.
- Source: 00-answers.md, "Internet is needed to open it; once open, it works without"
- Suggested: without internet, a person can add, tick, edit, date and delete as their rights allow; sharing and account settings need internet; changes are saved when the connection returns
- Suggested: unsent changes are kept on the device, also when the app is closed, and are sent at the next open with internet for the same signed-in person; if their sign-in has ended, REQ-2 applies; a tick or deletion stops a reminder only once saved online (REQ-20)
- Source: comments/gate-1-1.md, "While offline, say it is removed on this device and may still be sent if the connection doesn't return in time."
- Screen: yes
- REQ-29.a: Given an open app with no internet, when a task is added and ticked, then it shows so, and reaches the other devices after the connection returns.
- REQ-29.b: Given no internet, when the person tries to share a task, then the app says internet is needed and nothing changes.
- REQ-29.c: Given a task added without internet, when the app is closed and later opened with internet by the same signed-in person, then the task is there and reaches their other devices.
- REQ-29.d: Given no internet and a reminder not yet due, when the person presses "Remove reminder", then the message says it is removed on this device and may still be sent if the connection doesn't return in time, and does not say that nothing will be sent.
- REQ-29.e: Given internet and a reminder not yet due, when its removal is saved online before the reminder time, then the message says "Reminder removed. Nothing will be sent." and nothing is sent.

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

## Must stay the same
- Nothing: this is a new app. The existing "Todo list" app is not changed.

## Out of scope
- Changes to the existing "Todo list" app: a new app was chosen.
- Not written yet, and not left out: the super admin's sign-in and area (plans, payments, coupons, people and settings). It waits for your answers to the questions in 02-brief.md.
- A ringing alarm, or an installed phone app.
- Phone numbers outside India.
- Sign-in with Google or by phone number.
- Passing a shared task on by anyone but the owner.
- Repeated or snoozed reminders, repeating tasks, priority levels and several lists.
- Europe's GDPR.
- A tool in the app for reporting a data breach: if one happens, you must tell the affected people and the Data Protection Board yourself. A lawyer should confirm this and your other DPDP duties.

## Later
- A highest daily message number set by you, if the bill grows.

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
- Your point 6: not in the requirements yet. Plans, prices, payments, coupons and what you may see about people need your answers first. The goal, users, targets and the other requirements will be brought in line then.
