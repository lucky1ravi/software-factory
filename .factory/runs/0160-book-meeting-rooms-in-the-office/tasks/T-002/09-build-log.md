# T-002: people sign in to Room Booking with email and password

## Why
The app was a starter with its own accounts (`users`, per company), two-step codes and other extras. Room Booking needs its own accounts in `app_user` and a plain sign-in. As you answered, the lock after wrong passwords stays.

## Plan
1. Remove two-step codes, company sign-in, email reset, team, history and their tests. Keep V1 to V3 and the old tables.
2. Sign in by form against `app_user`, keeping the lock. Make the first manager from `FIRST_ADMIN_*`.
3. Add the limit of 30 tries a minute, `/health` and the design's cookie and session settings.
4. Replace the screens with the sign-in page and an empty signed-in page. Write tests.

## After review
1. An empty password, or one over 72 bytes, was refused without hashing it, so the answer came at once. A stand-in is now hashed, and the try is still refused.
2. The sign-in screen now has the "No account yet?" line and, after Sign out, "You are signed out." (the page loads anew as `/?signed-out`), as in the prototype.

## What changed
| File | Change |
| --- | --- |
| `auth/*`, `account/*`, `setup/FirstAdmin` | Form sign-in, lock, `SignInLimit`, `/api/me` (name and role). The session ends on a new password or switch-off. Passwords are 8 characters to 72 bytes |
| `history/`, team, reset, two-step, company sign-in, `CompanyScope` | Removed, with their tests |
| `config/*`, `application.yml`, `web/HealthController` | No saved requests; Secure and SameSite=Strict cookies; 8 hour idle; forward headers `none`, so `X-Forwarded-For` arrives as sent; `/health` |
| `data/DatabaseGuard` | Kept, and now also refuses a login that owns `app_user` |
| `frontend/src`, favicon | Sign-in page and header as in the prototype, sign-out warning, 10 second time limit on calls |
| `ApiTest`, `ScreenTour`, `tour-data.mjs` | Moved to the new accounts |

## How it was tested
- There are no acceptance tests for this task; they come with T-003.
- Backend: all 18 tests pass. New: `SignInTest` (11, including `anEmptyOrTooLongPasswordIsStillHashedAndRefused`, which failed before the fix), `SignInOverHttpTest` (real cookies and forgery token), `SignInLimitTest`, `FirstAdminTest`.
- Frontend: the 8 tests pass (3 new in `SignInPage.test.tsx`) and the type check and build succeed, run from a copy of `frontend/`. In place, the empty placeholder `package.json` above `app/` gets in the way.
- Timing was not measured. That the encoder skips hashing an empty password was checked in the bytecode of `spring-security-crypto` 7.2.1.
- Not run: the screen tour and any browser check, so the look of the screens is unchecked.

## Risk
- Sign-in is weaker than the starter's (no second step): use made-up data only, as agreed.
- Anyone who knows an email address can lock that account for 15 minutes, as before.
- The limit relies on calls coming through CloudFront and the load balancer. If that changes, callers could fake their address, or all share one.
- Accounts in the old `users` table can no longer sign in.

## What I noticed
Files I may not edit still describe the starter:
- `README.md`, `.env.example` (says 12 characters; 8 are now enough), `compose.yaml` and `infra/` still name `APP_SECRET_KEY`, `FIRST_COMPANY`, mail or company sign-in. The app ignores them; `compose.yaml` still insists on `APP_SECRET_KEY`.
- `pom.xml` and `package.json` still list the mail, OAuth2 and router packages, now unused.
- `e2e/journey.spec.ts` still walks through the starter's screens. A new journey test is listed in `before_release`.
