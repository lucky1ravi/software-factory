# Review of the prototype

## Issues

### 1. Suggestion: On a phone, the answer to "Add room" can be out of sight
- About: REQ-1
- Screen: manage-duplicate, manage
- Problem: On a phone, "A room with this name already exists. No room was added." appears at the top of Manage rooms, far above the "Add room" button, so the manager may not see it after pressing the button. "Gulmohar was added." appears in the same place.
- Fix: Show the answer to adding a room next to the "Add a room" form, unless the real app already places it elsewhere.

### 2. Suggestion: The limit message stands next to an active "Book" button
- About: REQ-8
- Screen: book-late
- Problem: After the refusal, "Book" stays blue under "You already have 3 bookings to come", while the same message on "book-limit" comes with a greyed button. REQ-8.e allows this, but a client may ask why the two differ.
- Fix: Grey out "Book" after this refusal too.

## Screens

| Screen | Scope | Why |
| --- | --- | --- |
| rooms | in | REQ-4, REQ-5, REQ-6 |
| rooms-ticked | in | REQ-5.a |
| rooms-no-screen | in | REQ-5.c |
| rooms-none | in | REQ-5.d |
| rooms-failed | in | REQ-5.e |
| book | in | REQ-7: staff up to 2 hours |
| book-limit | in | REQ-8.a |
| book-late | in | REQ-8.e |
| my-bookings | in | REQ-8.d: cancel one, then book again |
| staff-manage | in | REQ-1.d, REQ-2.c |
| m-rooms | in | REQ-4, REQ-5.a for the manager |
| m-book | in | REQ-7.a: manager up to 3 hours |
| m-book-limit | in | REQ-8.b |
| m-my-bookings | in | REQ-8: the manager cancels one to book again |
| manage | in | REQ-1, REQ-2, REQ-4.b |
| manage-duplicate | in | REQ-1.c |
| manage-gone | in | REQ-2.d |
| manage-offline | in | REQ-2.e |
