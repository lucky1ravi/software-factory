# Notes on the prototype

## What I chose
- [Both apps] The sample time is Tue 29 Dec 2026, 12:00 India time. A booking made in the Room Booking screens shows on "Today's rooms" until the page is loaded again.
- [Bench Tracker] The list is a table on a laptop and one card per booking on a phone. The page has no text besides its heading and the list or message.
- [Bench Tracker] Home, "Today's rooms" and the link work. The other menu items and "Sign out" are plain text.
- [Bench Tracker] Long values, script-like titles (shown as text) and two rooms named Neem have their own entry, so the everyday list stays readable.
- [Bench Tracker] The signed-out case (REQ-10.c) has no screen of its own: it gets no booking data, and sign-in is unchanged.
- [Room Booking] The notice sits just above "Book room" in the Book dialog, for staff and the office manager.
- [Room Booking] The rest of the Rooms page and dialog is drawn from the code map, not from the real screens. The day picker is shown as today's date, and the manager's "Cancel" buttons are left out. They stay as they are in the app.
- [Room Booking] The wording of "Close" and of refused entries is made up, except "You already have 3 bookings to come…". The build keeps the app's own wording.

## Not in the prototype
- [Room Booking] REQ-1, REQ-2, REQ-3: the call that gives Bench Tracker the list. Its order and five facts show on "Today's rooms".
- [Both apps] REQ-4, REQ-5: the secret keys; no screen. A wrong or missing key shows as "Today's bookings can't be loaded".
- [Room Booking] REQ-6, REQ-7: the call record and its deletion run in the background.

## Changes
- First version.
- [Both apps] On a phone, the screen picker in the dark sample-data bar now stays inside the page, also with long screen names. No app screen changed.
