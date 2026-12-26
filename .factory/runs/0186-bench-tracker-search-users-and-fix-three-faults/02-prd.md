# Bench Tracker: user search and three fixes

## Goal
Admins find a user by part of a name or email. People on phones, people signing in with a temporary password and admins deactivating someone no longer hit three faults.

## Users
- Admin: searches the user list and deactivates users after confirming.
- Recruiter, delivery manager, admin: sign in with the corrected order and see pages that don't scroll sideways.

## Requirements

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
- REQ-7.f: Given a right code was entered more than 10 minutes ago, when the user saves a new password, then it is not saved and they have to sign in again.
- REQ-7.g: Given a right code was entered, when an admin deactivates the user before the new password is saved, then the new password is not saved and the user is not signed in.
- REQ-7.h: Given a right code was entered, when the user tries to save a new password of 11 or 129 characters, or the temporary password again, then it is refused and they stay on the new-password step, and an allowed one saved within the 10-minute limit signs them in without another code.

### REQ-8: Use a recovery code before the new password
A user with a temporary password and an authenticator may give a recovery code instead of the authenticator code, and is then asked for the new password. The recovery code is spent even if the user stops there. The temporary password stays until a new one is saved.
- Source: 00-answers.md, "may a recovery code take the place of the authenticator code, also before the new password?"
- Source: 00-answers.md, "A used recovery code would be spent even if the person then stops, and the temporary password stays until a new one is saved."
- Source: 00-answers.md, "Use your suggested answers."
- Suggested: after a recovery code, a refused new password leaves the user on the new-password step, where an allowed one can be saved without another code within the 10-minute limit
- Screen: yes
- REQ-8.a: Given that user is at the code step, when they choose "I don't have my phone" and enter an unused recovery code, then they are asked for the new password, and after saving it they are signed in.
- REQ-8.b: Given that user entered an unused recovery code, when they stop before saving a new password, then that recovery code is refused from then on and the temporary password still works.
- REQ-8.c: Given that user is at the code step, when they enter a wrong or already used recovery code, then they are not asked for a new password, and the try counts towards the lock, as today.
- REQ-8.d: Given that user entered an unused recovery code, when their new password is refused and they then save an allowed one within the 10-minute limit, then they are signed in without spending a second recovery code.

### REQ-9: Confirm before deactivating
Pressing Deactivate in the user list first shows "Deactivate <name>? They will be signed out and can't sign in until reactivated." with the buttons "Cancel" and "Deactivate". Only the confirmation's "Deactivate" button deactivates the user.
- Source: 00-request.md, "Deactivate in the user list happens at once. It must first ask"
- Source: 00-answers.md, "Deactivate <name>? They will be signed out and can't sign in until reactivated."
- Source: 00-answers.md, "Use your suggested answers."
- Suggested: after Cancel or Deactivate the search text and the matching list stay as they were
- Screen: yes
- REQ-9.a: Given an active user "Asha Rao", when the admin presses Deactivate in her row, then the confirmation with her name is shown and she is still active and signed in.
- REQ-9.b: Given the confirmation is shown, when the admin presses "Deactivate", then she is shown as Deactivated, her sessions end and the change log gets one status entry.
- REQ-9.c: Given the confirmation is shown, when the admin presses "Cancel", then it closes, she stays active and the change log gets no entry.
- REQ-9.d: Given the confirmation is shown, when the admin presses "Deactivate" twice in a row, then she is deactivated once and the change log gets one status entry.
- REQ-9.e: Given the confirmation is shown and the connection is lost, when the admin presses "Deactivate", then the page says that saving failed and she stays active.
- REQ-9.f: Given two active admins who each have the other's confirmation open, when both press "Deactivate", then only one is deactivated and at least one active admin remains.
- REQ-9.g: Given the admin searched "asha", when they press "Cancel" or "Deactivate" in the confirmation, then the box still holds "asha" and the list still shows the matching users.

## Must stay the same
- Everything that works today keeps working (00-request.md).
- Existing users, passwords, authenticator set-ups, recovery codes and history stay as they are.
- A user with a temporary password and no authenticator (new, or reset) is still asked for the new password first, then sets up the authenticator.
- A user without a temporary password still signs in with password, then code or recovery code.
- Sign-in rules: password length 12 to 128 and different from the temporary one, no code works twice, the lock after 5 wrong tries, the same message for every refused password step.
- Password reset by email and company sign-in, where set up, work as today.
- Deactivate is not offered for oneself; at least one active admin always remains; reactivation works as today.
- Only admins see and download the user list, and a company never sees another's data (P6).
- Every change of a user is still recorded in the change log (P6).
- No new personal data is collected or stored (P1).
- Tests and examples use invented people only (P10).

## Out of scope
- Search or filters on any other page, such as the Change log.
- Search by role or status.
- Ignoring accents, or matching several words in any order.
- A CSV of only the users shown.
- Confirmations for actions other than Deactivate.
- Screens narrower than 360 px.
- Comparing with the approved prototype: it is not in the files, so the confirmation text above is what counts.

## Later
- Matching that ignores accents, so "Jose" finds "José".

## Changes
- REQ-7: removed the source line that named product-plan.md, which a requirement can't come from. The requirement rests on the request; its checks are unchanged, since REQ-7.d checks that the code really comes first.
- REQ-6: added a "Suggested" line that the rule covers displayed text, while input fields and the closed "changed by" filter may show part of a long value without sideways scroll; added REQ-6.d.
- REQ-7, REQ-8: added "Suggested" lines that a refused new password keeps the person on the new-password step, with no second code within the 10-minute limit; added REQ-7.h and REQ-8.d.
