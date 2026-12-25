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

## Questions
1. How do people get accounts? (suggested: The office manager adds each person and gives them a first password; no self sign-up)
2. What happens when someone leaves or forgets their password? (suggested: The manager can switch off an account, cancelling its future bookings, or set a new password)
3. The manager removes a room that has future bookings. What happens? (suggested: The manager is shown how many, confirms, and they are cancelled; past bookings are kept)
4. How does a person learn that the manager cancelled their booking, directly or by removing a room or account? (suggested: Their "My bookings" screen marks it as cancelled; no email)
5. Until when can a booking be cancelled, by its owner or the manager? (suggested: Until it starts)
6. Do the S1 limits (2 hours, 3 bookings, 14 days) also apply to the office manager? (suggested: Yes, the same limits for everyone)
7. When does a booking stop counting towards the 3 "still to come"? (suggested: When it ends or is cancelled)
8. Which days can be booked? (suggested: All seven days; today (only times not yet started) and the next 14 days)
9. Which time zone are the office's times in? (suggested: India time (IST))
10. Are room sizes only shown, or must a booking say how many people are coming? (suggested: Only shown)
