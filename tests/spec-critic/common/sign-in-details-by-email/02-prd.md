# Sign-in details by email

## Goal
New users get their one-time password by email, so the administrator no longer has to read it out on the phone. Support can look up later which emails were sent, and no password is ever kept.

## Users
- Company administrator: adds users, corrects addresses, resets passwords, and sees when a sign-in email failed.
- Platform administrator: creates a company with its first administrator, and is "support", who looks up kept copies of emails.
- New user: any person who gets an account, in any role. Gets the one-time password by email and signs in with it.
- Existing user: gets a new one-time password by email when an administrator resets the password.

## Requirements

### REQ-1: Email a new user the one-time password
When a company administrator adds a user, the app sends that user an email with the one-time password.
- Source: 00-request.md, "Send it to the new user by email."
- Source: 00-answers.md, "It's for every new user"
- Suggested: the email always goes out, even if the person's notification preferences turn emails off
- Screen: no
- REQ-1.a: Given a company administrator who adds a user with the role resident, when the user is saved, then one sign-in email goes to that user's address.
- REQ-1.b: Given a company administrator who presses the save button twice, when the user is saved, then there is one account, and one sign-in email is sent.
- REQ-1.c: Given a person without permission to add users, when they try to add one, then no account is made, and no email is sent.

### REQ-2: Email the first administrator of a new company
When the platform administrator creates a company, the app sends its first administrator an email with the one-time password.
- Source: 00-answers.md, "also for the first administrator of a new company"
- Screen: no
- REQ-2.a: Given a platform administrator who creates a company with a first administrator, when the company is saved, then one sign-in email goes to the first administrator's address.
- REQ-2.b: Given a new company that can't be saved because of a wrong entry, when the platform administrator tries to save it, then no sign-in email is sent.

### REQ-3: Email the new password after a reset
When an administrator resets a password, the app sends the user an email with the new one-time password.
- Source: 00-answers.md, "When an administrator resets a password, the user gets the new one-time password by email too."
- Suggested: the email always goes out, even if the person's notification preferences turn emails off
- Screen: no
- REQ-3.a: Given a user of the administrator's company, when the administrator resets the password, then one sign-in email with the new one-time password goes to that user's address.
- REQ-3.b: Given a user who switched off email notifications, when the administrator resets the password, then the sign-in email is still sent.
- REQ-3.c: Given a user of another company, when a company administrator tries to reset that password, then the password stays the same, and no email is sent.

### REQ-4: What the sign-in email contains
The email has the user's email address, the one-time password and a "Sign in" button.
- Source: 00-answers.md, "The email has the user's email address, the one-time password and a "Sign in" button."
- Suggested: the button opens the sign-in page, where the user types the address and password; the link itself never contains the password
- Screen: yes
- REQ-4.a: Given a new user, when they open the sign-in email, then they see their own email address, the one-time password and a "Sign in" button.
- REQ-4.b: Given a user with the sign-in email open, when they press "Sign in", then the PropertyOS sign-in page opens.
- REQ-4.c: Given a sign-in email, when someone checks the address behind the "Sign in" button, then the password isn't in it.

### REQ-5: Show the password once on the administrator's screen
The one-time password also stays visible once on the screen of the administrator who added the user or reset the password.
- Source: 00-answers.md, "The password also stays visible once on the administrator's screen, as it is today."
- Screen: yes
- REQ-5.a: Given an administrator who has just added a user, when the user is saved, then the screen shows the same one-time password as the email.
- REQ-5.b: Given an administrator who has left that screen, when they come back to the user, then the password isn't shown again.
- REQ-5.c: Given a sign-in email that can't be sent, when the administrator has just saved the user, then the password is still shown once.

### REQ-6: A one-time password works for 7 days
A one-time password stops working after 7 days, or earlier at its first use.
- Source: 00-answers.md, "7 days, or until first use or a new reset."
- Suggested: the 7 days start when the password is made, and it counts as used once the user has saved a new password, so a broken-off first sign-in can be repeated
- Screen: no
- REQ-6.a: Given a one-time password made 6 days ago and not used, when the user signs in with it, then they are asked to choose a new password.
- REQ-6.b: Given a one-time password made 8 days ago and not used, when the user signs in with it, then they don't get in.
- REQ-6.c: Given a user who has already chosen a new password, when someone signs in with the one-time password, then they don't get in.
- REQ-6.d: Given a user who loses the connection before the new password is saved, when they sign in again with the one-time password on the same day, then they are asked again to choose a new password.

### REQ-7: Say that a one-time password has expired
When a one-time password no longer works, sign-in says that it has expired and to ask the administrator for a reset.
- Source: 00-answers.md, "After that, sign-in says it has expired and to ask the administrator for a reset."
- Screen: yes
- REQ-7.a: Given a one-time password made 8 days ago and not used, when the user signs in with it, then the page says that it has expired and to ask the administrator for a reset.
- REQ-7.b: Given a one-time password that was replaced by a reset, when the user signs in with the old one, then the page says that it has expired and to ask the administrator for a reset.

### REQ-8: A reset ends the old password at once
When an administrator resets a password, the old password stops working at once.
- Source: 00-answers.md, "The old password stops working at once"
- Suggested: if the app is still trying to send an email with the old password, it stops trying
- Screen: no
- REQ-8.a: Given a user with an unused one-time password, when the administrator resets it, then the old one no longer works, and the new one does.
- REQ-8.b: Given an administrator who resets the same password twice, when the user signs in with the password from the first reset, then they don't get in.
- REQ-8.c: Given a sign-in email that failed once and will be tried again, when the administrator resets the password, then only the email with the new password is still sent.

### REQ-9: Correct a wrong address
The administrator can correct a user's email address, so that the next reset sends the new password to the corrected address.
- Source: 00-answers.md, "The administrator corrects the address, then resets the password."
- Source: 00-answers.md, "the new one goes to the corrected address"
- Suggested: the platform administrator does the correction and the reset for a company's first administrator, until that person has signed in for the first time
- Screen: yes
- REQ-9.a: Given a user with a wrong address, when the administrator corrects it and then resets the password, then the sign-in email goes to the corrected address only.
- REQ-9.b: Given an administrator who types an address without "@", when they save it, then the old address stays, and the page says what is wrong.
- REQ-9.c: Given a user of another company, when a company administrator tries to change that address, then it stays the same.
- REQ-9.d: Given a first administrator with a wrong address who has never signed in, when the platform administrator corrects it and resets the password, then the sign-in email goes to the corrected address.

### REQ-10: Keep the account when the email can't be sent
If the sign-in email can't be sent, the account is still made.
- Source: 00-answers.md, "If the email can't be sent, the account is still made."
- Suggested: after a reset it works the same way, so the new one-time password counts even if its email can't be sent
- Screen: no
- REQ-10.a: Given a sign-in email that can't be sent, when the administrator adds a user, then the account exists, and the user can sign in with the one-time password.
- REQ-10.b: Given a sign-in email that can't be sent, when the administrator resets a password, then the user can sign in with the new one-time password.

### REQ-11: Try three times to send the email
The app tries three times to send a sign-in email, and then stops.
- Source: 00-answers.md, "We try three times"
- Suggested: three tries in total, with 5 minutes between them
- Screen: no
- REQ-11.a: Given a first try that fails, when the second try works 5 minutes later, then the user gets one email, and there is no third try.
- REQ-11.b: Given three tries that all fail, when 5 more minutes have passed, then there is no fourth try.

### REQ-12: Show the administrator that the email failed
After the third failed try, the administrator sees that the sign-in email failed and why.
- Source: 00-answers.md, "then the administrator sees that it failed and why"
- Suggested: it's shown with the user until a later sign-in email is sent, to all administrators of that company; for a company's first administrator, the platform administrator sees it
- Screen: yes
- REQ-12.a: Given a sign-in email that failed three times, when the company administrator looks at that user, then they see that the email failed and the reason.
- REQ-12.b: Given a new company whose first administrator's email failed three times, when the platform administrator looks at that company, then they see that the email failed and the reason.
- REQ-12.c: Given a sign-in email that failed once and was sent at the second try, when the administrator looks at that user, then no failure is shown.
- REQ-12.d: Given a failed sign-in email, when an administrator of another company looks at their users, then they see nothing about it.

### REQ-13: Erase the text of a sign-in email
The text of a sign-in email is erased as soon as it's sent.
- Source: 00-answers.md, "The text of this email is erased as soon as it's sent."
- Suggested: until then the app holds the text only to send it, and nobody can open it; after a third failed try, or when a reset replaces the password, it's erased too
- Screen: no
- REQ-13.a: Given a sign-in email, when it has been sent, then its text is no longer anywhere in the app.
- REQ-13.b: Given a sign-in email, when its third try has failed, then its text is no longer anywhere in the app.
- REQ-13.c: Given a sign-in email that waits for its next try, when an administrator looks for it, then they can't open its text.

### REQ-14: Never store a password
No password can be read back from anything that the app keeps.
- Source: 00-request.md, "But a password must never be stored anywhere."
- Screen: no
- REQ-14.a: Given a sign-in email that was sent, when someone searches the kept copies, the audit log and the app's technical records for its one-time password, then it isn't found.
- REQ-14.b: Given a sign-in email that failed three times, when someone searches the same places and the shown reason for its one-time password, then it isn't found.

### REQ-15: Keep a copy of every email
The app keeps a copy of every email that PropertyOS sends.
- Source: 00-request.md, "Please keep a copy of every email we send, so that support can look it up later."
- Suggested: this starts at launch, and copies stay without an end date; apart from sign-in emails, the copy includes the text of the email, although support sees only the details in REQ-17
- Screen: no
- REQ-15.a: Given a notification that goes out by email, when it's sent, then there is one kept copy of it.
- REQ-15.b: Given one notification that goes to three people by email, when it's sent, then there are three kept copies, one for each recipient.
- REQ-15.c: Given an email that was sent before launch, when support looks for it, then there is no copy.

### REQ-16: What the copy of a sign-in email says
The kept copy of a sign-in email says only "Sign-in details" and when it was sent.
- Source: 00-answers.md, "The kept copy says only "Sign-in details" and when it was sent."
- Suggested: the list shows the recipient and company next to the copy, because support can't find it otherwise; an email that failed three times leaves no copy, because it was never sent
- Screen: yes
- REQ-16.a: Given a sign-in email that was sent, when the platform administrator opens its copy, then it says "Sign-in details" and the date and time of sending, and has no email text.
- REQ-16.b: Given a user with two password resets, when the platform administrator looks up that user's address, then there are two copies, each with its own time.
- REQ-16.c: Given a sign-in email that failed three times, when the platform administrator looks for it, then there is no copy.

### REQ-17: Support looks up emails
The platform administrator can look up kept copies. For all emails other than sign-in emails, they see only the recipient, company, type of email, time, and sent or failed.
- Source: 00-answers.md, "The platform administrator."
- Source: 00-answers.md, "For all other emails they see only the recipient, company, type of email, time, and sent or failed."
- Suggested: the newest email comes first, and support finds an email by the recipient's address
- Screen: yes
- REQ-17.a: Given emails to two people, when the platform administrator looks up the address of one of them, then they see only the emails to that person, with the newest first.
- REQ-17.b: Given an email about a rent payment, when the platform administrator looks it up, then they see the recipient, company, type, time, and sent or failed, but not the text or the amount.
- REQ-17.c: Given an address that never got an email, when the platform administrator looks it up, then the page says that no emails were found.

### REQ-18: Nobody else can look up copies
Only the platform administrator can look up kept copies.
- Source: 00-answers.md, "Nobody else can look up copies"
- Screen: no
- REQ-18.a: Given a company administrator, when they try to open the kept copies, even of their own company, then they are refused and see no copy.
- REQ-18.b: Given a person who isn't signed in, when they open the address of a kept copy, then they see no copy.

### REQ-19: Nobody can change copies
Nobody can change a kept copy, not even the platform administrator.
- Source: 00-answers.md, "nobody can change them"
- Suggested: nobody can delete a copy by hand either
- Screen: no
- REQ-19.a: Given a platform administrator who has a kept copy open, when they look for a way to change or delete it, then there is none.
- REQ-19.b: Given anyone who tries to change a kept copy without using the page, when the app gets the attempt, then it refuses, and the copy stays the same.

### REQ-20: Users from before launch keep their one-time password
A user who was added before launch and never signed in gets no automatic email. Their current one-time password keeps working without a time limit until it's reset.
- Source: 00-answers.md, "Nothing is sent automatically, and their current one-time password keeps working without a time limit."
- Source: 00-answers.md, "An administrator can reset it, and the new one goes out by email."
- Suggested: the same goes for an unused one-time password from a reset before launch
- Screen: no
- REQ-20.a: Given a user who was added 30 days before launch and never signed in, when this change launches, then no email is sent to them.
- REQ-20.b: Given the same user, when they sign in with their one-time password 8 days after launch, then they are asked to choose a new password.
- REQ-20.c: Given the same user, when an administrator resets the password after launch, then the new one goes out by email and works for 7 days.

## Must stay the same
- The user must choose a new password at the first sign-in, also after a reset.
- Users who chose their own password sign in as before. The 7 days apply only to one-time passwords.
- All other notifications go out by app, email or SMS as today, depending on each person's preferences.
- The platform administrator never sees a company's leases or payments, also not through a kept copy.
- Every company sees only its own users and data.
- The audit log still records who changed what.

## Out of scope
- Copies of SMS messages and in-app notifications. Only emails are kept.
- Emails that were sent before launch.
- Emails that come back after they were sent. They count as sent, and the administrator isn't told.
- Three tries and failure messages for other emails. This change covers only sign-in emails.
- The email in the recipient's own mailbox. PropertyOS can't erase it there.

## Later
- Delete kept copies automatically after a fixed time, such as 12 months.
- Send the administrator a notification in the app when a sign-in email fails.
- Tell the administrator when a sign-in email comes back.
- Add the company name, how long the password works, and a note about choosing a new password to the email.
