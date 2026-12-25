# People see the rooms for a day, and the manager can add a person

## Why
T-003: after sign-in there was only an empty "Rooms" heading, and nobody but the first manager could get an account.

## Plan
1. `GET /api/days/{day}`: rooms in use, plus today from the server's India time.
2. `GET` and `POST /api/people`, manager only, and the `/people` page address.
3. Rooms and People screens as in the prototype.
4. Run all tests and read the diff.

## What changed
| File | Change |
| --- | --- |
| `booking/DayController.java` | Day call. It also accepts `today` as the day, so the screen never uses the device's date (an addition to the design's call) |
| `account/PeopleController.java`, `AccountRepository.java` | List and add people. A new account is always staff, no hash is returned, and one log line holds both account numbers |
| `account/PeoplePage.java`, `config/SecurityConfig.java` | `/people` opens the app. `/api/people` is for the manager only |
| `frontend/src/features/rooms`, `features/people`, `App.tsx`, `Layout.tsx` | Rooms screen with a day picker, People screen, refusal page for staff, menu |
| `frontend/src/api/client.ts`, `types.ts` | A 401 on any later call drops all data and shows sign-in |
| `e2e/tour-data.mjs` | Two made-up people for the screen pictures. After the security check, each gets a random password at run time, so none is written in the code |

## How it was tested
- All backend tests pass, `SignInRuleTest` and `AddPersonTest` included, run again after the password fix.
- `addRecords`, run with a stand-in for the API, sends two calls with 24-character passwords. The screen tour itself could not run here (no browser installed). The security check was not run here.
- Screen tests: 11 pass and the type-checked build works, run from a copy of `frontend`. In place, `npm test` also shows 11 passing but exits 1: it trips over an empty `package.json` that the build sandbox puts in the folder above `app`.
- New unit tests: `DayControllerTest` (today in India), `RoomsPage.test.tsx` (today and 14 days, "No rooms yet", failed load).
- `SignInPage.test.tsx`: its fake server now also answers the day call. Its checks are unchanged.
- Not checked: the screens in a real browser, so neither their look nor phone and laptop widths.

**After it came back:** the "can now sign in" message on People now wraps a long email address (`wrap-anywhere`, as the list rows do), so it should stay inside the form (REQ-19). Run again: backend tests pass; the 11 screen tests and the build pass from a copy of `frontend`, and the built CSS holds the rule. The width is not measured: the headless browser crashed in the build sandbox.

## Risk
Low. Until T-004 every room shows as free from 08:00 to 20:00, which is true only because nothing can be booked yet.

## What I noticed
Left for their tasks: the day call does not yet refuse days outside today to 14 days ahead, and does not mark times that have started (T-006).
