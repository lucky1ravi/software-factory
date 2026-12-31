# Review of the prototype

## Issues

### 1. Should fix: A way the super admin stops offering is still promised to users
- About: REQ-49, REQ-24
- Screen: settings, plans
- Problem: After "Stop offering SMS", the switch goes, but "Reminder settings" still says "Now: 5 SMS and 5 WhatsApp reminders a day", keeps the "SMS a day" box and says the number is "Needed for SMS and WhatsApp", and the plan lines still list SMS reminders (worked out from `settingsView` and `limitsText`, not clicked). REQ-49 says a way not offered is hidden from users, and lesson L32 forbids a promise that isn't true. This is the rest of the earlier issue 1, whose other parts are solved.
- Fix: Leave a way that is not offered out of the daily limit box, the mobile number text and the plan lines, and hide the limit box and the number box when neither SMS nor WhatsApp is offered.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| list | in | REQ-5, REQ-6, REQ-7, REQ-51 |
| list-offline | in | REQ-29, REQ-30 |
| list-error | in | REQ-31 |
| plans | in | REQ-40 to REQ-45, REQ-48 |
| signin | in | REQ-2, REQ-3 |
| signup | in | REQ-1, REQ-25 |
| reset | in | REQ-4 |
| settings | in | REQ-21 to REQ-24 |
| account | in | REQ-27, REQ-28 |
| privacy | in | REQ-26 |
| task | in | REQ-8 to REQ-10, REQ-12, REQ-13, REQ-18 |
| shared-list | in | REQ-5, REQ-6, REQ-15, REQ-17 |
| shared-task | in | REQ-13, REQ-16 |
| a-signin | in | REQ-32 |
| a-home | in | REQ-33, REQ-44 |
| a-users | in | REQ-34 |
| a-user | in | REQ-34 to REQ-39 |
| a-plans | in | REQ-40, REQ-47 |
| a-messages | in | REQ-51, REQ-52 |
| a-settings | in | REQ-25, REQ-49 |
