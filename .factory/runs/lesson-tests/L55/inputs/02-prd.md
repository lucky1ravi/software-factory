# Bench Tracker M1: sign-in, users and change log

## Goal
About 30 staff of one made-up services company sign in to a new web app. The admin manages users and sees who changed what. Later modules reuse the change log and the CSV download.

## Users
- Recruiter: signs in, sees their home page and signs out.
- Delivery manager: signs in, sees their home page and signs out.
- Admin: signs in, manages users, reads and downloads the change log, downloads the user list.

## Requirements

### REQ-1: Sign in with work email and password
A user signs in with their work email and password.
- Source: 00-request.md, "Sign in with work email and password, and sign out."
- Suggested: every failed sign-in, whatever the cause, shows the same message, "Sign-in failed. Check your details, or try again in 15 minutes."
- Screen: yes
- REQ-1.a: Given an active user, when they enter their work email, their password and a correct authenticator code, then they are signed in and see their home page.
- REQ-1.b: Given a wrong password or an email that no user has, when someone tries to sign in, then they are not signed in and see the same message in both cases.
- REQ-1.c: Given a deactivated user, when they enter their correct password, then they are not signed in and see the same message.

### REQ-2: Enter an authenticator code at sign-in
Every user also enters a six-digit code from an authenticator app to sign in.
- Source: 00-answers.md, "Yes, for everyone, with 10 recovery codes; the admin can reset it for a lost phone"
- Source: 00-answers.md, "the ready-made starting app also asks for a six-digit code"
- Suggested: sign-in runs in this order: password; authenticator code, if one is set up; new password, if the password is temporary; authenticator setup with recovery codes, if none is set up; home page
- Screen: yes
- REQ-2.a: Given a user with no authenticator set up, when they enter a correct password and, if it is temporary, have replaced it, then they must set up the authenticator app before they see the home page or any other page of the app.
- REQ-2.b: Given a user with an authenticator set up, when they enter a wrong code, then they are not signed in.

### REQ-3: Use a recovery code
A user gets 10 recovery codes and can use one in place of the authenticator code.
- Source: 00-answers.md, "Yes, for everyone, with 10 recovery codes"
- Suggested: the codes are shown once, when the authenticator is set up, and each works once
- Screen: yes
- REQ-3.a: Given a user who is setting up the authenticator, when the setup succeeds, then they see 10 recovery codes.
- REQ-3.b: Given a user with an unused recovery code, when they enter it after their correct password, then they are signed in.
- REQ-3.c: Given a recovery code that was already used, when it is entered again, then the user is not signed in.

### REQ-4: Reset a user's authenticator
The admin can reset a user's authenticator sign-in when the phone is lost.
- Source: 00-answers.md, "the admin can reset it for a lost phone"
- Suggested: a reset removes the authenticator and the old recovery codes, signs the person out at once and keeps the password; they set up again at their next sign-in
- Suggested: an admin cannot reset their own authenticator; another admin does it
- Screen: yes
- REQ-4.a: Given a user with a lost phone, when the admin resets their sign-in, then the old authenticator and recovery codes stop working, and the user sets up a new one at the next sign-in.
- REQ-4.b: Given a signed-in user, when the admin resets their sign-in, then their next action is refused and they must sign in again.
- REQ-4.c: Given an admin, when they try to reset their own sign-in, then it is refused and nothing changes.

### REQ-5: Sign out
A signed-in user can sign out.
- Source: 00-request.md, "Sign in with work email and password, and sign out."
- Screen: yes
- REQ-5.a: Given a signed-in user, when they sign out, then they see the sign-in page.
- REQ-5.b: Given a user who has signed out, when they go back to a page of the app, then they see the sign-in page and no data.

### REQ-6: End an unused sign-in
A sign-in ends after 30 minutes without use.
- Source: 00-answers.md, "After 30 minutes without use"
- Screen: yes
- REQ-6.a: Given a signed-in user who has not used the app for more than 30 minutes, when they do anything, then it is refused and they see the sign-in page.
- REQ-6.b: Given a signed-in user who last used the app 29 minutes ago, when they open a page, then they are still signed in.

### REQ-7: Lock an account after failed sign-ins
An account is locked for 15 minutes after 5 wrong tries. Nobody can unlock it earlier.
- Source: 00-request.md, "Repeated failed sign-ins are slowed or locked for a time."
- Source: 00-answers.md, "5 wrong tries lock the account for 15 minutes; no early unlock"
- Suggested: wrong passwords, authenticator codes and recovery codes count together, in a row; a successful sign-in sets the count to zero
- Suggested: tries during a lock are not counted and do not extend the lock; the count starts at zero when the lock ends
- Screen: yes
- REQ-7.a: Given an account with 5 wrong tries in a row, when the correct password is entered less than 15 minutes later, then the sign-in is refused.
- REQ-7.b: Given a locked account, when 15 minutes have passed, then the correct password and code sign the user in.
- REQ-7.c: Given an account with 4 wrong tries, when the user signs in successfully and then makes 1 wrong try, then the account is not locked.
- REQ-7.d: Given a locked account, when the admin views the user or sets a temporary password, then the lock stays until the 15 minutes end.
- REQ-7.e: Given a locked account, when 5 more wrong tries are made during the lock, then they are not counted, no new lock starts and no further lock entry is logged.
- REQ-7.f: Given a locked account with a wrong try 14 minutes after the lock began, when the correct password and code are entered once 15 minutes have passed since it began, then the user is signed in.
- REQ-7.g: Given a lock that has ended, when the user makes 4 wrong tries and then enters the correct password and code, then they are signed in.

### REQ-8: Replace a temporary password
A user with a temporary password must set their own password at sign-in before doing anything else.
- Source: 00-request.md, "A temporary password must be changed at first sign-in."
- Source: 00-answers.md, "At least 12 characters. The admin types the temporary password, which works until it is replaced."
- Suggested: the new password must differ from the temporary one and be at most 128 characters
- Screen: yes
- REQ-8.a: Given a user with a temporary password, when they sign in and set a new password of 12 characters, then it is accepted and the temporary password no longer works.
- REQ-8.b: Given a user with a temporary password, when they enter a new password of 11 characters or the temporary one again, then it is refused and the page says why.
- REQ-8.c: Given a user who is asked for a new password and has not yet set it, when they try to open any other page, the authenticator setup included, or do any other action, then it is refused.
- REQ-8.d: Given a temporary password set 30 days ago and not replaced, when the user signs in with it, then it still works.

### REQ-9: See a home page
After sign-in a user sees a home page with their name, their role and sign-out.
- Source: 00-answers.md, "A home page with their name, their role and sign-out."
- Suggested: the admin sees the same home page, with links to user management and the change log
- Screen: yes
- REQ-9.a: Given a recruiter or delivery manager, when they sign in, then they see their name, their role and sign-out, and no link to user management or the change log.
- REQ-9.b: Given an admin, when they sign in, then they also see links to user management and the change log.

### REQ-10: Keep user management and the change log to the admin
Only the admin can see or use user management and the change log, including their downloads. The server enforces this.
- Source: 00-request.md, "Only the admin sees user management and the change log; the server enforces this."
- Screen: yes
- REQ-10.a: Given a signed-in recruiter or delivery manager, when they request user management, the change log or either CSV directly from the server, then it is refused and no data is returned.
- REQ-10.b: Given a person who is not signed in, when they request any of these, then it is refused and no data is returned.
- REQ-10.c: Given a signed-in recruiter or delivery manager, when they try to add or change a user directly through the server, then it is refused and nothing changes.

### REQ-11: View the user list
The admin sees all users with name, work email, role and whether each is active.
- Source: 00-request.md, "Only the admin sees user management and the change log"
- Source: 00-request.md, "The admin adds users, edits name, email and role, deactivates and reactivates them"
- Suggested: all users, active and deactivated, are on one page, ordered by name
- Screen: yes
- REQ-11.a: Given 30 users, when the admin opens user management, then all 30 are listed by name, each with work email, role and active or deactivated.
- REQ-11.b: Given that the list cannot be loaded, when the admin opens it, then the page says that loading failed and does not show an empty list.

### REQ-12: Add a user
The admin adds a user with a name, a work email, one role (recruiter, delivery manager or admin) and a temporary password. No email is sent.
- Source: 00-request.md, "Three roles: recruiter, delivery manager, admin. One role per user."
- Source: 00-request.md, "The admin adds users"
- Source: 00-request.md, "No email is sent."
- Source: 00-answers.md, "The admin types the temporary password"
- Suggested: name, work email, role and password are required; a name has at most 100 characters and an email at most 254
- Suggested: no two users, active or deactivated, have the same work email, ignoring capitals
- Screen: yes
- REQ-12.a: Given a new work email, when the admin saves a name, the email, one role and a temporary password of at least 12 characters, then the user is listed as active and no email is sent.
- REQ-12.b: Given an email that another user has in other capitals, when the admin saves, then it is refused and the page says the email is in use.
- REQ-12.c: Given a missing field, an entry that is not an email address or a password of 11 characters, when the admin saves, then no user is added and the page says what to correct.
- REQ-12.d: Given a lost connection, when the admin saves, then the page says it could not save, and trying again never makes a second user with that email.

### REQ-13: Edit a user
The admin edits a user's name, work email and role.
- Source: 00-request.md, "edits name, email and role"
- Suggested: the rules for adding a user also apply to editing
- Suggested: when two admins save the same user one after the other, the later save wins, and the log holds both changes
- Screen: yes
- REQ-13.a: Given a user, when the admin changes their name, then the list shows the new name and the user stays signed in.
- REQ-13.b: Given an email that another user has, when the admin saves it for this user, then it is refused and nothing changes.
- REQ-13.c: Given a user whose email was changed, when they sign in, then the new email works and the old one does not.

### REQ-14: Deactivate a user
The admin deactivates a user, who loses access at once.
- Source: 00-request.md, "A deactivated user loses access at once."
- Source: 00-request.md, "deactivates and reactivates them"
- Screen: yes
- REQ-14.a: Given a signed-in user, when the admin deactivates them, then their next action is refused and they cannot sign in again.
- REQ-14.b: Given a user who is already deactivated, when a second deactivation arrives, then they stay deactivated and no second log entry is added.

### REQ-15: Reactivate a user
The admin reactivates a deactivated user.
- Source: 00-request.md, "deactivates and reactivates them"
- Suggested: a reactivated user keeps their role, password and authenticator
- Screen: yes
- REQ-15.a: Given a deactivated user, when the admin reactivates them, then they can sign in with their earlier password and authenticator.
- REQ-15.b: Given a user who is already active, when a reactivation arrives, then nothing changes and no log entry is added.

### REQ-16: Set a temporary password
The admin sets a temporary password for an existing user.
- Source: 00-request.md, "sets a temporary password"
- Source: 00-answers.md, "The admin types the temporary password, which works until it is replaced."
- Suggested: an admin cannot set a temporary password for their own account; another admin does it
- Screen: yes
- REQ-16.a: Given a user, when the admin sets a temporary password of at least 12 characters, then the old password stops working and the user must replace the temporary one at the next sign-in.
- REQ-16.b: Given a password of 11 characters, when the admin saves it, then it is refused and the old password still works.
- REQ-16.c: Given an admin, when they try to set a temporary password for themselves, then it is refused and nothing changes.

### REQ-17: Sign out a user after an account change
When the admin changes a user's role, email or password, that user is signed out at once. Nobody is sent a message.
- Source: 00-answers.md, "That person is signed out at once; nobody is sent a message"
- Screen: yes
- REQ-17.a: Given a signed-in user, when the admin changes their role, email or password, then their next action is refused and they see the sign-in page.
- REQ-17.b: Given such a change, when it is saved, then no message is sent to anyone.

### REQ-18: Keep at least one active admin
The last active admin cannot be deactivated or given another role.
- Source: 00-request.md, "The last active admin cannot be deactivated or given another role."
- Screen: yes
- REQ-18.a: Given one active admin, when someone tries to deactivate them or change their role, then it is refused and the page says why.
- REQ-18.b: Given two active admins, when each deactivates or changes the role of the other at the same moment, then only one change succeeds and one active admin remains.
- REQ-18.c: Given one active admin and one deactivated admin, when someone tries to deactivate the active one, then it is refused.

### REQ-19: Never delete a user
No user can be deleted.
- Source: 00-request.md, "Users are never deleted."
- Screen: yes
- REQ-19.a: Given user management, when the admin views any user, then there is no way to delete them.
- REQ-19.b: Given a request to the server to delete a user, when anyone sends it, then it is refused and the user stays.

### REQ-20: Keep passwords secret
Passwords are stored hashed and are never shown, logged or downloaded.
- Source: 00-request.md, "Passwords are stored hashed and never shown, logged or downloaded."
- Suggested: authenticator secrets and recovery codes are also never in the change log, a program log or a CSV
- Screen: no
- REQ-20.a: Given a user whose password was just set, when the stored data is inspected, then only a hash is there and not the password.
- REQ-20.b: Given passwords that were set, changed or refused, when the screens, server responses, program logs, change log and both CSV files are searched, then no password or hash appears.
- REQ-20.c: Given that setup has run with the supplied temporary passwords, when its output, the program logs, the stored data and the app's code are searched, then none of these passwords appears in readable form.

### REQ-21: Record every change
The change log records every change with who made it, which record, the old value, the new value and when. It includes sign-in resets and account locks, but not sign-ins or downloads.
- Source: 00-request.md, "A change log records every change: who, which record, old and new value, when."
- Source: 00-answers.md, "Sign-in resets and account locks; not sign-ins or downloads"
- Suggested: one entry for each changed field; a password entry says only that the password changed
- Suggested: account locks and the initial setup show "System" as who
- Suggested: a user's authenticator setup is logged; the use of a recovery code is part of signing in and is not
- Suggested: a change that cannot be logged is not made
- Screen: no
- REQ-21.a: Given an admin, when they change a user's role, then an entry holds the admin, that user, the old role, the new role and the time.
- REQ-21.b: Given an added, deactivated or reactivated user, a new temporary password, a replaced password, a sign-in reset, an authenticator setup or an account lock, when it happens, then the log has an entry for it without any password.
- REQ-21.c: Given a successful sign-in, a failed try that locks nothing, a download or a save that changes nothing, when it happens, then no entry is added.
- REQ-21.d: Given that the log entry cannot be written, when a user is changed, then the change is not made and the admin is told it failed.

### REQ-22: View the change log
The admin views the change log, newest first, 50 entries per page, with times in the viewer's local time.
- Source: 00-request.md, "The admin views it"
- Source: 00-answers.md, "Newest first, 50 per page."
- Source: 00-answers.md, "Times show in the viewer's local time"
- Screen: yes
- REQ-22.a: Given 120 entries, when the admin opens the change log, then the 50 newest show first and the other 70 are on two further pages.
- REQ-22.b: Given an entry, when it is shown, then it has who, which record, the old value, the new value and the time in the viewer's local time.
- REQ-22.c: Given that the log cannot be loaded, when the admin opens it, then the page says that loading failed.

### REQ-23: Filter the change log
The admin filters the change log by a from date, a to date, the person who made the change and the kind of record.
- Source: 00-request.md, "filters it by date, user and kind of record"
- Source: 00-answers.md, "Filter by a from and to date, the person who made the change, and the kind of record."
- Suggested: both dates are included, counted in the viewer's local time; any filter can be left empty
- Suggested: in this module the only kind of record is "User", which includes password changes, sign-in resets and account locks
- Screen: yes
- REQ-23.a: Given entries by two admins on 3 different days, when the admin filters by one admin, a from date, a to date and the kind "User", then only entries that match all of them show.
- REQ-23.b: Given a filter that matches nothing, when it is applied, then the page says that no entries match.
- REQ-23.c: Given a from date after the to date, when the admin applies it, then the page says the dates are wrong.

### REQ-24: Download the change log as CSV
The admin downloads as CSV all change log entries that match the filter, with times in UTC.
- Source: 00-request.md, "The user list and change log can be downloaded as CSV."
- Source: 00-answers.md, "The download holds all entries that match the filter."
- Source: 00-answers.md, "in UTC in the CSV"
- Suggested: the file has a header row and the columns time, who, kind of record, record, changed field, old value and new value
- Screen: yes
- REQ-24.a: Given a filter that matches 120 entries, when the admin downloads, then the CSV holds all 120, newest first, with times marked as UTC.
- REQ-24.b: Given a filter that matches nothing, when the admin downloads, then the CSV holds only the header row.
- REQ-24.c: Given a lost connection, when the admin downloads, then the page says the download failed.

### REQ-25: Download the user list as CSV
The admin downloads the user list as CSV.
- Source: 00-request.md, "The user list and change log can be downloaded as CSV."
- Suggested: the file has a header row and every user's name, work email, role and active or deactivated, ordered by name
- Screen: yes
- REQ-25.a: Given 8 users of whom 1 is deactivated, when the admin downloads the list, then the CSV holds all 8 with their status and no password data.
- REQ-25.b: Given a signed-in recruiter, when they request the file, then it is refused.

### REQ-26: Make formulas in CSV files harmless
CSV cells that a spreadsheet would run as a formula are made harmless.
- Source: 00-request.md, "CSV cells that a spreadsheet would run as a formula are made harmless."
- Suggested: names with accented or non-Latin letters read correctly when the file is opened in a spreadsheet
- Screen: no
- REQ-26.a: Given a name that starts with =, +, - or @, or with a tab or line break, when either CSV is opened in a spreadsheet, then the cell shows as text and nothing is calculated.
- REQ-26.b: Given a name with a comma, a quotation mark or an accented letter, when the CSV is opened, then the name is complete, readable and in one cell.

### REQ-27: Keep change log entries unchanged
Nobody can edit or delete a change log entry.
- Source: 00-request.md, "Nobody can edit or delete change log entries."
- Screen: no
- REQ-27.a: Given the change log, when the admin views it, then there is no way to edit or delete an entry.
- REQ-27.b: Given a request to the server to edit or delete an entry, when anyone sends it, then it is refused and the entry is unchanged.

### REQ-28: Reuse change logging and CSV download
Later lists and changes use the same change logging and CSV download as this module.
- Source: 00-request.md, "Make change logging and CSV download reusable: every later list and change uses them."
- Screen: no
- REQ-28.a: Given a new kind of record in a test, when it is changed through the shared change logging, then the entry holds who, which record, old value, new value and time, and can be filtered by that kind.
- REQ-28.b: Given a new list in a test, when it is downloaded through the shared CSV download, then formula cells are harmless as in the user list.

### REQ-29: Set up the first admin and sample users
Setup creates 2 admins (one of them the first admin), 3 recruiters and 3 delivery managers, with one of these users deactivated, all with made-up names and example.com addresses.
- Source: 00-request.md, "Set up the first admin and made-up sample users."
- Source: 00-answers.md, "2 admins, so one can help the other, 3 recruiters and 3 delivery managers, one of these users deactivated"
- Suggested: the deactivated user is a recruiter or delivery manager, so that both admins are active
- Suggested: each set-up user starts with a temporary password that the person running setup supplies as input; setup never prints, logs or stores it in readable form or in the app's code
- Suggested: running setup again adds no second copy and overwrites no user
- Screen: no
- REQ-29.a: Given an empty app, when setup runs, then there are 2 active admins, 3 recruiters and 3 delivery managers, of whom 1 is deactivated, each with a made-up name and an example.com address.
- REQ-29.b: Given a set-up user, when they first sign in, then they must replace the temporary password.
- REQ-29.c: Given an app where setup has run and a user was since changed, when setup runs again, then no user is added and the change stays.
- REQ-29.d: Given an empty app, when the person running setup supplies the temporary passwords and setup runs, then each active set-up user can start signing in with the password supplied for them.

### REQ-30: No self sign-up
Nobody can create their own account.
- Source: 00-request.md, "No self sign-up."
- Screen: yes
- REQ-30.a: Given a person without an account, when they open the sign-in page, then there is no way to register.
- REQ-30.b: Given a person who is not signed in, when they send a request to the server to create a user, then it is refused and no user is added.

### REQ-31: Work on computers and phones
Every screen works in current browsers on computers and on phones from 360 px wide. The app needs a connection.
- Source: 00-answers.md, "Current browsers on computers and on phones from 360 px wide; online only"
- Suggested: "current browsers" means the latest two versions of Chrome, Edge, Firefox and Safari
- Screen: yes
- REQ-31.a: Given a phone screen 360 px wide, when a user uses each screen, then every field, button and value can be reached and read, and the page itself does not scroll sideways.
- REQ-31.b: Given no connection, when a user tries to save or sign in, then the page says it failed and does not report success.

## Must stay the same
- None: this is a new app.

## Out of scope
- Positions, candidates, bench people, skills, matches and the dashboard: later modules.
- Any email, including invitations, notices and password reset by email.
- Sign-in through a company's login (single sign-on).
- Users changing their password when they have no temporary one.
- Unlocking a locked account early.
- Deleting users, or editing or deleting change log entries.
- Logging sign-ins and downloads.
- More than one company.
- Data about health, salary or identity numbers, and any real person's data.
- Working without a connection.

## Later
- A user changes their own password at any time.

## Changes
- REQ-23.a: replaced the vague count of days with "3 different days".
- REQ-2, REQ-8: stated one sign-in order on a "Suggested" line in REQ-2, and reworded REQ-2.a and REQ-8.c to match it.
- REQ-7: added that tries during a lock are not counted and do not extend it, and that the count starts at zero when it ends, with checks REQ-7.e to REQ-7.g.
- REQ-29, REQ-20: the person running setup now supplies the temporary passwords, and setup never prints, logs or stores them in readable form or in the app's code; added REQ-20.c and REQ-29.d.
