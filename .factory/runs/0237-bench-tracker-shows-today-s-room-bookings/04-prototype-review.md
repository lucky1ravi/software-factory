# Review of the prototype

## Issues

### 1. Suggestion: [Room Booking] The manager's Rooms page has no "Cancel" buttons
- About: REQ-8
- Screen: rooms-manager
- Problem: In the app the office manager has "Cancel" on every booking that hasn't started, and here there is none. The notes say the buttons stay, but someone who only clicks through may think they are being removed.
- Fix: Show "Cancel" as plain text beside the bookings that haven't started, as is done for the other parts of the app that don't work here.

### 2. Suggestion: [Bench Tracker] The top bar shows an email address
- About: REQ-9
- Screen: home, today
- Problem: The map of the app says "Home and top bar: name and role", but the top bar of the page shows an email address. The same top bar is on all Bench Tracker screens.
- Fix: Show the person's name and role in the Bench Tracker top bar.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| home | in | [Bench Tracker] REQ-9 (link on Home and in the top bar), REQ-10 |
| today | in | [Bench Tracker] REQ-9, REQ-10, REQ-11 |
| today-empty | in | [Bench Tracker] REQ-12 |
| today-failed | in | [Bench Tracker] REQ-13 |
| today-long | in | [Bench Tracker] REQ-9.c, REQ-9.d, REQ-9.e |
| home-dm | in | [Bench Tracker] REQ-9, REQ-10 |
| today-dm | in | [Bench Tracker] REQ-10.a |
| home-admin | in | [Bench Tracker] REQ-9, REQ-10 |
| today-admin | in | [Bench Tracker] REQ-10 |
| home-member | in | [Bench Tracker] REQ-10.b: no link |
| today-member | in | [Bench Tracker] REQ-10.b: "You can't open this page" |
| rooms | in | [Room Booking] Existing page, the way to the Book dialog of REQ-8 |
| book | in | [Room Booking] REQ-8.a |
| book-limit | in | [Room Booking] REQ-8.b |
| rooms-manager | in | [Room Booking] Existing page, the way to the manager's Book dialog of REQ-8 |
| book-manager | in | [Room Booking] REQ-8.a |
