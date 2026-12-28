# Room Booking: screens in rooms, longer bookings for the manager

## Goal
People signed in to Room Booking can see which rooms have a video screen and show only those, and the office manager can book up to 3 hours at once. The booking box says at once when the booking limit is reached, and running the app locally no longer asks for unused settings.

## Users
- Staff member: sees which rooms have a screen, filters for them, and books up to 2 hours at once.
- Office manager: all of that, plus says whether each room has a screen, and books up to 3 hours at once.
- Person running the app on their own computer: starts it without the two unused settings.

## Requirements

### REQ-1: Say whether a new room has a screen
The office manager says whether a room has a video screen when adding it.
- Source: 00-request.md, "The office manager sets this when adding a room"
- Suggested: the choice starts as no screen
- Screen: yes
- REQ-1.a: Given the office manager on Manage rooms, when they add a room and say that it has a screen, then the room is saved as having a screen.
- REQ-1.b: Given the office manager on Manage rooms, when they add a room and leave the screen choice as it is, then the room is saved as having no screen.
- REQ-1.c: Given a room name that a room in use already has, when the manager tries to add it with a screen, then no room is added or changed, and the page says why, as it does today.
- REQ-1.d: Given a signed-in staff member, when they try to add a room with a screen, then it is refused and no room is added.

### REQ-2: Change the screen of an existing room
The office manager can change whether an existing room has a video screen. The room's bookings stay, and nobody is told.
- Source: 00-request.md, "can change it for a room that already exists"
- Source: 00-answers.md, "They stay, and nobody is told"
- Suggested: only rooms in use can be changed, not removed rooms
- Screen: yes
- REQ-2.a: Given a room without a screen, when the office manager says that it has one, then the change is saved and Manage rooms shows "Video screen" on that room.
- REQ-2.b: Given a room with a screen and 2 bookings to come, when the office manager takes the screen off, then both bookings stay unchanged and no message about it is shown to the people who booked.
- REQ-2.c: Given a signed-in staff member, when they try to change a room's screen, then it is refused and the room stays as it was.
- REQ-2.d: Given a room that was removed after the manager opened Manage rooms, when the manager tries to change its screen, then nothing changes and the page says that it was not saved.
- REQ-2.e: Given a lost connection, when the manager changes a room's screen, then the page says that it was not saved and does not show the change as saved.

### REQ-3: Existing rooms start with no screen
Every room that exists when this change is released has no video screen until the office manager says otherwise.
- Source: 00-request.md, "Rooms that exist today start as having no screen."
- Screen: no
- REQ-3.a: Given rooms that exist before the release, when the release is done, then each has no screen, and its name, size and bookings are as before.
- REQ-3.b: Given the manager has given a room a screen after the release, when the app restarts, then the room still has a screen.

### REQ-4: Show which rooms have a screen
A room with a video screen shows "Video screen" on the Rooms and Manage rooms screens. A room without one shows nothing about it.
- Source: 00-request.md, "each room says whether it has a video screen"
- Source: 00-answers.md, "on the Rooms and Manage rooms screens; nothing on rooms without one"
- Screen: yes
- REQ-4.a: Given a room with a screen, when a signed-in person opens the Rooms screen, then that room shows "Video screen".
- REQ-4.b: Given a room with a screen, when the office manager opens Manage rooms, then that room shows "Video screen".
- REQ-4.c: Given a room without a screen, when it is shown on either screen, then it shows neither "Video screen" nor any "no screen" text.
- REQ-4.d: Given a person who is not signed in, when they try to get the rooms of a day, then they get no room data, including whether a room has a screen.

### REQ-5: Show only rooms with a screen
On the Rooms screen, anyone signed in can tick "Only rooms with a screen" to see only the rooms that have one.
- Source: 00-request.md, "On the Rooms screen, anyone can tick"
- Source: 00-answers.md, "No rooms with a screen"
- Suggested: if there are no rooms at all, the page says "No rooms yet", ticked or not
- Suggested: the tick and "Video screen" can be seen and used on a phone screen 360 px wide
- Screen: yes
- REQ-5.a: Given one room with a screen and one without, when a staff member or the manager ticks "Only rooms with a screen", then only the room with a screen is shown, with its bookings and free times as before.
- REQ-5.b: Given the box is ticked, when the person unticks it, then all rooms in use are shown again.
- REQ-5.c: Given rooms exist and none has a screen, when the person ticks the box, then the page says "No rooms with a screen".
- REQ-5.d: Given no rooms exist, when the person ticks the box, then the page says "No rooms yet".
- REQ-5.e: Given loading the rooms fails, when the box is ticked, then nothing is shown as free and the page does not say "No rooms with a screen".
- REQ-5.f: Given a screen 360 px wide, when the person opens the Rooms screen, then they can tick the box and read "Video screen" without scrolling sideways to reach them.

### REQ-6: How long the tick lasts
The tick stays while the person changes days. It is off again after a reload or after leaving the Rooms screen.
- Source: 00-answers.md, "Stays while changing days; off again after a reload or leaving the Rooms screen"
- Screen: yes
- REQ-6.a: Given the box is ticked, when the person picks another day, then the box stays ticked and only rooms with a screen are shown for that day.
- REQ-6.b: Given the box is ticked, when the person reloads the page, then the box is not ticked and all rooms in use are shown.
- REQ-6.c: Given the box is ticked, when the person goes to My bookings and back to Rooms, then the box is not ticked.

### REQ-7: The manager books up to 3 hours
The office manager may make one booking of up to 3 hours. Staff stay at 2 hours.
- Source: 00-request.md, "the office manager may book up to 3 hours at once. Staff stay at 2 hours."
- Screen: yes
- REQ-7.a: Given a free room, when the office manager books 10:00 to 13:00 on a later day, then the booking is made and shown with those times.
- REQ-7.b: Given a free room, when the office manager tries to book 10:00 to 13:30, then no booking is made.
- REQ-7.c: Given a free room, when a staff member tries to book 10:00 to 12:30, in the booking box or by a direct request to the app, then no booking is made.
- REQ-7.d: Given a free room, when a staff member books 10:00 to 12:00, then the booking is made.
- REQ-7.e: Given another booking from 12:00 to 13:00 in the room, when the manager tries to book 10:00 to 13:00, then no booking is made and the other one stays.
- REQ-7.f: Given the manager's 3-hour booking was made, when the identical booking is sent again, then there is still only one.

### REQ-8: Say at once that the booking limit is reached
When a person who already has 3 bookings to come opens the booking box, it says at once "You already have 3 bookings to come. Cancel one in My bookings to book another.", and Book can't be pressed.
- Source: 00-request.md, "The box should say so at once."
- Source: 00-answers.md, "You already have 3 bookings to come. Cancel one in My bookings to book another."
- Source: 00-answers.md, "Book can't be pressed"
- Screen: yes
- REQ-8.a: Given a staff member with 3 bookings to come, when they open the booking box, then it shows that message before anything is filled in, and Book can't be pressed.
- REQ-8.b: Given the office manager with 3 bookings to come, when they open the booking box, then the same message is shown and Book can't be pressed.
- REQ-8.c: Given a person with 2 bookings to come and any number of cancelled or ended ones, when they open the booking box, then the message is not shown and they can book.
- REQ-8.d: Given a person who had 3 bookings to come and cancelled one, when they open the booking box again, then the message is not shown and they can book.
- REQ-8.e: Given the box was opened with 2 bookings to come and a third was then made in another window, when the person presses Book, then the booking is refused as it is today.

### REQ-9: Local runs don't ask for unused settings
Running the app on your own computer does not ask for APP_SECRET_KEY or FIRST_COMPANY, and the local-run files no longer name them. Other unused settings and notes in those files are left as they are.
- Source: 00-request.md, "It should not ask for them."
- Source: 00-answers.md, "No, only APP_SECRET_KEY and FIRST_COMPANY"
- Suggested: a settings file of your own that still has the two lines does no harm
- Screen: no
- REQ-9.a: Given a fresh copy of the app and local settings without APP_SECRET_KEY and FIRST_COMPANY, when it is started on your own computer as described, then it starts and the office manager can sign in.
- REQ-9.b: Given the local-run files, when they are searched for APP_SECRET_KEY and FIRST_COMPANY, then neither is found.
- REQ-9.c: Given local settings that still contain both, when the app is started, then it starts as in REQ-9.a.
- REQ-9.d: Given local settings that lack a setting the app does use and requires today, when it is started, then it still asks for that setting.

## Must stay the same
- Everything that works today keeps working: sign in and out, the lock after wrong passwords, the day view, booking, cancelling, My bookings, Manage rooms and People.
- People, passwords, rooms and bookings, also cancelled ones, that exist today stay as they are.
- Staff book at most 2 hours at once.
- At most 3 bookings to come per person, for staff and manager alike; the app still refuses a fourth.
- Booking rules: steps of 30 minutes, 08:00 to 20:00, today to 14 days ahead, start later than now, no overlap in a room, title 1 to 100 characters.
- Only the office manager manages rooms and accounts. Signed out, no data is shown.
- No new personal data is collected (P1). Tests and examples use invented people only (P10).
- The AWS release still works after the local-run files change.

## Out of scope
- Cleaning up other unused things (12-character passwords, mail, company sign-in).
- Telling people who booked a room that its screen was taken off.
- Keeping the tick after a reload, or putting it in the page link.
- Changing a room's name or size, or changing an existing booking.
- Other room equipment than a video screen.
- Duties for personal data that the app does not meet today, such as a notice (P2), people's rights (P4), deletion dates (P5) and a record of changes (P6). This change does not add them; industry.md is an unchecked draft.

## Later
- Warn the manager how many bookings a room has before its screen is taken off.
- Remove the other unused settings and notes from the local-run files.
- Remember the tick on the device.
