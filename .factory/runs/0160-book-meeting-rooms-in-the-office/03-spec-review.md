# Review of the requirements

## Issues

### 1. Should fix: Nobody can sign out
- About: REQ-1, Later
- Line: 02-prd.md, "A sign-out button, useful on a shared computer."
- Line: 00-request.md, "Staff sign in"
- Problem: Sign-out is put off to later, so on a shared laptop or a borrowed phone the next person can book and cancel as the one before, and as the manager this includes cancelling any booking and managing accounts.
- Fix: Move sign-out from "Later" into REQ-1 on a "Suggested" line, with a check that after signing out the person sees only the sign-in page, also after going back.

### 2. Suggestion: A room that is removed and added again can be double-used
- About: REQ-18, REQ-8
- Line: 02-prd.md, "a booking that is going on when its room is removed is left to run and is not cancelled"
- Line: 02-prd.md, "the manager adds the room again and people book again"
- Problem: If the room is added again while that booking still runs, the new entry shows the same real room as free for the rest of that time.
- Fix: Say on a "Suggested" line that a room name can't be used again until the old room's running booking has ended.

### 3. Suggestion: No check that staff can't see the list of accounts
- About: REQ-2
- Line: 02-prd.md, "when they try to add a person, then it is refused."
- Problem: Staff are refused the actions on accounts, but nothing says that they can't open a list of people and their email addresses.
- Fix: Add to REQ-2.d that staff can't open the screen that lists the accounts.

## Scope

| Requirement | Scope | Why |
| --- | --- | --- |
| REQ-1 | in | The request asks for sign-in and gives the app's name |
| REQ-2 | in | Accepted answer on how people get accounts |
| REQ-3 | in | Accepted answer on people who leave |
| REQ-4 | in | Accepted answer on forgotten passwords |
| REQ-5 | in | The request asks for rooms and free times for a day; the office rules give rooms and hours |
| REQ-6 | in | The office rules say who booked is visible |
| REQ-7 | in | The request asks for booking; the office rules give steps and title |
| REQ-8 | in | The request says bookings never overlap |
| REQ-9 | in | Office rules, and the accepted answer on the manager |
| REQ-10 | in | Office rules, and the accepted answers on counting and the manager |
| REQ-11 | in | Office rules, and the accepted answer on days |
| REQ-12 | in | Accepted answer on the time zone |
| REQ-13 | in | The accepted answer names the "My bookings" screen |
| REQ-14 | in | The request asks for cancelling own bookings |
| REQ-15 | in | The request says the manager can cancel any booking |
| REQ-16 | in | Accepted answer on how a person learns of a cancellation |
| REQ-17 | in | The request says the manager adds rooms |
| REQ-18 | in | The request says the manager removes rooms; accepted answer on future bookings |
| REQ-19 | in | The request asks for phone and laptop |
