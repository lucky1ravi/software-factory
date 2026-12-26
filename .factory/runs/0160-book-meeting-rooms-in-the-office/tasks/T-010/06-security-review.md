# Security review: Switch off an account (T-010)

## In short
The change is safe: only the manager can switch off an account, the manager's own account is refused on the server, and booking checks under the same lock that the account is still active. I found no threat to report. I read the code but did not run it or its tests.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/account/PeopleController.java` | A new call switches off an account and cancels its bookings to come. The list of people now also gives each one's number of bookings to come and marks the caller's own account. | None: manager only, fixed queries with parameters, and the log line holds only account numbers |
| `backend/src/main/java/com/wissen/product/booking/BookingController.java` | Booking now refuses a switched-off account, checked under the lock on the person | None: it closes the gap between the session check and the switch-off |
| `frontend/src/api/types.ts` | Two new fields of a person | None: types only |
| `frontend/src/features/people/PeoplePage.tsx` | A switch-off button for each active account other than the manager's own | None: names are shown as plain text, and the server enforces the rules itself |
| `frontend/src/features/people/switchOff.tsx` | A new confirmation dialog that sends the number of bookings the manager saw | None: uses the shared call with the token against forged calls, and shows text as plain text |

## Threats
None

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change |
| 2 | Not part of this change |
| 3 | Not part of this change |
| 4 | Not part of this change |
| 5 | Not part of this change |
| 6 | For this task, `log.info("Account {} was switched off by account {}", id, manager.id());` in `PeopleController.java`; the structured log adds the time. Adding a person keeps its line. Setting a password is not part of this change (T-011). |

## Handled well
- `/api/people/**` is for the manager only in `SecurityConfig`, and the call refuses the manager's own number whatever the screen shows.
- The switch-off and booking lock the same row of the person, so a booking made at the same moment is either cancelled or refused.
- The bookings to cancel are read on the server after the lock. The number sent by the caller is only compared, and a different one changes nothing.
- `ActiveAccountFilter` reads the account on every call, so a switched-off person's session ends at their next action.
- Sign-in looks only at accounts that are not switched off.
