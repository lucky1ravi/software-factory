# Room screens, longer manager bookings, two fixes

## Goal
People signed in to Room Booking can see and filter for rooms with a video screen, and the office manager can book up to 3 hours at once. Two faults are fixed: the booking limit is shown too late, and local runs ask for unused settings.

## What we know
- Everything that works today keeps working. People, passwords, rooms and bookings, also cancelled ones, stay as they are.
- Each room says whether it has a video screen. The office manager sets this when adding a room and can change it later.
- Existing rooms start with no screen.
- On the Rooms screen, anyone can tick "Only rooms with a screen".
- The manager may book up to 3 hours at once; staff stay at 2 hours.
- The limit of 3 bookings to come stays and applies to the manager too. The booking box must say at once when it is reached.
- Running the app locally must no longer ask for APP_SECRET_KEY and FIRST_COMPANY.
- The change collects no new personal data.

## Questions
1. Where do people see that a room has a screen? (suggested: "Video screen" on the room, on the Rooms screen and on Manage rooms; rooms without one show nothing)
2. How long does the "Only rooms with a screen" tick last? If no room has a screen, the page says "No rooms with a screen". (suggested: it stays while changing days, and is off again after reloading or leaving the Rooms screen)
3. The manager takes the screen off a room that has bookings to come. What happens to them? (suggested: they stay, and nobody is told)
4. What does the booking box do for someone who already has 3 bookings to come? (suggested: it says "You already have 3 bookings to come. Cancel one in My bookings to book another." and Book can't be pressed)
5. Some local-run files also name other unused things (12-character passwords, mail, company sign-in). Clean those up too? (suggested: no, only APP_SECRET_KEY and FIRST_COMPANY)
