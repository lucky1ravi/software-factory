# Room Booking

## Goal
Office staff can see when meeting rooms are free and book one, without two bookings of a room ever overlapping. An office manager looks after the rooms and can cancel any booking.

## Users
- Staff member: signs in, sees the rooms and their bookings, books a room and cancels their own bookings.
- Office manager: does what staff do, and also looks after rooms and accounts and can cancel any booking.

## Requirements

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
- REQ-7.b: Given an empty title, a title of 101 characters, an end not after the start, or a time outside 08:00 to 20:00 or off the 30-minute steps, when the person tries to book, then nothing is booked and the screen says why.
- REQ-7.c: Given the connection is lost, when the person tries to book, then the screen does not say it is booked and says to check and try again.

### REQ-8: No overlapping bookings
Two bookings of the same room never overlap.
- Source: 00-request.md, "Two bookings of the same room must never overlap."
- Screen: yes
- REQ-8.a: Given Tulsi is booked 10:00 to 11:00, when someone tries to book Tulsi 10:30 to 11:30, then nothing is booked and the screen says the time is taken.
- REQ-8.b: Given Tulsi is booked 10:00 to 11:00, when someone books Tulsi 11:00 to 12:00, then the booking is made.
- REQ-8.c: Given two people see the same free time, when both book it at the same moment, then exactly one booking is made and the other person is told the time is taken.
- REQ-8.d: Given a person presses the book button twice, when both presses arrive, then there is only one booking.

### REQ-9: Longest booking
One booking is at most 2 hours long. This applies to the office manager too.
- Source: sources/S1.md, "One booking is at most 2 hours long."
- Source: 00-answers.md, "Yes, the same limits for everyone"
- Screen: yes
- REQ-9.a: Given a free room, when a person books 2 hours, then the booking is made.
- REQ-9.b: Given a free room, when a staff member or the manager tries to book 2 hours 30 minutes, then nothing is booked and the screen says the limit is 2 hours.

### REQ-10: At most 3 bookings to come
One person has at most 3 bookings still to come. A booking counts until it ends or is cancelled. This applies to the office manager too.
- Source: sources/S1.md, "One person has at most 3 bookings still to come."
- Source: 00-answers.md, "When it ends or is cancelled"
- Source: 00-answers.md, "Yes, the same limits for everyone"
- Screen: yes
- REQ-10.a: Given a person with 3 bookings that have not ended, when they try to make a fourth, then nothing is booked and the screen says the limit is 3.
- REQ-10.b: Given a person with 3 bookings, when one of them ends or is cancelled, then they can make one new booking.
- REQ-10.c: Given a person with 2 bookings, when they send two new bookings at the same moment, then only one is made.

### REQ-11: Days that can be booked
A booking can be made for any of the seven weekdays, for today at a time not yet started, or for one of the next 14 days. This applies to the office manager too.
- Source: sources/S1.md, "A booking can be made up to 14 days ahead."
- Source: 00-answers.md, "All seven days; today (only times not yet started) and the next 14 days"
- Source: 00-answers.md, "Yes, the same limits for everyone"
- Screen: yes
- REQ-11.a: Given a free room on the 14th day after today, a Sunday included, when a person books it, then the booking is made.
- REQ-11.b: Given the 15th day after today, or a time today that has already started, when a person or the manager tries to book it, then nothing is booked and the screen says why.

### REQ-12: Office time
All times and days in the app are India time (IST).
- Source: 00-answers.md, "India time (IST)"
- Screen: yes
- REQ-12.a: Given a device set to another time zone, when a person opens a day with a booking at 10:00 IST, then it shows as 10:00.
- REQ-12.b: Given a device set to another time zone and it is 10:15 IST, when a person tries to book today's 10:00, then nothing is booked.

### REQ-13: My bookings
A person has a "My bookings" screen with their own bookings.
- Source: 00-answers.md, "screen marks it as cancelled; no email"
- Suggested: it lists the person's bookings for today and later days, earliest first, with room, day, time and title
- Screen: yes
- REQ-13.a: Given a person with bookings in two rooms, when they open "My bookings", then they see both, earliest first, and nobody else's.
- REQ-13.b: Given a person with no bookings for today or later, when they open "My bookings", then the screen says "You have no bookings".

### REQ-14: Cancel your own booking
A person can cancel their own booking until it starts. The time is then free.
- Source: 00-request.md, "People can cancel their own bookings."
- Source: 00-answers.md, "Until it starts"
- Screen: yes
- REQ-14.a: Given a person's booking that starts tomorrow, when they cancel it, then it shows as cancelled and the time is free for anyone.
- REQ-14.b: Given a booking that has started, when its owner tries to cancel it, then it stays and the screen says why.
- REQ-14.c: Given another person's booking, when a staff member tries to cancel it, then it is refused and the booking stays.
- REQ-14.d: Given a booking already cancelled, when it is cancelled again from an old screen, then nothing else changes and the screen says it is cancelled.

### REQ-15: Manager cancels any booking
The office manager can cancel any person's booking until it starts.
- Source: 00-request.md, "can cancel any booking"
- Source: 00-answers.md, "Until it starts"
- Screen: yes
- REQ-15.a: Given a staff member's booking that starts tomorrow, when the manager cancels it, then the time is free for anyone.
- REQ-15.b: Given a booking that has started, when the manager tries to cancel it, then it stays and the screen says why.

### REQ-16: Show cancellations to the owner
A booking that the manager cancelled, directly or by removing a room, is marked as cancelled on its owner's "My bookings" screen. No email is sent.
- Source: 00-answers.md, "screen marks it as cancelled; no email"
- Suggested: a cancelled booking stays listed, marked as cancelled, until its day has passed
- Screen: yes
- REQ-16.a: Given the manager cancelled a person's booking, when that person opens "My bookings", then the booking is marked as cancelled, and no email was sent.
- REQ-16.b: Given the manager removed a room in which a person had a future booking, when that person opens "My bookings", then the booking shows the room's name and is marked as cancelled.

### REQ-17: Add a room
The office manager adds a room with its name and the number of people it is for.
- Source: 00-request.md, "An office manager adds and removes rooms"
- Suggested: the size is a whole number of 1 or more, and two rooms in use can't have the same name
- Screen: yes
- REQ-17.a: Given the signed-in manager, when they add a room with a new name and the size 6, then everyone sees it in the day view and can book it.
- REQ-17.b: Given an empty name, a name already in use or the size 0, when the manager saves, then no room is added and the screen says why.
- REQ-17.c: Given a staff member, when they try to add a room, then it is refused.

### REQ-18: Remove a room
The office manager removes a room. If it has future bookings, the manager is shown how many and confirms, and they are cancelled. Past bookings are kept.
- Source: 00-request.md, "An office manager adds and removes rooms"
- Source: 00-answers.md, "The manager is shown how many, confirms, and they are cancelled; past bookings are kept"
- Suggested: the manager also confirms when there are no future bookings
- Suggested: a booking that is going on when its room is removed is left to run and is not cancelled
- Suggested: a removal can't be undone; the manager adds the room again and people book again
- Screen: yes
- REQ-18.a: Given a room with 3 future bookings, when the manager removes it and confirms "3 bookings will be cancelled", then the room is gone from the day view and the 3 are cancelled.
- REQ-18.b: Given the confirmation is shown, when the manager does not confirm, then the room and its bookings stay.
- REQ-18.c: Given a room with past bookings, when the manager removes it, then those bookings are still stored with the room, person, time and title.
- REQ-18.d: Given a person still sees a removed room on an old screen, when they try to book it, then nothing is booked and the screen says the room was removed.
- REQ-18.e: Given a staff member, when they try to remove a room, then it is refused.

### REQ-19: Phone and laptop
Everything in the app works on a phone and on a laptop.
- Source: 00-request.md, "It must work on a phone and on a laptop."
- Suggested: screens from 360 pixels wide (phone) to 1366 pixels and more (laptop) need no sideways scrolling of the page
- Screen: yes
- REQ-19.a: Given a screen 360 pixels wide, when a person signs in, views a day, books and cancels, then each step can be done without sideways scrolling of the page.
- REQ-19.b: Given a screen 1366 pixels wide, when the manager adds a room, removes a room and adds a person, then each step can be done without sideways scrolling of the page.

## Must stay the same
- Nothing: this is a new app.

## Out of scope
- People signing up on their own.
- Emails or other messages about bookings, cancellations or passwords.
- Asking how many people are coming, or refusing a room that is too small.
- Other limits for the office manager.
- Real office or personal data: this is a test app with made-up data.

## Later
- People changing their own password.
- A pause after several wrong sign-in tries.
- Switching an account back on.
- Changing a room's name or size.
- Changing a booking without cancelling it.

## Changes
- REQ-1, Later (review issue 1): moved sign-out from "Later" into REQ-1 as a "Suggested" line, and added check REQ-1.d that only the sign-in page shows after signing out, also after going back.
