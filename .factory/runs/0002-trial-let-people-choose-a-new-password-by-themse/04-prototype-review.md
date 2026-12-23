# Review of the prototype

## Issues

### 1. Suggestion: "Cancel token" is on only one of the two tickets
- About: REQ-8
- Screen: ticket, ticket-elsewhere
- Problem: The same ticket has the button only when the password was changed elsewhere, so it looks as if the change adds it.
- Fix: Use an action for REQ-8.a that both tickets show, or say in a dashed box that the button is there to try the logout.

### 2. Suggestion: A failed email shows up in the mailbox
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
