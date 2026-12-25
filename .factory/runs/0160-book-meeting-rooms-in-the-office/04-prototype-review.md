# Review of the prototype

## Issues

### 1. Blocker: Started and finished bookings still have a "Cancel" button
- About: REQ-14, REQ-15
- Screen: mine, mgr-day
- Problem: At 10:15, "Sprint check-in" (10:00–11:00) has "Cancel" on the owner's "My bookings", and the manager also gets it there and on "Payroll wrap-up" (08:00–09:00), which has ended. Both requirements allow cancelling only until a booking starts, and the page itself says so.
- Fix: For a started or finished booking, replace the button by a short text such as "Started, can't be cancelled", for the owner and the manager.

### 2. Should fix: On a phone, the answer to "Add person" and "Add room" appears out of view
- About: REQ-2, REQ-17, REQ-19
- Screen: people, people-error, rooms
- Problem: The message stands at the top of the page, while the form stands below the whole list. On a phone, the message "That email address is already used" is more than a screen above the button, so pressing it seems to do nothing.
- Fix: Show the error and success messages of these two forms right by their button, or bring the message into view.

### 3. Should fix: The menu on a phone is a tall, ragged column
- About: REQ-19
- Screen: day, mine, mgr-day, mgr-mine, rooms, people
- Problem: The menu items stack one under another beside the app name, with uneven indents, and "Manage rooms" breaks in two. For the manager, the header takes about a third of the phone screen and looks unfinished.
- Fix: On narrow screens, give the menu its own full-width row under the app name, with the items side by side.

### 4. Should fix: After "Sign out", the email and password are filled in again
- About: REQ-1
- Screen: signin
- Problem: After signing out, the form holds Priya's email and password, so one press on "Sign in" opens her account again. A client would ask about this, because signing out is there to protect a shared device.
- Fix: Leave both fields empty after "Sign out", and fill in the sample sign-in only when the screen is opened from the screen list.

### 5. Suggestion: "Before 10:30" overlaps the bookings listed under it
- About: REQ-5
- Screen: day, mgr-day
- Problem: The row "Before 10:30, can't be booked" is followed by bookings at 08:00 and 10:00, which reads as a contradiction.
- Fix: Word the row as "No new bookings before 10:30 today".

### 6. Suggestion: A long email address breaks in the middle of its ending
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
