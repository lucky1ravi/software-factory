# Bench Tracker today

Bench Tracker is a web app for the staff of one services company. It has sign-in, user management, a change log and CSV downloads. It has no modules yet for positions, candidates, bench people, skills, matches or a dashboard. All data is made up.

## People

- **Admin:** signs in, manages and searches users, reads, filters and downloads the change log, downloads the user list.
- **Recruiter** and **Delivery manager:** sign in, see their home page, sign out. Nothing else yet.
- **Member:** a role left from the starter. Stored rows may hold it; no call gives it.

One role per user. Each user belongs to one company, and a company never sees another's data.

## What it does

### Screens
- **Sign-in:** email and password; then, as needed, the six-digit authenticator code, a new password (if temporary) or the authenticator setup; recovery codes shown once after setup. "I don't have my phone" takes a recovery code. A reload keeps a half-finished sign-in at its step. After a sign-in the server ended, the page says so. No way to register.
- **Home:** name and role; admins get links to User management and Change log. The top bar has "Bench Tracker", the links, the name and Sign out.
- **User management** (`#/team`, admin): all users on one page ordered by name, with work email, role, Active or Deactivated; search box; Add user; Edit; Deactivate (not for oneself); Download CSV.
  - "Search by name or email" filters while typing: the text, trimmed, must be one piece of the name or of the email. Capitals don't matter, accents do. Deactivated users are included. Nobody found: "No users match". The box is empty each time the screen is opened. The screen filters the loaded list; no server search.
  - Deactivate first asks "Deactivate <name>? They will be signed out and can't sign in until reactivated." with Cancel and Deactivate. A failure is shown in the dialog as "Could not save." and the dialog stays open. The search stays as it was.
- **Add user** (`#/team/add`): name, work email, role, temporary password. No email is sent.
- **Edit user** (`#/team/:id`): change name, email, role; set a temporary password; reset the authenticator (asks first); reactivate. Temporary password and authenticator reset are not offered for oneself.
- **Change log** (`#/history`, admin): newest first, 50 per page, in the viewer's local time: time, changed by, record, field, old value, new value. Filters: from date, to date (both included, viewer's days), changed by (anyone, System or a user), kind of record (only "User" so far). Download CSV.
- Someone who is not an admin and opens an admin screen sees "You can't open this page".
- Screens are laid out for phones too (cards), meant for 360 px and wider without sideways scroll; long names and emails wrap in full (input fields and the closed "changed by" filter may show only part). Without a connection, loading, saving and downloading say that they failed; saves are not queued.

### Rules
**Sign-in**
- Password 12 to 128 characters, no rules about kinds of signs; a new one must differ from the temporary one. Stored with PBKDF2. A temporary password does not expire.
- Authenticator (TOTP) is required for everyone; no code works twice. 10 recovery codes, each good once, stored hashed. A recovery code stands in for the authenticator code and leaves the authenticator as it is.
- Order with an authenticator: password; authenticator code or recovery code; then, if the password is temporary, the new password, which signs in. Without an authenticator: password; if temporary, new password; then authenticator setup.
- No session exists before the last step. A used recovery code stays used if the person stops before the new password; the temporary password stays until a new one is saved.
- A half-finished sign-in lasts 10 minutes (counted again from the code at the new-password step) and ends if the account changes. A locked account can't save the new password. A refused new password stays on that step.
- One message for every refused password step: "Sign-in failed. Check your details, or try again in 15 minutes." Refusals of a new password say why.
- 5 wrong tries in a row (passwords, codes and recovery codes together) lock for 15 minutes. Tries during a lock are not counted. The count goes to zero when a right code or recovery code is accepted, or when a lock starts. No early unlock; a temporary password does not end a lock.
- 4 password calculations at once per copy of the app, up to 50 more wait at most 2 seconds; otherwise 503 "The app is busy".
- A session ends after 30 minutes without use. Sessions are kept in the app's memory.

**Users**
- Name at most 100 characters; "System" is reserved. Email at most 254, stored in small letters, unique regardless of capitals, deactivated users included.
- Users are never deleted. Nobody can self sign-up.
- A change of email or role, a temporary password, an authenticator reset and a deactivation end the person's sessions. A name change does not. Reactivation does not revive old sessions; role, password and authenticator stay.
- At least one active admin always remains (409 `LAST_ADMIN`), also when two admins act at once. Nobody deactivates themselves. Nobody sets a temporary password or resets the authenticator for themselves (409 `OWN_ACCOUNT`).
- Only one who is still an active admin can change users.

**Change log**
- One entry per changed field: who (name and email, or "System"), kind, record, field, old, new, time. Unchanged fields get none.
- Logged: user added, name, work email, role, status, password changed (never the value), authenticator set up, sign-in reset, account locked (by System), setup's users (by System).
- Not logged: sign-ins, sign-outs, recovery codes used, password link requests, downloads. These go, where at all, to the program log.
- A change that cannot be logged is not made. Entries cannot be edited or deleted: the database refuses the app's login.

**CSV**
- UTF-8 with byte order mark, every cell quoted; cells starting (after spaces) with `=`, `+`, `-`, `@`, tab or line break get a leading `'`. The whole file is built in memory.
- `users.csv`: Name, Work email, Role, Status; always all users of the company, whatever is searched. `change-log.csv`: Time (UTC), Changed by, Kind of record, Record, Field, Old value, New value; all entries matching the filter.

**Access:** `/api/team/**` and `/api/history/**` are for admins only, enforced on the server. What `SecurityConfig` does not name is refused.

### Calls
- `GET /api/me`, `POST /api/sign-out`
- `POST /api/sign-in`, `/new-password`, `/code`, `/recovery`; `GET /api/sign-in/code-setup`, `/options`
  - `/new-password`, `/code` and `/recovery` answer `next`; none means signed in. `/options` also gives the step still waiting.
  - `/new-password` opens a session for a user with an authenticator, so it is reachable for them only after a code or recovery code.
- `GET|POST /api/team`, `PATCH /api/team/{id}`, `GET /api/team/csv`
- `POST /api/team/{id}/temporary-password`, `/reset-authenticator`, `/deactivate`, `/reactivate`
- `GET /api/history?page=&from=&before=&who=&kind=`, `GET /api/history/csv`
- Errors are problem details, some with a `code`: `SIGN_IN_FAILED`, `BUSY`, `EMAIL_IN_USE`, `LAST_ADMIN`, `OWN_ACCOUNT`, `DATES_WRONG`.

### Off unless set up
- **Password reset by email** (`PUBLIC_ADDRESS`, `MAIL_FROM`, `SPRING_MAIL_*`): link works once for 30 minutes and ends open sessions; the second factor is still asked.
- **Company sign-in** (`SSO_*`, `COOKIE_SAME_SITE=lax`): only for added users of one email domain. It stands in for the password, so no new password is asked.

## Data
PostgreSQL, with row level security per company. Changes are in `backend/src/main/resources/db/migration/` (up to `V4`).
- `companies`.
- `users`: company, email, name, role, password hash, must change password, locked second-factor secret (encrypted with `APP_SECRET_KEY`), failed tries, lock end, sign-in reset count, active.
- Recovery code hashes; password reset tokens (hashed).
- `history`: company, actor (empty for System), who name, kind, record id and name, field, old and new value, time; also the starter's `action` and `subject` columns.

Personal data: names and work emails of staff, and who changed what.

## How it is built and run
- **Server:** Java 21, Spring Boot, plain SQL with `JdbcClient`, in `backend/`. **Screens:** React, TypeScript, Tailwind, TanStack Query, in `frontend/src/features/`; server calls through `src/api/client.ts`.
- **Shared parts for later features:** `history/History.java` (every change of data is recorded there, in the same `CompanyScope` as the change) and `web/CsvDownload.java` (the only writer of CSV).
- A new table needs `company_id`, row level security, grants and sample rows in `backend/src/test/resources/db/sample/`.
- **First users:** started with the argument `setup`, the app creates a company (`FIRST_COMPANY`) and 8 `@example.com` users from `SETUP_PASSWORDS`, only while there is no company, and ends. A normal start creates one admin from `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` when there is no user (used locally and in CI, not on AWS).
- **AWS:** Terraform in `infra/` (ECS Fargate, RDS PostgreSQL, CloudFront, Mumbai); `setup.tf` has the one-off setup task. A person starts every release.
- **Tests:** JUnit (`acceptance/` and next to the code), `*.test.tsx` (also in `frontend/src/acceptance/`), and `e2e/`. The screen tour's data (`e2e/tour-data.mjs`) has one user with the longest name and email.

## What it can't do, and known gaps
- No modules beyond users and the change log. No email invitations or notices, no password change by choice, no early unlock, no deletion.
- Search is on the user list only; none by role or status, none that ignores accents or word order.
- Only Deactivate and the authenticator reset ask first. Deactivate is in the user list only.
- Only one copy of the app works, because sessions are in memory; `infra/README.md` still gives 2 for production.
- A temporary password does not cancel an emailed reset link.
- If the only admin who can act loses phone and recovery codes, or the password, database access is needed.
- `e2e/journey.spec.ts` signs in, checks the home page and signs out; it does not cover user management or the change log.
- No test measures layout, and the pages have no recorded check at 360 px. The 10-minute limit at the new-password step has no automatic test.
- Not tried: real browsers, load, backup restore, the AWS setup (no running installation is shown in the repository). `infra/` has no outside availability check.
- `infra/` still defines an unused first-admin password secret.
- Password reset by email and company sign-in are tested only against stand-ins.
