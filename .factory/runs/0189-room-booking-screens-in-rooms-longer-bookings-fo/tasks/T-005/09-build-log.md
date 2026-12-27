# The booking box says at once that the limit of 3 bookings is reached (T-005)

## Why
A person with 3 bookings to come could fill in the whole box and was refused only after pressing Book. The box showed the count but did nothing with it, and could also hold an old count.

## Plan
1. In the box, at 3 and before any try, show the limit message and turn Book off.
2. Load the day again when the box opens, without waiting.
3. Change the load count in the one old test that this affects, and test the two cases that the acceptance tests don't reach.

## What changed
| File | Change |
| --- | --- |
| `frontend/.../rooms/BookingDialog.tsx` | At 3: the message above the fields instead of "You have N of 3", and Book off. After a try, the answer shows and Book works again |
| `frontend/.../rooms/RoomsPage.tsx` | Opening the box loads the day again |
| `frontend/.../rooms/RoomsPage.test.tsx` | Expected loads: 2 becomes 3 |
| `frontend/.../rooms/BookingDialog.test.tsx` (new) | 2 unit tests |

The server is unchanged and still refuses a fourth booking.

## How it was tested
- The REQ-8.a and 8.b tests failed before the change (no message in the box).
- After it, all tests of the app pass: the back end run succeeded, and 56 of 56 screen tests passed. The type check passes.
- New: "follows the count that opening the box loads" and "lets a booking whose answer got lost be sent again, also at 3".
- Not checked here: REQ-8.d by hand (cancel one, open the box again), which a person does before release.

## Risk
Low. Opening the box now makes one more call for the day. If that call fails, the page behind the box says the day could not be loaded, and the box stays open.

## What I noticed
Nothing.
