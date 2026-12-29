# Earlier work on Room Booking

## Book meeting rooms in the office

### Decisions

- 1. One container serves both the screens and the calls: The build puts the finished React files into the Spring Boot application. One container behind the load balancer serves the pages and answers the calls, under one address. The database stays separate, on Amazon RDS.
- 2. Flyway runs each database change exactly once: Flyway is part of the Spring Boot application and runs when the app starts. Each change is a numbered SQL file, kept with the code. Flyway notes in a small table of its own which files have run, and skips those. The builder takes the version that fits our Spring Boot version from the official project pages.
- 3. The database itself refuses overlapping bookings, with btree_gist: The first database change switches on `btree_gist` and creates the rule `booking_no_overlap` on the table `booking`. It covers the room and the time from start to end, for bookings that aren't cancelled. The app keeps its lock. It shows a refusal by this rule as "taken".

### Requirements

### REQ-1: Sign in
Staff and the office manager sign in before they see anything in the app. The app is called Room Booking.
- Source: 00-request.md, "Staff sign in"
- Source: 00-request.md, "The app's name is Room Booking."
- Suggested: people sign in with their email address and password
- Suggested: a signed-in person can sign out, so that the next person on a shared device can't act as them
- Screen: yes
- REQ-1.a: Given an active account, when the person enters its email address and password, then they are signed in and see today's rooms on a page named Room Booking.
- REQ-1.b: Given a wrong password or an unknown email address, when someone tries to sign in, then they stay signed out and see "Email or password is wrong".
- REQ-1.c: Given someone who is not signed in, when they open any page of the app, then they see only the sign-in page, with no room or booking data.
- REQ-1.d: Given a signed-in person, when they sign out and then go back or open a page of the app, then they see only the sign-in page, with no room, booking or account data.

### REQ-2: Add a person
The office manager adds each person and gives them a first password. Nobody can sign up on their own.
- Source: 00-answers.md, "The office manager adds each person and gives them a first password; no self sign-up"
- Suggested: one office manager account is ready when the app is first set up, and every account added in the app is a staff account
- Suggested: an account has a name, an email address and a password of at least 8 characters, and two active accounts can't share an email address
- Suggested: the manager gives the password to the person outside the app
- Screen: yes
- REQ-2.a: Given the signed-in manager, when they add a name, a new email address and a password of 8 characters, then that person can sign in with them.
- REQ-2.b: Given an active account with that email address, when the manager adds it again, then no account is made and the screen says the email address is already used.
- REQ-2.c: Given an empty name, an empty email address or a password of 7 characters, when the manager saves, then no account is made and the screen says what is wrong.
- REQ-2.d: Given a staff member or someone not signed in, when they try to add a person, then it is refused.

### REQ-3: Switch off an account
The office manager can switch off the account of someone who leaves. Its future bookings are cancelled.
- Source: 00-answers.md, "The manager can switch off an account, cancelling its future bookings"
- Suggested: before switching off, the manager is shown how many bookings will be cancelled and confirms
- Suggested: a switched-off person is signed out at their next action, and their past and already started bookings are kept
- Suggested: switching off can't be undone, but the same email address can be used for a new account, and cancelled bookings don't come back
- Suggested: the manager can't switch off their own account
- Screen: yes
- REQ-3.a: Given a person with 2 future bookings, when the manager switches off the account and confirms "2 bookings will be cancelled", then both times are free and the person can't sign in.
- REQ-3.b: Given the confirmation is shown, when the manager does not confirm, then the account stays active and no booking changes.
- REQ-3.c: Given a switched-off person who is still signed in, when they try to book, then nothing is booked and they see the sign-in page.
- REQ-3.d: Given a staff member, when they try to switch off an account, or the manager tries to switch off their own, then it is refused.

### REQ-4: Set a new password
The office manager can set a new password for someone who forgot theirs.
- Source: 00-answers.md, "or set a new password"
- Suggested: a new password has at least 8 characters, and the person is signed out wherever they were signed in
- Screen: yes
- REQ-4.a: Given an active account, when the manager sets a new password, then the person can sign in with the new one and not with the old one.
- REQ-4.b: Given a new password of 7 characters, when the manager saves, then the old password still works and the screen says why.
- REQ-4.c: Given a staff member, when they try to set another person's password, then it is refused.

### REQ-5: See rooms for a day
A signed-in person picks a day and sees every room with its size, its booked times and its free times between 08:00 and 20:00. Sizes are information only.
- Source: 00-request.md, "see the rooms and their free times for a day"
- Source: sources/S1.md, "There are three rooms: Neem for 4 people, Tulsi for 8 people, Banyan for 20 people."
- Source: sources/S1.md, "between 08:00 and 20:00"
- Source: 00-answers.md, "Only shown"
- Source: 00-answers.md, "All seven days; today (only times not yet started) and the next 14 days"
- Suggested: the screen opens on today, and only today and the next 14 days can be picked
- Screen: yes
- REQ-5.a: Given the app as first set up, when a person opens a day, then they see Neem (4 people), Tulsi (8 people) and Banyan (20 people), each free from 08:00 to 20:00.
- REQ-5.b: Given Tulsi is booked 10:00 to 11:00, when a person opens that day, then 10:00 to 11:00 shows as booked and the rest of 08:00 to 20:00 as free.
- REQ-5.c: Given it is 10:15 today, when a person opens today, then times that start at 10:00 or earlier can't be booked.
- REQ-5.d: Given there are no rooms, when a person opens a day, then the screen says "No rooms yet".
- REQ-5.e: Given the connection is lost, when a person picks another day, then the screen says the day could not be loaded and does not show the rooms as free.

### REQ-6: See who booked
Everyone who has signed in sees who booked a room, with the booking's title.
- Source: sources/S1.md, "Everyone who has signed in can see who booked a room."
- Suggested: the title is shown to everyone signed in, next to the name
- Screen: yes
- REQ-6.a: Given a colleague booked Neem with the title "Team stand-up", when a signed-in person opens that day, then they see the colleague's name and the title on that time.
- REQ-6.b: Given someone who is not signed in, when they open that day's address, then they see the sign-in page and no names or titles.

### REQ-7: Book a room
A signed-in person books a room by picking the day, start and end, and giving a short title. Times go in steps of 30 minutes between 08:00 and 20:00.
- Source: 00-request.md, "and book one"
- Source: sources/S1.md, "Rooms are booked in steps of 30 minutes, between 08:00 and 20:00."
- Source: sources/S1.md, "A booking needs a short title, such as Team stand-up."
- Suggested: a title has 1 to 100 characters, and spaces alone don't count
- Suggested: one person may book two different rooms for the same time
- Screen: yes
- REQ-7.a: Given Neem is free tomorrow, when a person books 09:00 to 10:00 with the title "Team stand-up", then the booking appears on that day under their name.
- REQ-7.b: Given an empty title, a title o

(Cut here. It was longer.)

## Room Booking: screens in rooms, longer bookings for the manager

### Requirements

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

### REQ-9: Local

(Cut here. It was longer.)
