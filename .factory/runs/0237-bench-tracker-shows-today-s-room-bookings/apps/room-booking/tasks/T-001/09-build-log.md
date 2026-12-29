# Bench Tracker's server can fetch today's room bookings (T-001)

## Why
Room Booking had no call for another app, and people who book weren't told that their name and title would show elsewhere.

## Plan
1. New package `apps`: the key, its filter, and the call for today's bookings.
2. A filter chain for `/api/apps/**` ahead of the session one.
3. The line in the Book dialog, unit tests and a browser walk.

## What changed
| File | Change |
| --- | --- |
| `apps/AppKey.java` | Reads `APPS_BENCHTRACKER_KEY`, keeps only its hash, compares in constant time. An unusable value counts as no key, with a warning that doesn't show it |
| `apps/AppKeyFilter.java` | 401 without exactly one correct `Authorization: Bearer` header; 404 for any other path or method |
| `apps/TodaysBookingsController.java` | `GET /api/apps/bookings/today`: five fields, India day, `no-store`; 500 with a fixed log text if the list can't be read |
| `config/SecurityConfig.java` | First filter chain for `/api/apps/**`, with no session or CSRF. The session rules are unchanged |
| `BookingDialog.tsx` | "Your name and title also show in Bench Tracker." |
| `e2e/walks.mjs` | Walk: book a room and see the line |

## How it was tested
All back-end tests pass, and all 62 front-end tests. Before the change, 9 back-end acceptance tests and the 3 screen tests of this task failed.
New: `apps/AppKeyTest` (key rules) and `apps/TodaysBookingsTest` (REQ-2.e, key sent twice, other path or method, unreadable list).
The walk was only syntax-checked; the factory runs it.

## Risk
- **Calls are not recorded yet (T-002).** Don't set a real key in a deployed app before T-002 is released.
- On AWS, CloudFront must pass the `Authorization` header on and not cache `/api/apps/*`. Otherwise every call gets 401. This isn't checked here.
- Still for the release, from the task list: the secret and the log settings in `infra/`, the `.env.example` line, and the check of the dialog at 360 px.

## What I noticed
Nothing.
