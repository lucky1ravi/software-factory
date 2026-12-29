# Today's room bookings in Bench Tracker

## Goal
Bench Tracker's admins, recruiters and delivery managers see today's room bookings on a new page. Room Booking provides the list to other apps, protected by a secret key for each calling app.

## Users
- Admin, recruiter, delivery manager (Bench Tracker): look at today's room bookings.
- Staff member, office manager (Room Booking): book as before and are told that their name and title also show in Bench Tracker.
- Whoever runs the apps: sets, changes and removes the secret keys.

## Requirements

### REQ-1: [Room Booking] Answer calls from other apps
Room Booking answers calls from other apps under /api/apps/, with a secret key for each calling app, working the way these calls work in Bench Tracker's code.
- Source: 00-request.md, "calls under /api/apps/, with a secret key for each calling app"
- Source: 00-answers.md, "Bench Tracker's code has it: copy how it works there"
- Suggested: where Bench Tracker's code differs from a rule in this document about refusing calls or protecting keys, the rule here holds; if the code turns out to have no such calls, the team says so before building them
- Suggested: a signed-in Room Booking session without a key does not open these calls, and a key opens nothing outside /api/apps/
- Suggested: there is no limit on the number of calls beyond what Bench Tracker's code has; only the record entries for unknown callers are capped (REQ-6)
- Screen: no
- REQ-1.a: Given Bench Tracker's key is set in both apps, when Bench Tracker's server asks for today's bookings with it, then Room Booking returns the list.
- REQ-1.b: Given a call with no key or a wrong key, when it asks for today's bookings, also from a signed-in browser, then it is refused and gets no booking data.
- REQ-1.c: Given a correct key, when it is used on a Room Booking call outside /api/apps/, such as booking or cancelling, then the call is refused and nothing changes.

### REQ-2: [Room Booking] Choose and order today's bookings
The list holds all of today's bookings (India time) that aren't cancelled, ended ones too, earliest first, then by room name.
- Source: 00-request.md, "Room Booking offers a list of today's bookings to other apps"
- Source: 00-answers.md, "All of today's that aren't cancelled, ended ones too, earliest first, then by room name"
- Source: 00-answers.md, "Which of today's bookings (India time) are on the list?"
- Suggested: room names are ordered ignoring capitals
- Suggested: the going-on and ended bookings of a room removed today, and of a switched-off account, stay on the list under the same room name and booker's name, without a mark
- Suggested: bookers with the same name look alike on the list, and so do a removed room and a new room with its name, even where their overlapping times look like a double booking; only the five facts of REQ-3 are given and shown, with no mark
- Screen: no
- REQ-2.a: Given it is 12:00 and today has Tulsi 10:00–10:30, Banyan 10:00–11:00, Neem 09:00–09:30 and Neem 15:00–16:00, when the list is asked for, then it gives exactly Neem 09:00, Banyan 10:00, Tulsi 10:00, Neem 15:00 in this order.
- REQ-2.b: Given a cancelled booking today and bookings yesterday and tomorrow, when the list is asked for, then none of them is on it.
- REQ-2.c: Given a room removed today after one of its bookings ended and with one booking still to come, when the list is asked for, then the ended one is on it and the one that was to come is not.
- REQ-2.d: Given it is 00:10 India time, when the list is asked for, then it holds the bookings of the new India day, whatever the date is in UTC.
- REQ-2.e: Given "Neem" was removed at 10:10 during its 10:00–11:00 booking, and a new "Neem" was then added and booked today 10:30–11:30, when the list is asked for, then it gives both as room Neem, 10:00–11:00 first and 10:30–11:30 second, with no mark that tells the rooms apart.

### REQ-3: [Room Booking] Give only five facts for each booking
For each booking the list gives the room, start, end, title and booker's name, and no other personal data (P1: these show who has which room, when and for what).
- Source: 00-answers.md, "Room, start, end, title and booker's name"
- Screen: no
- REQ-3.a: Given Asha booked Neem 09:00–09:30 with the title "Standup", when the list is asked for, then that entry gives Neem, 09:00, 09:30, Standup and Asha.
- REQ-3.b: Given any booking on the list, when the whole answer is read, then it holds no email address, password data, role or lock state.

### REQ-4: [Both apps] Set, change and remove the keys
Whoever runs the apps puts a random key of 32 or more characters in both apps' private settings. There is no screen for it. Changing or removing it takes a restart, which signs that app's users out. Without a key, calls are refused.
- Source: 00-answers.md, "Whoever runs the apps puts a random key of 32 or more characters in both apps' private settings; there is no screen for it. Changing or removing it takes a restart, which signs that app's users out. Without a key, calls are refused."
- Suggested: a key shorter than 32 characters counts as no key; both apps still start and everything else works
- Screen: no
- REQ-4.a: Given the same new 32-character key is set in both apps and both are restarted, when Bench Tracker asks for the list, then it gets it, and a call with the old key is refused.
- REQ-4.b: Given no key, or a key of 31 characters, is set in Room Booking, when a call sends an empty or that short key, then it is refused and people can still sign in and book.
- REQ-4.c: Given the key was changed in Room Booking only, when a person opens "Today's rooms", then it says "Today's bookings can't be loaded".

### REQ-5: [Both apps] Keep the keys secret
Keys are never logged or sent to a browser.
- Source: 00-answers.md, "Keys are never logged or sent to a browser."
- Suggested: keys are also never written into the code or a database
- Suggested: the key and the bookings travel between Bench Tracker and Room Booking only over HTTPS (P6); a run on one's own computer may use an unencrypted address
- Screen: no
- REQ-5.a: Given a working key, when a person opens "Today's rooms", then nothing that either app sends to the browser holds the key.
- REQ-5.b: Given an accepted call, a refused call and a failed call, when the logs and the call record of both apps are searched for the keys sent and set, then none is found.
- REQ-5.c: Given the deployed apps, when Bench Tracker asks for the list, then the call uses HTTPS.
- REQ-5.d: Given a deployed Bench Tracker set to an unencrypted Room Booking address, when the page is opened, then no key is sent and the page says "Today's bookings can't be loaded".

### REQ-6: [Room Booking] Record each call from another app
Room Booking records the time, calling app and result of each call, without names, titles or keys, and keeps it for one year. Which person opened the page is not recorded.
- Source: 00-answers.md, "Time, calling app and result of each call, without names, titles or keys, kept for one year; which person opened the page is not recorded"
- Suggested: a call with no key or a key that matches no app is recorded with the calling app as unknown, also when a stranger sends it
- Suggested: as an exception to "each call", at most 100 entries for unknown callers are written per India day; further such calls that day are still refused but get no entry, and calls with Bench Tracker's key are always recorded and don't count towards the 100
- Suggested: if the entry can't be written, the call gets no bookings
- Suggested: the record has no screen; whoever runs the apps can read it
- Screen: no
- REQ-6.a: Given Bench Tracker's key, when it gets the list at 10:15, then one entry holds 10:15, Bench Tracker and that the call was answered, with no name, title or key.
- REQ-6.b: Given a wrong key and fewer than 100 unknown-caller entries today, when the call is refused, then one entry holds the time, an unknown app and that it was refused, without the key sent.
- REQ-6.c: Given the record can't be written, when Bench Tracker asks for the list, then it gets no booking data.
- REQ-6.d: Given 99 unknown-caller entries today, when 50 calls with no key or a wrong key arrive at once, then all are refused and there are exactly 100 such entries for today, also after more such calls and a restart of Room Booking.
- REQ-6.e: Given 100 unknown-caller entries today, when Bench Tracker asks with its key, then it gets the list and one entry names Bench Tracker.
- REQ-6.f: Given 100 unknown-caller entries on one India day, when a call with a wrong key arrives after midnight India time, then it is refused and recorded.

### REQ-7: [Room Booking] Delete old call entries
Entries of the call record are deleted after they have been kept for one year (P5).
- Source: 00-answers.md, "kept for one year"
- Suggested: deletion runs by itself at least once a day, asks nobody, can't be undone and touches only the call record
- Screen: no
- REQ-7.a: Given an entry 1 year and 1 day old, when the daily deletion has run, then the entry is gone and all bookings and accounts are unchanged.
- REQ-7.b: Given an entry 364 days old, when the deletion runs, then the entry is still there.

### REQ-8: [Room Booking] Tell people who book where their name shows
When booking, one line says: "Your name and title also show in Bench Tracker." (P2)
- Source: 00-answers.md, "Yes, one line when booking:"
- Source: 00-answers.md, "Your name and title also show in Bench Tracker."
- Screen: yes
- REQ-8.a: Given a staff member or the office manager, when they open the Book dialog, then it shows "Your name and title also show in Bench Tracker."
- REQ-8.b: Given a screen 360 px wide and a person who already has 3 bookings to come, when they open the Book dialog, then the whole line is readable without sideways scroll.

### REQ-9: [Bench Tracker] Show today's bookings on a new page
A new page, linked as "Today's rooms", shows Room Booking's list in its order, with each booking's room, start, end, title and booker's name.
- Source: 00-request.md, "Bench Tracker shows that list on a new page"
- Source: 00-answers.md, "Today's rooms"
- Source: 00-answers.md, "Room, start, end, title and booker's name"
- Source: code-map.md, "Meant for 360 px and wider without sideways scroll; long values wrap."
- Suggested: the link is in the top bar and on Home, like "Positions"
- Suggested: start and end are shown in India time as 24-hour times, such as 09:00, whatever the viewer's time zone
- Suggested: all bookings are on one page, without page numbers
- Screen: yes
- REQ-9.a: Given the list is Neem 09:00, Banyan 10:00–11:00 "Review" by Ravi and Tulsi 10:00, when a recruiter opens the page, then the second entry reads Banyan, 10:00, 11:00, Review, Ravi.
- REQ-9.b: Given a viewer whose device is set to London time, when the page shows a booking at 10:00 India time, then it reads 10:00.
- REQ-9.c: Given a screen 360 px wide, a title of 100 characters and a name of 100 characters, when the page is shown, then all values are readable without sideways scroll.
- REQ-9.d: Given a title that contains HTML or script text, when the page is shown, then it appears as plain text and nothing runs.
- REQ-9.e: Given the list holds a removed "Neem" booking 10:00–11:00 and a new "Neem" booking 10:30–11:30, when the page is shown, then both appear in that order as room Neem, each with its own start, end, title and booker's name, and no other mark.

### REQ-10: [Bench Tracker] Limit who sees the bookings
Only admins, recruiters and delivery managers may see the page and its data, also without a Room Booking account.
- Source: 00-answers.md, "Admin, recruiter and delivery manager"
- Source: 00-answers.md, "They would see bookers' names and titles even without a Room Booking account."
- Source: code-map.md, "Someone without the right to a screen sees"
- Suggested: every company stored in Bench Tracker would see the same list, as the product plan has one company
- Screen: yes
- REQ-10.a: Given a delivery manager without a Room Booking account, when they open "Today's rooms", then they see today's bookings.
- REQ-10.b: Given a signed-in user with the role Member, when they open the page's address or ask its server call, then they see "You can't open this page", there is no link to it, and the call returns no booking data.
- REQ-10.c: Given a person who is signed out, deactivated or whose session ended, when they open the page or ask its server call, then they get no booking data.

### REQ-11: [Bench Tracker] Update the list when the page is opened
The list is fetched each time the page is opened or reloaded.
- Source: 00-answers.md, "Each time the page is opened or reloaded"
- Screen: yes
- REQ-11.a: Given a booking made after the page was last shown, when the user reloads the page or leaves it and opens it again, then the booking is on the list.
- REQ-11.b: Given the page is left open and a booking on it is cancelled, when nothing is reloaded or reopened, then the shown list does not change, and after a reload the booking is gone.

### REQ-12: [Bench Tracker] Say when there are no bookings
With no bookings the page says "No bookings today".
- Source: 00-answers.md, "With no bookings it says"
- Source: 00-answers.md, "No bookings today"
- Screen: yes
- REQ-12.a: Given Room Booking answers with an empty list, when the page is opened, then it says "No bookings today".
- REQ-12.b: Given Room Booking does not answer, when the page is opened, then it does not say "No bookings today".

### REQ-13: [Bench Tracker] Say when the list can't be loaded
If there is no answer within 5 seconds, or the call is refused, the page says "Today's bookings can't be loaded" and shows no old list. The rest of the app keeps working and nobody is messaged.
- Source: 00-answers.md, "If there is no answer within 5 seconds, or the call is refused, it says"
- Source: 00-answers.md, "Today's bookings can't be loaded"
- Source: 00-answers.md, "and shows no old list. The rest of the app keeps working and nobody is messaged."
- Suggested: the same message shows for an error, an answer that can't be read, a missing address or key, and a lost connection
- Screen: yes
- REQ-13.a: Given Room Booking takes longer than 5 seconds, when the page is opened, then it says "Today's bookings can't be loaded", and Positions still opens.
- REQ-13.b: Given a list was shown before and Room Booking now refuses the call, when the page is reopened, then only the message shows, with no earlier booking.
- REQ-13.c: Given Room Booking returns an error or an unreadable answer, or the browser has no connection, when the page is opened, then it shows the same message and no partial list.

## Must stay the same
- [Room Booking] Sign-in, sessions, booking rules, cancelling, rooms, accounts and existing screens; signed out, the existing calls give no data.
- [Room Booking] `/health` and `/actuator/health/**` stay open.
- [Bench Tracker] Sign-in, users, positions, skills, change log and CSV downloads, and who may use each; a call that is not named stays refused.
- [Bench Tracker] Any calls under /api/apps/ and keys that its code already has keep working as they do.

## Out of scope
- [Both apps] Booking or cancelling from Bench Tracker.
- [Both apps] Other days, filters and download.
- [Bench Tracker] Storing the bookings.
- [Room Booking] A screen for keys.
- [Room Booking] A record of which person opened the page, so P6's record of who saw what is met only for the calling app.
- [Both apps] A fuller notice, consent records and requests to see, correct or erase data (P2 to P4).

## Later
- [Bench Tracker] Show on the page which date the list is for and when it was loaded.

## Changes
- REQ-7 [Room Booking]: removed the industry.md source line. The requirement rests on the accepted answer "kept for one year" and still names P5.
- REQ-14 [Both apps]: removed, as its only source was industry.md; the number isn't used again. The HTTPS rule (P6) is now a suggested line in REQ-5, with checks REQ-5.c and REQ-5.d.
- Review 1, REQ-6 and REQ-1 [Room Booking]: added a suggested cap of 100 unknown-caller entries per India day, with Bench Tracker's calls always recorded; checks REQ-6.d to REQ-6.f are new and REQ-6.b now assumes the cap isn't reached. A daily cap is used rather than one per minute, because 60 a minute kept for a year could still add millions of rows.
- Review 2, REQ-2, REQ-3 and REQ-9 [Both apps]: added a suggested line in REQ-2 that same-named bookers and rooms look alike and only the five facts show, with checks REQ-2.e [Room Booking] and REQ-9.e [Bench Tracker] using overlapping "Neem" bookings.
