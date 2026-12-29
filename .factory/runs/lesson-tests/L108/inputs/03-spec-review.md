# Review of the requirements

## Issues

### 1. Blocker: Notification permission may never be asked for
- About: REQ-21, REQ-22
- Line: 02-prd.md, "at first email and notification are on, SMS and WhatsApp off"
- Line: 02-prd.md, "the app asks for permission when the person switches notifications on"
- Problem: Notifications are on from the start, so a new person never switches them on, is never asked for permission and gets no alarm. A second device is never asked either, because the setting is already on.
- Fix: On a "Suggested" line, say that each device without a permission choice offers to allow notifications after sign-in, from a button the person presses, and add a check for a new account and for a second device.

### 2. Should fix: Changes made without internet are lost when the app closes
- About: REQ-29
- Line: 02-prd.md, "changes are saved when the connection returns, while the app is still open"
- Problem: A phone or a person can close the page before the connection returns, and nothing says that the tasks added or ticked are then gone, or warns about it.
- Fix: On a "Suggested" line, keep unsent changes on the device and send them at the next open with internet by the same signed-in person (or, at the least, show that they are not saved yet and warn before closing), with a check for closing while offline.

### 3. Should fix: A sign-in that ends while the app is open or has unsent changes (L17)
- About: REQ-2, REQ-4, REQ-29
- Line: 02-prd.md, "A device stays signed in for 30 days, or until they sign out."
- Line: 02-prd.md, "a reset signs out all devices"
- Problem: Only opening the app after 31 days is covered. Nothing says what an open or offline device shows when the 30 days pass or a password reset signs it out, or what happens to its unsent changes.
- Fix: On a "Suggested" line, say that at its next contact such a device shows only the sign-in page, and that unsent changes are sent after the same person signs in again and are never sent for another account, with a check.

### 4. Should fix: A tick made without internet does not stop the reminder (L17)
- About: REQ-20, REQ-29
- Line: 02-prd.md, "No reminder is sent for a task ticked or deleted before the reminder time."
- Problem: A task ticked or deleted on an offline device is not yet known to the service that sends reminders, so this promise cannot be kept and a tester cannot tell whether a sent reminder is a fault.
- Fix: On a "Suggested" line, say that the rule counts from when the tick or deletion is saved online, so a reminder due before then is still sent, and add that case as a check.

### 5. Should fix: The email can be changed without the password
- About: REQ-27
- Line: 02-prd.md, "a new email takes effect after its link is opened (valid 24 hours), and the old email is told"
- Problem: Anyone who holds a signed-in device can move the account to their own email and then reset the password, which locks the person out for good.
- Fix: On a "Suggested" line, ask for the current password before an email change, as account deletion does, with a check for a wrong password.

### 6. Should fix: Tasks with the same words look alike in messages (L89)
- About: REQ-6, REQ-15, REQ-17, REQ-19
- Line: 02-prd.md, "they get one notification and one email naming the task and the owner"
- Problem: Two tasks may have the same words, and nothing says which fields the share, archive and reminder messages and the lists show to tell them apart, or that some will still look alike.
- Fix: On a "Suggested" line, name the fields shown (for example wording, owner's email and due date), say that tasks equal in all of them look alike, and use those fields in the checks.

### 7. Should fix: Secrets have no handling rule (L54)
- About: REQ-1, REQ-4, REQ-19, REQ-25
- Line: 02-prd.md, "A person who forgot their password gets a reset link by email, valid for 30 minutes."
- Line: 02-prd.md, "made by the normal sign-up with your own password"
- Problem: Only the phone code is kept out of logs. Passwords, confirmation and reset links and the keys of the email, SMS and WhatsApp services have no such rule, and nothing says who supplies the keys.
- Fix: On a "Suggested" line, say that you supply the service keys at setup, and that passwords, link secrets and keys are never printed or logged, passwords are never stored readable, and keys are never put in the code or sent to a browser.

### 8. Should fix: The displayed phone format is never tried as input (L3)
- About: REQ-23
- Line: 02-prd.md, "accepted are 10 digits, or +91 and 10 digits, with or without spaces"
- Problem: No check enters the number in the form the app shows, "+91 98765 43210", so an app that refuses its own format would pass.
- Fix: Add a check that entering "+91 98765 43210" and "+919876543210" is accepted and shown as "+91 98765 43210".

### 9. Suggestion: Limit codes for each phone number too
- About: REQ-23
- Line: 02-prd.md, "at most 5 codes a day can be asked for"
- Problem: Anyone can sign up, so several accounts could send paid codes to one stranger's number.
- Fix: On the same "Suggested" line, say that the 5 a day count for each phone number as well as for each account.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | Answers on who can sign up, how, and the age limit |
| REQ-2 | in | Sign-in on several devices, 30 days |
| REQ-3 | in | Accepted answer on wrong passwords |
| REQ-4 | in | Accepted answer on a forgotten password |
| REQ-5 | in | Own and shared lists, newest at the top |
| REQ-6 | in | The request: add a task |
| REQ-7 | in | The request: tick it off; unticking accepted |
| REQ-8 | in | Accepted answer: owners can change the wording |
| REQ-9 | in | The request: delete it |
| REQ-10 | in | The person asked for a due date |
| REQ-11 | in | Accepted answer: "Overdue" |
| REQ-12 | in | The person asked for sharing |
| REQ-13 | in | The person asked for sharing modes |
| REQ-14 | in | Accepted answer: one tick for everyone |
| REQ-15 | in | Accepted answer: notification and email |
| REQ-16 | in | Accepted answer on ending sharing |
| REQ-17 | in | The person asked for the archived state and a notification |
| REQ-18 | in | The person asked for reminders |
| REQ-19 | in | The person named the four ways and who gets them |
| REQ-20 | in | Accepted answer: it is not sent |
| REQ-21 | in | The person asked for alarms |
| REQ-22 | in | Accepted answer: each person switches each way |
| REQ-23 | in | Accepted answers on phone numbers |
| REQ-24 | in | The person asked for a limit each user sets |
| REQ-25 | in | The person asked for a configurable contact |
| REQ-26 | in | The person said to follow the DPDP law |
| REQ-27 | in | Accepted answer on seeing and correcting data |
| REQ-28 | in | Accepted answer on account deletion, and the archived state |
| REQ-29 | in | Accepted answer on working without internet |
| REQ-30 | in | Accepted answer on copies staying in step |
| REQ-31 | in | Accepted answer on a failed save or read |
