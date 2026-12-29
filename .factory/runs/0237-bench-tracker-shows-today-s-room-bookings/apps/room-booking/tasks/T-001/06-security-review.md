# Security review: Today's bookings for Bench Tracker (T-001)

## In short
The new call is closed to everyone without the key, and I found no High or Medium hole in the change. Before a real key is set, the firewall must stop sampling requests, which the plan already lists as a step for a person. I read the code and ran no tests or app.

## Changed files
| File | What changes for security | Threats |
| --- | --- | --- |
| `backend/src/main/java/com/wissen/product/apps/AppKey.java` | Reads the key, keeps only its hash, compares in constant time, and refuses unusable values | None: the key is never logged or returned |
| `backend/src/main/java/com/wissen/product/apps/AppKeyFilter.java` | The only gate to `/api/apps/**`: exactly one `Authorization` header, else 401; anything but the one GET gets 404 | None: refuses when in doubt, also with no key set |
| `backend/src/main/java/com/wissen/product/apps/TodaysBookingsController.java` | A new call that gives five fields of today's bookings | None: fixed query with bound values, fixed error texts, `no-store` |
| `backend/src/main/java/com/wissen/product/config/SecurityConfig.java` | A separate first filter chain for `/api/apps/**`, without sessions or anti-forgery token | None: no cookie counts there, so the scan's CSRF finding is harmless; the session rules are unchanged |
| `frontend/src/features/rooms/BookingDialog.tsx` | A fixed line of text in the Book dialog | None: no user text |
| `e2e/walks.mjs` | A test walk that books a room with a made-up title | None: not part of the running app |

## Threats

### 1. Low: The firewall's request samples would keep the key
- Where: `infra/firewall.tf`
- Line: `sampled_requests_enabled   = true`
- Kind: See data
- How: Once a key is set, someone of our team who may view the firewall's samples in the AWS console could read it in the `Authorization` header and fetch the list. This file is old and unchanged, and no key is set by this change.
- Fix: As already planned under `before_release` in `08-tasks.yaml`: set `sampled_requests_enabled = false` in all three places before a real key is set.
- Test: Given a made-up key, when the call is made, then the firewall's samples don't hold it.

## Agreed fixes
| Threat | Closed by |
| --- | --- |
| 1 | Not part of this change (Bench Tracker) |
| 2 | Not part of this change; the design asks for no fix |

## Handled well
- The key opens only `GET /api/apps/bookings/today`, and a signed-in session doesn't open it.
- `AppKeyFilter` is not a bean, so it runs only in its own chain.
- The answer's five fields are listed one by one, so no email, id or role can slip in.
- A database error is logged and answered with a fixed text, without the error's own words.
