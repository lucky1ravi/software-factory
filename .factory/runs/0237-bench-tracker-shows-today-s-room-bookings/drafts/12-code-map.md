# Bench Tracker today

Bench Tracker is a web app for the staff of one services company. It has sign-in, user management, positions, a shared skills list, today's room bookings (read from the Room Booking app), a change log and CSV downloads. It has no modules yet for candidates, bench people, matches or a dashboard. All data is made up.

## People

- **Admin:** manages users; adds, edits, views and downloads positions; views, adds and renames skills; sees today's rooms; reads and downloads the change log.
- **Recruiter:** adds, edits, views and downloads positions; views and adds skills; sees today's rooms.
- **Delivery manager:** views and downloads positions; views and adds skills; sees today's rooms.
- **Member:** a role left from the starter. Stored rows may hold it; no call gives it. No access to positions, skills or today's rooms.

One role per user. Each user belongs to one company, and a company never sees another's data. Room bookings are the exception: every company would see the same list.

## What it does

### Screens
- **Sign-in:** email and password, then as needed an authenticator or recovery code, a new password or authenticator setup. No way to register.
- **Home and top bar:** name and role; "Positions", "Skills" and "Today's rooms" for admin, recruiter and delivery manager; "User management" and "Change log" for admins.
- **Positions** (`#/positions`): table (cards on a phone) of code name, title, skills, location, status, date opened; newest date opened first, then added last; 50 per page. Filters: one status, one skill (all skills offered), one location (those in use), combined; a change goes to page 1. Filters and page stay while a position is open, and are dropped on leaving Positions or reloading. "No positions match" or "There are no positions yet." "Download CSV" for all three; "Add position" for admin and recruiter.
- **One position** (`#/positions/:id`): the six values; "Edit" for admin and recruiter. Unknown or another company's: "Position not found".
- **Add and edit position** (`#/positions/add`, `#/positions/:id/edit`; admin, recruiter): code name, title, skills (pick, remove, or add a new one, which is saved to the shared list at once), location (typed freely), status (preset "open"), date opened (preset to today in India). All refusals are listed above the form and typed values stay. If someone else saved first: "Load the new values".
- **Skills** (`#/skills`): all skills by name ignoring capitals; add one; admins rename, with "Load the new name" if someone renamed it first.
- **Today's rooms** (`#/todays-rooms`; admin, recruiter, delivery manager): today's bookings from Room Booking, as a table (cards up to 700 px wide) of room, start, end, title, booked by; in Room Booking's order, no pages or filters. Otherwise "Loading…", "No bookings today" or "Today's bookings can't be loaded". Fetched at each opening or reload only; nothing is kept after leaving.
- **User management** (`#/team`, admin): all users by name, with email, role, Active or Deactivated; Add user; Edit; Deactivate (not oneself; asks first); Download CSV. Search by one piece of name or email (accents count).
- **Add user** (`#/team/add`): name, work email, role, temporary password. No email is sent.
- **Edit user** (`#/team/:id`): name, email, role; temporary password and authenticator reset (not for oneself); reactivate.
- **Change log** (`#/history`, admin): newest first, 50 per page, viewer's local time: time, changed by, record, field, old, new. Filters: from and to date (both included), changed by (anyone, System or a user), kind (Position, Skill, User). Download CSV.
- Someone without the right to a screen sees "You can't open this page", "Your role doesn't include this page. No data was loaded." and a link home.
- Meant for 360 px and wider without sideways scroll; long values wrap. Without a connection, loading, saving and downloading say that they failed; saves are not queued.

### Rules
**Sign-in**
- Password 12 to 128 characters; a new one differs from the temporary one, which does not expire. PBKDF2.
- Authenticator (TOTP) for everyone; no code works twice. 10 recovery codes, each good once, stored hashed.
- Order: password; authenticator or recovery code; new password if temporary. Without an authenticator: password; new password if temporary; setup. No session before the last step.
- A half-finished sign-in lasts 10 minutes (counted again at the new-password step) and ends if the account changes.
- One message for every refused password step: "Sign-in failed. Check your details, or try again in 15 minutes."
- 5 wrong tries in a row (all kinds together) lock for 15 minutes; no early unlock.
- 4 password calculations at once per copy, 50 wait up to 2 seconds; then 503 "The app is busy".
- A session ends after 30 minutes without use; sessions are in memory. Every request checks the account in the database (active, role, sign-in reset count), so a change ends sessions on every copy.

**Users**
- Name at most 100 characters; "System" reserved. Email at most 254, stored in small letters, unique, deactivated included.
- Never deleted; no self sign-up.
- A change of email or role, a temporary password, an authenticator reset and a deactivation end the person's sessions; a name change doesn't; reactivation revives none.
- At least one active admin remains (409 `LAST_ADMIN`). Nobody deactivates themselves, or sets their own temporary password or resets their own authenticator (409 `OWN_ACCOUNT`). Only a still-active admin changes users.

**Positions**
- One seat each. Code name (1 to 60), title (1 to 100), location (1 to 100), 1 to 10 skills, status (open, on hold, filled, cancelled), date opened are all required. Equal code name and title are allowed.
- Date opened: not after today in India (server's clock, `Asia/Kolkata`); any past date.
- Any status to any other. Never deleted.
- Each save carries the version the form was opened with; an older one gets 409 `POSITION_CHANGED`. A save that changes nothing keeps the version and logs nothing. Renaming a skill is not a change to positions.
- The add form sends its own id: sending it again adds nothing; with other values 409 `POSITION_ADDED`.
- Only the server holds the input rules and returns every problem at once (`errors`). More than 100 skill ids are not looked up.

**Skills**
- One list per company, 1 to 50 characters, at most 1,000, never deleted. No two differ only in capitals or surrounding spaces (409 `SKILL_EXISTS`); an admin may change a name's capitals.
- A rename sends the old name; if it no longer matches, 409 `SKILL_CHANGED`.

**Today's rooms**
- The server calls `GET /api/apps/bookings/today` on Room Booking with `Authorization: Bearer <key>`: one try, no redirect, 5 seconds for the whole answer; the browser gives up after 7.
- The key goes only over `https://`, or `http://` to `localhost`, `127.0.0.1` or `host.docker.internal`. A usable key is 32 or more visible ASCII characters without spaces.
- The answer must be 200 with `bookings`; each entry has room (1 to 50 characters), start and end (`HH:mm`), title and bookedBy (1 to 100). One wrong entry rejects all. Other fields are dropped.
- Every failure is 502 `ROOM_BOOKINGS_UNAVAILABLE`; the log gets a fixed reason, never key, names or titles.

**Text** of positions and skills is trimmed (also non-breaking spaces and tabs) and stored in NFC; control and invisible characters are refused. Locations are compared ignoring capitals and surrounding spaces; the filter shows the spelling of the position added first.

**Change log**
- One entry per changed field: who (name and email, or "System"), kind, record, field, old, new, time.
- Users: added, name, work email, role, status, password changed (never the value), authenticator set up, sign-in reset, account locked (System), setup's users (System).
- Positions (record "code name, title"): Code name, Title, Skills, Location, Status, Date opened (as "27 Dec 2026"); six entries for a new one.
- Skills: "Name", one entry per add or rename.
- Not logged: sign-ins, sign-outs, recovery codes used, password link requests, downloads, views of today's rooms.
- A change that can't be logged is not made. Entries can't be edited or deleted: the database refuses the app's login.

**CSV**
- UTF-8 with byte order mark, every cell quoted; cells starting (after spaces) with `=`, `+`, `-`, `@`, tab or line break get a leading `'`. Built in memory.
- `users.csv`: Name, Work email, Role, Status; all users. `change-log.csv`: Time (UTC), Changed by, Kind of record, Record, Field, Old value, New value; all entries matching the filter. `positions.csv`: Code name, Title, Skills (joined by "; "), Location, Status, Date opened (2026-12-27); every match of the list's filters, all pages, in list order.

**Access:** `/api/team/**` and `/api/history/**` are admin only. Positions, skills and room-bookings calls are named with their roles in `SecurityConfig`; others under those three paths are refused.

### Calls
- Under `/api`: `me`, `sign-out`, `sign-in/**`, `team/**`, `history`, `history/csv`.
- `GET /api/positions?page=&status=&skill=&location=`, `GET /api/positions/csv`, `/locations`, `/today`, `/{id}`; `POST /api/positions`; `PUT /api/positions/{id}`
- `GET|POST /api/skills`; `PATCH /api/skills/{id}` (`name`, `oldName`)
- `GET /api/room-bookings/today`
- Errors are problem details, some with a `code`: `SIGN_IN_FAILED`, `BUSY`, `EMAIL_IN_USE`, `LAST_ADMIN`, `OWN_ACCOUNT`, `DATES_WRONG`, `POSITION_ADDED`, `POSITION_CHANGED`, `SKILL_EXISTS`, `SKILL_CHANGED`, `SKILL_NOT_FOUND`, `SKILL_LIMIT`, `ROOM_BOOKINGS_UNAVAILABLE`. A database failure is a plain 500, logged without stored values.

### Calls between apps
- Other apps call under `/api/apps/` with their own key (`PRODUCT_APPS_CALLERS_<NAME>_KEY`, `..._EMAIL`); they act on that person's company (default: first admin), and changes appear in the change log under that name. `GET /api/apps/ping` says whose key it is. A caller key under 32 characters stops the start.
- Apps it calls: `PRODUCT_APPS_PARTNERS_<NAME>_URL` and `_KEY`. A partner with a missing or unusable key is left out and the app starts; a usable key without an address stops the start.

### Off unless set up
- **Today's rooms link** (`PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL`, `..._KEY`): without it the page says the bookings can't be loaded.
- **Password reset by email** (`PUBLIC_ADDRESS`, `MAIL_FROM`, `SPRING_MAIL_*`): link works once for 30 minutes, ends open sessions; the second factor is still asked.
- **Company sign-in** (`SSO_*`, `COOKIE_SAME_SITE=lax`): only added users of one email domain; stands in for the password.

## Data
PostgreSQL, row level security per company. Changes in `backend/src/main/resources/db/migration/` (up to `V5`). Room bookings are not stored.
- `companies`.
- `users`: company, email, name, role, password hash, must change password, locked second-factor secret (encrypted with `APP_SECRET_KEY`), failed tries, lock end, sign-in reset count, active.
- Recovery code hashes; password reset tokens (hashed).
- `history`: company, actor (empty for System), who name, kind, record id and name, field, old, new, time; also the starter's `action` and `subject`.
- `skills`: company, name, comparison key. `positions`: company, number (order added), code name, title, location and its key, status, date opened, version. `position_skills`: the links; the app may delete only these.

Personal data: names and work emails of staff, who changed what, and (shown, not stored) bookers' names and titles.

## How it is built and run
- **Server:** Java 21, Spring Boot, `JdbcClient`, in `backend/`. **Screens:** React, TypeScript, Tailwind, TanStack Query, in `frontend/src/features/`.
- **Shared parts:** `history/History.java` (records every change, in the same `CompanyScope`), `web/CsvDownload.java` (only writer of CSV), `web/CleanText.java` (cleaning, comparison keys), `apps/PartnerGet.java` (a bounded, safe GET to a partner), `apps/PartnerApps.java` (older partner client, 10 s).
- A new table needs `company_id`, row level security, grants and sample rows in `backend/src/test/resources/db/sample/`.
- **First users:** `setup` creates a company and 8 `@example.com` users while there is none; a normal start creates one admin from `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` when there is no user (not on AWS).
- **AWS:** Terraform in `infra/` (ECS Fargate, RDS, CloudFront, Mumbai). A person starts every release. Production runs 2 copies; the load balancer sends a browser back to the copy it signed in at. A restart ends that copy's sessions.
- **Tests:** JUnit, `*.test.tsx`, `e2e/` (tour data in `e2e/tour-data.mjs` has the longest values).

## What it can't do, and known gaps
- No modules beyond users, positions, skills, today's rooms and the change log. No booking from here, other days or filters for rooms. No email invitations or notices, no password change by choice, no early unlock, no deletion, no time limit on stored data.
- Text search is on the user list only. Filters take one value each and are not in the page address.
- Only Deactivate and the authenticator reset ask first.
- A usable partner key without an address stops the whole app.
- `PartnerApps.client()` sends a partner key to any address, also unencrypted.
- A Room Booking failure (502) counts toward the server-errors alarm (over 10 in 5 minutes).
- The release login can't read the Room Booking key directly, but can start a container that receives it. AWS trusts the GitHub environment, not the branch; only a hand-set branch rule limits releases.
- `infra/README.md` doesn't describe the Room Booking address or key.
- With Docker on Linux, `compose.yaml` may not resolve `host.docker.internal`.
- A temporary password does not cancel an emailed reset link.
- If the only admin who can act loses phone and recovery codes, or the password, database access is needed.
- The positions download would fail above about 65,000 matches. In a spreadsheet splitting at semicolons, text after a semicolon may run as a formula (all CSV files).
- No test measures layout or save speed; no recorded check at 360 px.
- Not tried: real browsers, load, backup restore, going back a version, the AWS setup, a real Room Booking. No outside availability check.
- Password reset by email and company sign-in are tested only against stand-ins.
