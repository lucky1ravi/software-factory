# The office manager can switch off an account (T-010)

## Why
REQ-3: someone who left could not be switched off. The database already had `switched_off_at`, and sign-in and the session check already honoured it, but no call or button set it.

## Plan
1. Add the switch-off call: lock the person, then their bookings, and check the confirmed number.
2. Make booking check under the lock that the account is active.
3. Add the button and confirm dialog to People.

## What changed
| File | Change |
| --- | --- |
| `account/PeopleController.java` | New `POST /api/people/{id}/switch-off`. It cancels bookings that have not started (`account_off`), refuses a changed number, your own account and a second switch-off, and logs the time and both account numbers. The people list now gives `futureBookings` and `self` |
| `booking/BookingController.java` | The lock on the person also reads whether the account is active; if not, 401 and nothing is booked |
| `features/people/switchOff.tsx` (new), `PeoplePage.tsx`, `api/types.ts` | "Switch off" button, confirm dialog and result, as in the prototype. Your own account shows "You can't switch off your own account" |

## How it was tested
- `SwitchOffTest`: all 4 failed before the change (no such call).
- All tests after it: 94 backend and 27 frontend, no failures. The TypeScript check passes.
- New: `PeopleControllerTest` (a booking that starts right now is kept, a second switch-off is refused), one test in `BookingControllerTest` (booking refused under the lock), and `PeoplePage.test.tsx` (the number changed, ask again).
- Not checked: the screen in a real browser, including phone width, and the end-to-end journey and screen tour.

## Risk
Low. A switch-off can't be undone in the app, so the manager confirms the exact number first. The cancelled rows stay, with time and reason.

## What I noticed
Nothing.
