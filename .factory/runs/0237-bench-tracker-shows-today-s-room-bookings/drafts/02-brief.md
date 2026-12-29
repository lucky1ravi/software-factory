# Today's room bookings in Bench Tracker

## Goal
Bench Tracker users see today's room bookings on a new page. Room Booking provides the list to other apps, protected by a secret key for each calling app.

## What we know
- [Room Booking] It can't answer calls from other apps yet.
- [Room Booking] Calls go under /api/apps/, with a secret key for each calling app.
- [Room Booking] Everyone signed in there already sees bookers' names and titles. Days and times are India time. Its data is made up.
- [Bench Tracker] It gets a new page. Its screens are meant for 360 px and wider.

## Decisions
1. [Both] Calls: "Bench Tracker's code has it: copy how it works there".
2. [Both] Each booking shows room, start, end, title and booker's name.
3. [Both] All of today's bookings (India time) that aren't cancelled, ended ones too, earliest first, then by room name.
4. [Bench Tracker] The page "Today's rooms" is for admin, recruiter and delivery manager.
5. [Both] Whoever runs the apps puts a random key of 32 or more characters in both apps' private settings; no screen; a change needs a restart; no key means refused; keys are never logged or sent to a browser.
6. [Bench Tracker] The list is updated when the page is opened or reloaded.
7. [Bench Tracker] "No bookings today" when empty; "Today's bookings can't be loaded" after 5 seconds or a refusal, with no old list.
8. [Room Booking] Each call is recorded (time, calling app, result) for one year, not which person looked.
9. [Room Booking] One line when booking says that name and title also show in Bench Tracker.
10. [Both] Left out: booking or cancelling from Bench Tracker, other days, filters, download, storing the bookings in Bench Tracker.
