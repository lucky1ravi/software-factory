# Earlier work on Bench Tracker

## Bench Tracker M1: sign-in, users and change log

### Decisions

- 1. All modules write to one shared change log, with one row for each changed field: We extend the starter's `History` and its table. Each changed field is one row with the kind of record, the id and name of the record, the field, and the old and new value as readable text. The names of the person and the record are kept as they were at that time. Each feature calls `History` itself, in the same transaction as its change. `History` leaves out fields that didn't change. The kind is free text, so a new module needs no change to the table.

### Requirements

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
- REQ-9.b: Given an admin, when they sign in, then they also see links to user m

(Cut here. It was longer.)

## Bench Tracker: search users and fix three faults

### Requirements

### REQ-1: Search the user list
On User management, an admin types text in a search box and the list shows only the users whose name or email contains that text as one piece. The list changes while typing. Capital letters don't matter, accents do, and spaces at the start and end of the text are ignored. Deactivated users are searched too.
- Source: 00-request.md, "an admin can type part of a name or of an email, and the list shows only the users that match. Capital letters don't matter. Emptying the box shows everyone again."
- Source: 00-answers.md, "As one piece in name or email; ignore spaces at the ends; accents must match"
- Source: 00-answers.md, "The list changes while typing; deactivated users are included"
- Source: 00-answers.md, "Use your suggested answers."
- Screen: yes
- REQ-1.a: Given users "Asha Rao" and "Vikram Shah", when the admin types "sha r" without pressing any button, then only "Asha Rao" is listed.
- REQ-1.b: Given a user with the email "vikram.s@example.com", when the admin types "  VIKRAM.S@  ", then that user is listed.
- REQ-1.c: Given a user named "José Lima" with the email "jlima@example.com", when the admin types "Jose", then "José Lima" is not listed.
- REQ-1.d: Given a deactivated user whose name contains "Meera", when the admin types "meera", then that user is listed and shown as Deactivated.
- REQ-1.e: Given a search that shows one user, when the admin empties the box or leaves only spaces in it, then all users of the company are listed again.
- REQ-1.f: Given a user of another company whose name contains "Ravi", when the admin types "Ravi", then that user is not listed.
- REQ-1.g: Given someone signed in as a recruiter, when they open User management, then they see "You can't open this page" and no search box or user.
- REQ-1.h: Given the connection is lost before the user list loads, when the admin opens User management, then the page says that loading failed.

### REQ-2: Say when nobody matches
When no user matches the search text, the page says "No users match".
- Source: 00-answers.md, "if nobody matches it says"
- Source: 00-answers.md, "Use your suggested answers."
- Screen: yes
- REQ-2.a: Given no user's name or email contains "zzz", when the admin types "zzz", then the list shows no user and the page says "No users match".
- REQ-2.b: Given the page says "No users match", when the admin empties the box, then the message goes and all users are listed.

### REQ-3: Start with an empty search box
The search box is empty each time User management is opened.
- Source: 00-answers.md, "the box is empty each time the screen is opened."
- Source: 00-answers.md, "Use your suggested answers."
- Screen: yes
- REQ-3.a: Given the admin searched, then opened a user's Edit page, when they return to User management, then the box is empty and all users are listed.
- REQ-3.b: Given the admin typed text in the box, when they reload User management, then the box is empty and all users are listed.

### REQ-4: Download everyone during a search
Download CSV on User management holds all users of the company, as today, whatever is typed in the search box.
- Source: 00-answers.md, "While a search is active, what does Download CSV hold? (suggested: Everyone, as today)"
- Source: 00-answers.md, "Use your suggested answers."
- Screen: yes
- REQ-4.a: Given 8 users and a search that shows 1, when the admin presses Download CSV, then the file holds all 8 users.
- REQ-4.b: Given a search that shows "No users match", when the admin presses Download CSV, then the file holds all users of that company and none of another company.
- REQ-4.c: Given a search is active and the connection is lost, when the admin presses Download CSV, then the page says that the download failed.

### REQ-5: No page scrolls sideways
No page of the app scrolls sideways on a screen 360 px wide or wider, whatever the length of the names and emails on it.
- Source: 00-request.md, "a very long name makes the user list scroll sideways on a phone. No page may scroll sideways."
- Source: 00-answers.md, "What is the narrowest screen that must not scroll sideways? (suggested: 360 px)"
- Source: 00-answers.md, "Use your suggested answers."
- Screen: yes
- REQ-5.a: Given a user whose name is 100 characters without a space and whose email is 254 characters, when an admin opens User management on a 360 px screen, then the page does not scroll sideways.
- REQ-5.b: Given that user is signed in, when they open each page their role allows and the sign-in pages on a 360 px screen, then no page scrolls sideways.
- REQ-5.c: Given change log entries with that name and email as record, old value, new value and changed by, when an admin opens the Change log and its filters on a 360 px screen, then the page does not scroll sideways.
- REQ-5.d: Given that user, when an admin opens Edit user for them and the Deactivate confirmation on a 360 px screen, then neither scrolls sideways.

### REQ-6: Show long names and emails in full
Wherever a page shows a name or an email, a very long one is shown in full and wraps onto more lines.
- Source: 00-answers.md, "In full, wrapping onto more lines"
- Source: 00-answers.md, "This would apply on every page."
- Source: 00-answers.md, "Use your suggested answers."
- Suggested: this covers displayed text; input fields and the closed "changed by" filter may show only part of a long value, without making the page scroll sideways
- Screen: yes
- REQ-6.a: Given a name of 100 characters without a space, when the user list is shown on a 360 px screen, then all 100 characters are readable on two or more lines.
- REQ-6.b: Given an email of 254 characters, when the user list is shown on a 360 px screen, then the whole email is readable and none of it is replaced by "…".
- REQ-6.c: Given a user with a very long name, when the admin opens the Deactivate confirmation on a 360 px screen, then the whole name is readable and both buttons can be reached.
- REQ-6.d: Given a user with a very long name and email, when the admin opens Edit user or picks that user in the "changed by" filter and closes it on a 360 px screen, then the fields and the filter may show only part of the value and the page does not scroll sideways.

### REQ-7: Ask the authenticator code before the new password
A user with a temporary password and an authenticator enters the password, then the authenticator code, and only then the new password.
- Source: 00-request.md, "a user with a temporary password and an authenticator is asked for the new password before the authenticator code. The code must be asked first."
- Suggested: after saving the new password the user is signed in and is not asked for a code a second time
- Suggested: a refused new password leaves the user on the new-password step, where an allowed one can be saved without another code within the 10-minute limit
- Screen: yes
- REQ-7.a: Given a user with a temporary password and an authenticator, when they enter the right temporary password, then they are asked for the authenticator code and not yet for a new password.
- REQ-7.b: Given that user has entered a right code, when they save an allowed new password, then they are signed in without a second code, and only the new password works afterwards.
- REQ-7.c: Given that user is at the code step, when they enter a wrong code, then they are not asked for a new password, and the try counts towards the lock after 5 wrong tries, as today.
- REQ-7.d: Given that user has entered only the temporary password, when a new password is sent to the server without the code step, then it is refused and the temporary password stays.
- REQ-7.e: Given a right code was entered, when the user stops before saving a new password, then they are not signed in, and the next sign-in asks for the temporary password and then a code.
- REQ-7.f: Given a right code was entered more than 10 minutes ago, when the user saves a n

(Cut here. It was longer.)

## Bench Tracker M2: positions and skills

### Requirements

### REQ-1: Add a position
A recruiter or admin can add a position, which is one seat to be filled, with project code name, title, required skills, location, status and date opened. Code name, title, at least one skill, location and status are required. Status is one of open, on hold, filled or cancelled.
- Source: 00-request.md, "A position is one seat to be filled: project code name, title, required skills, location, status (open, on hold, filled, cancelled) and date opened."
- Source: 00-request.md, "A position needs a code name, title, at least one skill, location and status."
- Source: 00-request.md, "Recruiters and admins add and edit positions; delivery managers only view."
- Source: 00-answers.md, "May two positions have the same code name, even with the same title? One project can have several seats. (suggested: Yes)"
- Source: 00-answers.md, "(suggested: Code name 60 characters, title 100, location 100, skill name 50, 1 to 10 skills per position, 50 positions per page.)"
- Source: 00-answers.md, "(suggested: Typed freely)"
- Suggested: spaces at the start and end of code name, title and location are removed, and a field with only spaces counts as empty
- Suggested: status is preset to open on a new position
- Suggested: one skill is on a position only once
- Suggested: after saving, the person sees the saved position
- Screen: yes
- REQ-1.a: Given a signed-in recruiter or admin, when they save a position with a code name, title, 1 skill, location and status, then it is saved and they see it with those values.
- REQ-1.b: Given a position form with the code name, title, skills or location empty or only spaces, when it is saved, then nothing is saved, the form says which field is missing, and what was typed stays.
- REQ-1.c: Given a position form with a code name of 61 characters, a title of 101, a location of 101 or 11 skills, when it is saved, then nothing is saved and the form says which limit was passed.
- REQ-1.d: Given a position with code name "Falcon" and title "Java developer" exists, when a recruiter adds another with the same code name and title, then both are kept as separate positions.
- REQ-1.e: Given a delivery manager, when they try to add a position on screen or by a direct call to the server, then no add action is offered, the page or server refuses, and nothing is saved.
- REQ-1.f: Given a filled-in form, when the recruiter presses Save 2 times within 1 second, then only one position is added.
- REQ-1.g: Given no connection, when a recruiter saves a new position, then the form says the save failed, keeps what was typed, and does not send it later by itself.

### REQ-2: Date opened
The date opened of a new position is today in India unless the person changes it. It is never in the future. Any past date is allowed.
- Source: 00-request.md, "Date opened is today unless changed, and never in the future."
- Source: 00-answers.md, "is the date in India; any past date is allowed; it can be corrected when editing."
- Suggested: a position is not saved with an empty date opened
- Screen: yes
- REQ-2.a: Given it is 27 December in India, even if the date on the person's device is still 26 December, when a recruiter opens the form for a new position, then date opened shows 27 December.
- REQ-2.b: Given a new or existing position, when a recruiter saves it with tomorrow's date in India, then nothing is saved and the form says the date can't be in the future.
- REQ-2.c: Given a new position, when a recruiter saves it with a date one year ago, then it is saved with that date.
- REQ-2.d: Given the date opened field is empty, when the position is saved, then nothing is saved and the form asks for a date.

### REQ-3: Edit a position
A recruiter or admin can edit every field of a position, including the date opened. The rules and limits of REQ-1 and REQ-2 apply.
- Source: 00-request.md, "Recruiters and admins add and edit positions; delivery managers only view."
- Source: 00-answers.md, "it can be corrected when editing."
- Screen: yes
- REQ-3.a: Given an existing position, when a recruiter changes its title and date opened and saves, then the position shows the new title and date.
- REQ-3.b: Given an existing position, when a recruiter removes all its skills or empties its location and saves, then nothing changes and the form says what is missing.
- REQ-3.c: Given a delivery manager, when they try to edit a position on screen or by a direct call to the server, then no edit action is offered, the page or server refuses, and the position is unchanged.
- REQ-3.d: Given no connection, when a recruiter saves an edit, then the form says the save failed, keeps what was typed, and the position is unchanged.

### REQ-4: Change the status
A recruiter or admin can change a position from any status to any other when editing it, so a cancelled position can be reopened. The date opened stays as it was.
- Source: 00-request.md, "Positions and skills are never deleted; a position is cancelled and can be reopened."
- Source: 00-answers.md, "Reopening keeps the original date opened. (suggested: Any status to any other)"
- Screen: yes
- REQ-4.a: Given an open position, when a recruiter sets it to cancelled and saves, then it shows cancelled and is still in the list.
- REQ-4.b: Given a cancelled position opened on 1 November, when a recruiter sets it to open and saves, then it shows open with date opened 1 November.
- REQ-4.c: Given a filled position, when an admin sets it to on hold and saves, then it shows on hold.
- REQ-4.d: Given a delivery manager, when they send a status change to the server, then it is refused and the status is unchanged.

### REQ-5: Two people editing one position
When a position has been saved by someone else after a person started editing it, that person's save is refused and they can load the new values.
- Source: 00-answers.md, "(suggested: The second save is refused and the person loads the new values)"
- Suggested: renaming a skill does not count as a change to the positions that have it
- Screen: yes
- REQ-5.a: Given two recruiters editing the same position and the first has saved, when the second saves, then nothing changes, the page says someone else changed the position, and it offers to load the new values.
- REQ-5.b: Given a refused save, when the person loads the new values, then the form shows the first person's values, and a new save with their own change succeeds.
- REQ-5.c: Given a recruiter is editing a position and an admin renames one of its skills, when the recruiter saves, then the save succeeds and the position shows the new skill name.

### REQ-6: List positions
Recruiters, delivery managers and admins can see a list of positions. At first it shows all statuses, newest date opened first, 50 positions per page.
- Source: 00-request.md, "List positions, filter by status, skill and location, open one, add and edit."
- Source: 00-request.md, "Recruiters keep the open positions; delivery managers look at them."
- Source: 00-answers.md, "all statuses shown at first; newest date opened first."
- Source: 00-answers.md, "50 positions per page."
- Suggested: each entry in the list shows code name, title, skills, location, status and date opened
- Suggested: positions with the same date opened are listed with the one added last first
- Suggested: all three roles reach the list by a "Positions" link on the home page and in the top bar
- Suggested: the list works on screens 360 px and wider without sideways scrolling, and long values wrap
- Suggested: the old "Member" role has no access to positions or skills
- Screen: yes
- REQ-6.a: Given 60 positions, when a delivery manager opens the list, then they see the 50 with the newest date opened and can go to a second page with the other 10.
- REQ-6.b: Given no positions, when a user opens the list, then the page says there are no positions yet.
- REQ-6.c: Given no connection, when a user open

(Cut here. It was longer.)
