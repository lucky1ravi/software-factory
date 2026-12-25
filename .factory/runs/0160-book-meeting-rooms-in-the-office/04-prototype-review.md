# Review of the prototype

## Issues

### 1. Suggestion: After a change of account, "Back" can show a manager page to staff
- About: REQ-2, REQ-3, REQ-4
- Screen: people, rooms
- Problem: Found by reading the code, not by playing it: if the manager signs out, a staff member signs in and presses "Back" until the address is the manager's "People" or "Manage rooms", the page is drawn for them, because only the sign-in is checked and not the role.
- Fix: Show the "no-access" screen when someone who isn't the manager reaches a manager screen this way.

### 2. Suggestion: "Book Tulsi" today proposes a time that is partly taken
- About: REQ-7, REQ-8
- Screen: day, book
- Problem: From the code, the dialog opens with 10:30 to 11:30, while Tulsi is booked from 11:00, so keeping the proposed times ends in "That time is taken".
- Fix: Propose an end no later than the start of the next booking.

### 3. Suggestion: A long email address still breaks in the middle of its ending
- About: REQ-19
- Screen: people, people-error
- Problem: On a phone, "example.com" is split into "example.c" and "om".
- Fix: Let the address break before the "@".

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| signin | in | REQ-1, REQ-2 |
| signin-wrong | in | REQ-1.b |
| day | in | REQ-5, REQ-6 |
| day-empty | in | REQ-5.d |
| day-failed | in | REQ-5.e |
| book | in | REQ-7 |
| book-taken | in | REQ-8 |
| book-limit | in | REQ-10 |
| book-failed | in | REQ-7.c |
| book-removed | in | REQ-18.d |
| mine | in | REQ-13, REQ-14, REQ-16 |
| mine-empty | in | REQ-13.b |
| no-access | in | The refusals in REQ-2.d, REQ-3.d, REQ-4.c, REQ-17.c and REQ-18.e |
| mgr-day | in | REQ-15 |
| mgr-mine | in | REQ-13, REQ-14 |
| rooms | in | REQ-17, REQ-18 |
| room-remove | in | REQ-18 |
| people | in | REQ-2, REQ-3, REQ-4 |
| people-error | in | REQ-2.b |
| person-off | in | REQ-3 |
