# Today's room bookings in Bench Tracker

## Goal
Bench Tracker users see today's room bookings on a new page. Room Booking provides the list to other apps, protected by a secret key for each calling app.

## What we know
- [Room Booking] It can't answer calls from other apps yet.
- [Room Booking] Calls go under /api/apps/, with a secret key for each calling app.
- [Room Booking] Everyone signed in there already sees bookers' names and titles. Days and times are India time. Its data is made up.
- [Bench Tracker] It gets a new page. Its screens are meant for 360 px and wider.

## What conflicts
- [Both] The request says Bench Tracker already has calls under /api/apps/ with secret keys. Its description (code-map.md) lists no such calls and says unnamed calls are refused. I haven't seen the code.

## Questions
1. [Both] Bench Tracker's description shows no /api/apps/ calls to copy. What should we do? (suggested: Build it in Room Booking as the request describes it)
2. [Both] What does each booking show? (suggested: Room, start, end, title and booker's name)
3. [Both] Which bookings are on the list? (suggested: All of today's that aren't cancelled, ended ones too, earliest first, then by room name)
4. [Bench Tracker] Who sees the page, linked as "Today's rooms", including names and titles, even without a Room Booking account? (suggested: Admin, recruiter and delivery manager)
5. [Both] How are keys handled? (suggested: Whoever runs the apps puts a random key of 32 or more characters in both apps' private settings; no screen. Changing or removing it takes a restart, which signs that app's users out. Without a key, calls are refused. Keys are never logged or sent to a browser.)
6. [Bench Tracker] When is the list updated? (suggested: Each time the page is opened or reloaded)
7. [Bench Tracker] What if there is nothing, or Room Booking doesn't answer within 5 seconds or refuses? (suggested: "No bookings today", or "Today's bookings can't be loaded" with no old list; the rest of the app works and nobody is messaged)
8. [Room Booking] What record is kept of calls from other apps (duty P6)? (suggested: Time, calling app and result, without names, titles or keys, kept one year; not which person opened the page)
9. [Room Booking] Should people booking be told where their name goes (duty P2)? (suggested: Yes, one line when booking: "Your name and title also show in Bench Tracker.")
10. [Both] What is left out for now? (suggested: Booking or cancelling from Bench Tracker, other days, filters, download, and storing the bookings in Bench Tracker)
