# Room Booking: meeting rooms for our office

## Goal
Office staff can see when meeting rooms are free and book one, without two bookings of a room ever overlapping. An office manager looks after the rooms and can cancel any booking.

## What we know
- Staff sign in, see the rooms and their free times for a day, and book one.
- People can cancel their own bookings.
- The office manager adds and removes rooms and can cancel any booking.
- The app is called Room Booking and must work on a phone and on a laptop.
- Rooms (S1): Neem for 4 people, Tulsi for 8, Banyan for 20.
- Bookings (S1): 30-minute steps between 08:00 and 20:00, at most 2 hours, up to 14 days ahead, with a short title.
- One person has at most 3 bookings still to come (S1).
- Everyone signed in can see who booked a room (S1).
- It is our own test app with made-up data; there is no client.

## Decisions
1. The office manager adds each person and gives them a first password; no self sign-up.
2. The manager can switch off an account, cancelling its future bookings, or set a new password.
3. Removing a room with future bookings: the manager is shown how many, confirms, and they are cancelled; past bookings are kept.
4. A booking cancelled by the manager is marked as cancelled on the owner's "My bookings" screen; no email.
5. A booking can be cancelled until it starts.
6. The same limits apply to everyone, the manager too.
7. A booking counts towards the 3 until it ends or is cancelled.
8. All seven days can be booked: today (only times not yet started) and the next 14 days.
9. Times are India time (IST).
10. Room sizes are only shown.
