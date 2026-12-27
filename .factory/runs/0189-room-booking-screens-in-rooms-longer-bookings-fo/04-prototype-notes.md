# Notes on the prototype

## What I chose
- "Today" is Sunday 27 December 2026 at 10:10. Rooms, people and bookings are made up.
- Tulsi and Banyan are shown with a screen, as if the manager had set it. At release every room starts without one (REQ-3).
- Manage rooms changes a screen with one button, "Add screen" or "Take screen off", saved at once. Adding a room has a tick, "Has a video screen", off to start.
- Start and End offer only times that can be booked: up to 2 hours for staff, 3 for the manager, and never into another booking (REQ-7).
- When the limit is reached, the booking box still shows its fields, with the message above them and Book greyed out (REQ-8).
- If a third booking was made in another window (REQ-8.e), the refusal uses the same limit message.
- The wording of messages that exist today (loading failed, name already used, saved, booked) is assumed. The real app's words stay.
- "People" and "Sign out" are plain text, as they are not part of this work.
- Screens picked from the dark bar start with fresh data. "Rooms: only rooms with a screen" opens already ticked, so to see a reload clear the tick (REQ-6.b), tick it on "Rooms" and reload.
- A signed-out visitor gets no data (REQ-4.d). The sign-in page is unchanged and not shown.
- P1 and P10: no new personal data is shown or collected, and all people are invented.

## Not in the prototype
- REQ-3: it happens at release, in the data.
- REQ-9: it concerns running the app on your own computer.

## Changes
- First version.
