# Review of the prototype

## Issues

### 1. Blocker: Words in the tables break in the middle
- About: REQ-11, REQ-22, REQ-31
- Screen: users, log
- Problem: On the laptop, every "Edit" button in the user list reads "Edi" with "t" on the next line, "Deactivated" reads "Deactivat / ed", and the change log shows "Authentic / ator". The user list looks broken.
- Fix: Stop buttons, status tags and short words from breaking (keep `overflow-wrap: anywhere` only for long emails and names), and give the Status and Action columns enough width.

### 2. Should fix: The result of an action on "Edit user" can be out of sight
- About: REQ-4, REQ-16, REQ-31
- Screen: user-edit
- Problem: The messages for "Set temporary password", "Reset authenticator" and "Deactivate user", errors included, appear at the top of the page, and the page doesn't move there. On a phone these buttons are far below it, so a tap seems to do nothing.
- Fix: Show each message next to the button that caused it, or scroll to the message.

### 3. Should fix: Number 10 of the recovery codes sticks out of its box on a phone
- About: REQ-3, REQ-31
- Screen: signin-codes
- Problem: On the phone, "10." lies across the dashed border and starts outside the box, while the other numbers are inside it.
- Fix: Widen the left space inside the list on small screens so that two-digit numbers fit.

### 4. Should fix: Emails on a phone break before the last letters
- About: REQ-11, REQ-31
- Screen: users
- Problem: In the phone view of the user list, several addresses read "amara.nwosu@example.co" with "m" alone on the next line.
- Fix: Give the value more width on phones, for example by putting each label above its value, or let an email break before the "@".

### 5. Should fix: The sample log shows an account being locked almost every day
- About: REQ-22
- Screen: log
- Problem: Most rows at the top of the first page are "System ... Locked for 15 minutes", one a day from 9 to 24 December. A client would ask whether people are locked out all the time, and the admin's own changes are hard to find among them.
- Fix: Keep two or three lock entries and fill the 120 with a mix of name, email, role and status changes.

### 6. Suggestion: The menu takes three rows on a phone
- About: REQ-31
- Screen: users, user-add, user-edit, log
- Problem: "Change log" drops to a second row of the menu, and the header fills much of the first view.
- Fix: Tighten the menu items so that all three fit in one row at 360 px.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| signin | in | REQ-1, REQ-30 |
| signin-failed | in | REQ-1, REQ-7 |
| signin-offline | in | REQ-31 |
| signin-code | in | REQ-2, REQ-3 |
| signin-password | in | REQ-8 |
| signin-setup | in | REQ-2 |
| signin-codes | in | REQ-3 |
| home | in | REQ-5, REQ-9 |
| signin-ended | in | REQ-4, REQ-6, REQ-17 |
| no-access | in | REQ-10 |
| admin-home | in | REQ-9, REQ-10 |
| users | in | REQ-11, REQ-19, REQ-25 |
| users-failed | in | REQ-11 |
| user-add | in | REQ-12 |
| user-add-offline | in | REQ-12, REQ-31 |
| user-edit | in | REQ-13 to REQ-17, REQ-4 |
| user-last-admin | in | REQ-18 |
| log | in | REQ-22, REQ-23, REQ-24 |
| log-empty | in | REQ-23 |
| log-failed | in | REQ-22, REQ-24 |
