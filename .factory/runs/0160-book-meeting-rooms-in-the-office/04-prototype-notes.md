# Notes on the prototype

## What I chose
- Look: a new app, so one leaf-green colour, a light background, the system font and a small door mark.
- Sample "now" is Fri 25 Dec 2026, 10:15 IST. All seven days can be booked, holidays included.
- Sample sign-in is filled in: priya@example.com (staff). kavita@example.com is the office manager. Password: welcome-2026.
- Booking opens in a dialog over the day view. Start and end are lists of half-hour steps from 08:00 to 20:00, so times outside these can't be entered.
- The day list offers only today and the next 14 days. A started time today can still be picked in the dialog, and is then refused with the reason.
- Cancelling a single booking takes one press, with no confirmation, as none is asked for. Removing a room and switching off an account ask first.
- The manager cancels other people's bookings from the day view.
- "Book: connection lost" shows the message after a failed try; pressing "Book room" again succeeds.
- "Gulmohar" is a room that was already removed, to show how its cancelled booking looks.

## Not in the prototype
- No requirement with a screen is left out. These checks can't be acted out on one page: two people booking at the same moment or a double press (REQ-8.c, 8.d, 10.c), a device in another time zone (REQ-12), and stored past bookings of a removed room (REQ-18.c).
- A switched-off or re-passworded person being signed out on another device (REQ-3.c, 4) is only described in the dialog text.

## Changes
- First version.
- A started or finished booking shows "Started, can't be cancelled" instead of "Cancel", for its owner and the manager.
- The answers to "Add person" and "Add room" stand by their button and are scrolled into view if needed.
- On a phone, the menu has its own row, with the items side by side.
- After "Sign out", email and password are empty. The sample sign-in is filled in only when a screen is opened directly or from the list.
