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

## Decisions
1. Rooms with a screen show "Video screen" on the Rooms and Manage rooms screens. Rooms without one show nothing.
2. The "Only rooms with a screen" tick stays while changing days, and is off again after a reload or leaving the Rooms screen. If no room has a screen, the ticked page says "No rooms with a screen".
3. Taking the screen off a room keeps its bookings, and nobody is told.
4. At 3 bookings to come, the booking box says "You already have 3 bookings to come. Cancel one in My bookings to book another." and Book can't be pressed.
5. Only APP_SECRET_KEY and FIRST_COMPANY are cleaned out of the local-run files.
