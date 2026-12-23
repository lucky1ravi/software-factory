# Review of the prototype

## Issues

### 1. Should fix: The old password still works after the change
- About: REQ-7, REQ-8
- Screen: changed, login, staff-login
- Problem: Opened from the menu, "changed" says "Log in with your new password", but the box below offers "old-password", and that logs you in. The same happens on the login page after "Cancel token" or "Complete" on the "password changed elsewhere" screens. REQ-7.a says that the old password no longer works.
- Fix: When "changed", "ticket-elsewhere" or "counter" is opened from the menu, give the sample account a new password, so that the box shows it and the old one is refused.

### 2. Should fix: A completed customer is back in the queue
- About: REQ-9
- Screen: counter-after
- Problem: After logging in again, click "Call next" and then "Complete". A-57 stands at place 1 again, with "A-57 is waiting again, at the same place as before", although the visit was completed. REQ-9 returns the customer only after a password change with a link.
- Fix: After a normal "Complete", take A-57 off the list and leave out the sentence. Show both only after a password change.

### 3. Should fix: After "Logout", the counter still serves A-57
- About: REQ-9
- Screen: counter, counter-after
- Problem: On "My counter: password changed elsewhere", click "Logout" and log in again. The counter still shows "Being served: Anna Berg". REQ-9.a says that A-57 is waiting again after the password change. Only "Complete" shows this correctly.
- Fix: Let "Logout" on this screen put A-57 back at place 1 too, as "Complete" does.

### 4. Suggestion: "Cancel token" is on only one of the two tickets
- About: REQ-8
- Screen: ticket, ticket-elsewhere
- Problem: The same ticket has the button only when the password was changed elsewhere, so it looks as if the change adds it.
- Fix: Use an action for REQ-8.a that both tickets show, or say in a dashed box that the button is there to try the logout.

### 5. Suggestion: A failed email shows up in the mailbox
- About: REQ-13
- Screen: sent-failed, mail
- Problem: After "sending failed", ask again and open the email. The mailbox also shows an "Older email" from 10:09, although the first one was never sent.
- Fix: Show the older email only if an earlier one was really sent.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| login | in | REQ-1: people start from the login page |
| ask | in | REQ-1, REQ-12 |
| ask-invalid | in | REQ-1.c |
| email-off | in | REQ-12.a |
| sent | in | REQ-1.a, REQ-5 |
| sent-unknown | in | REQ-2, REQ-3 |
| sent-limit | in | REQ-4.b |
| sent-failed | in | REQ-13 |
| mail | in | REQ-1, REQ-6: a walkthrough aid that shows the link |
| choose | in | REQ-7 |
| choose-differ | in | REQ-7.b, REQ-8.c |
| choose-rule | in | REQ-7.c, REQ-8.c |
| link-dead | in | REQ-3.b, REQ-5, REQ-6.b |
| changed | in | REQ-7.a, REQ-8.b |
| ticket | in | REQ-9: the customer keeps their place |
| ticket-elsewhere | in | REQ-8.a |
| staff-login | in | REQ-1.b |
| counter | in | REQ-8.a, REQ-9 |
| counter-after | in | REQ-9.a |
| admin-home | in | REQ-1.b, REQ-8: where an admin arrives after login |
