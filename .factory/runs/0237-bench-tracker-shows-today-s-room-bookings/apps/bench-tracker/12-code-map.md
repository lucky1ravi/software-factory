# Bench Tracker today

Staff web app of one services company: sign-in, users, positions, skills, today's room bookings (from the Room Booking app), change log, CSV. No candidates, bench people, matches or dashboard yet. Data is made up.

## People

- **Admin:** everything below.
- **Recruiter:** adds, edits, views, downloads positions; views, adds skills; sees today's rooms.
- **Delivery manager:** the same, but can't add or edit positions.
- **Member:** starter leftover, not given by any call. No positions, skills or rooms.

One role and company per user; companies never see each other's data, except room bookings (all see the same list).

## What it does

### Screens
- **Sign-in:** email, password, then as needed code, new password or authenticator setup. No registration.
- **Positions** (`#/positions`): code name, title, skills, location, status, date opened; newest first; 50 per page. Combinable filters (status, skill, location), one value each, kept until leaving Positions. "Download CSV"; "Add position" (admin, recruiter).
- **One position** (`#/positions/:id`): details; "Edit" (admin, recruiter).
- **Add/edit position** (`.../add`, `.../:id/edit`): skills can be picked or newly created (saved at once); location is free text; status preset "open", date preset today. All refusals listed, values stay.
- **Skills** (`#/skills`): list, add; admin renames.
- **Today's rooms** (`#/todays-rooms`; not Member): room, start, end, title, booked by; Room Booking's order, no filters. Else "Loading…", "No bookings today" or "Today's bookings can't be loaded". Fetched on each opening; not kept.
- **User management** (`#/team`, admin): users with email, role, state; add (temporary password, no email sent); edit name, email, role; temporary password and authenticator reset; deactivate, reactivate; search by name or email; CSV.
- **Change log** (`#/history`, admin): newest first, 50 per page, local time; filters: date range, who, kind; CSV.
- A screen outside one's role: "You can't open this page", "Your role doesn't include this page. No data was loaded."
- Meant for 360 px and wider. Offline actions report failure; saves aren't queued.

### Rules
**Sign-in**
- Password 12–128 characters; a new one differs from the temporary one, which doesn't expire.
- Authenticator for everyone; codes work once. 10 single-use recovery codes, stored hashed.
- No session before all steps are done; a half-finished sign-in lasts 10 minutes (restarts at new password).
- 5 wrong tries in a row lock for 15 minutes. One message: "Sign-in failed. Check your details, or try again in 15 minutes."
- 4 password calculations at once per copy, 50 wait 2 seconds; then 503.
- Sessions (in memory) end after 30 idle minutes. Each request rechecks the account, so changes end sessions on every copy.

**Users**
- Name up to 100 characters ("System" reserved); email up to 254, lowercase, unique. Never deleted.
- Email or role change, temporary password, authenticator reset and deactivation end that person's sessions.
- At least one active admin (`LAST_ADMIN`). Nobody deactivates, sets a temporary password for or resets the authenticator of themselves (`OWN_ACCOUNT`).

**Positions**
- One seat each, never deleted. Required: code name (1–60), title (1–100), location (1–100), 1–10 skills, status (open, on hold, filled, cancelled; any to any), date opened (not after today in `Asia/Kolkata`).
- An outdated save gets 409 `POSITION_CHANGED`; a no-change save logs nothing.
- The add form sends its own id: resending adds nothing; changed values: 409 `POSITION_ADDED`.

**Skills**
- Per company, 1–50 characters, at most 1,000, never deleted, unique ignoring capitals and outer spaces.

**Today's rooms**
- Server calls `GET /api/apps/bookings/today` with `Authorization: Bearer <key>`: one try, no redirect, 5 s in all (browser 7).
- Key goes only over `https://`, or `http://` to `localhost`, `127.0.0.1`, `host.docker.internal`; it must be 32+ visible ASCII characters.
- Expects 200 with `bookings`: room (1–50), start, end (`HH:mm`), title, bookedBy (1–100). One wrong entry rejects all; extra fields dropped.
- Any failure: 502 `ROOM_BOOKINGS_UNAVAILABLE`; log has a fixed reason, no key, names or titles.

**Text** of positions and skills is trimmed and stored NFC; control and invisible characters refused. Locations compare ignoring capitals and outer spaces.

**Change log**
- One entry per changed field (who or "System", kind, record, field, old, new, time) for users, account events (lock, authenticator, password; never its value), positions and skills.
- Not logged: sign-ins and outs, recovery code use, link requests, downloads, room views.
- A change that can't be logged isn't made; the database refuses the app's login editing or deleting entries.

**CSV** (`users.csv`, `positions.csv`, `change-log.csv`): UTF-8 with BOM, all cells quoted, formula-like cells prefixed `'`. Positions and log follow the filters, all pages.

**Access:** `/api/team/**`, `/api/history/**` admin only; positions, skills and room calls list their roles in `SecurityConfig`.

### Calls
- Under `/api`: `me`, `sign-out`, `sign-in/**`, `team/**`, `history`, `history/csv`, `room-bookings/today`.
- `GET /api/positions?page=&status=&skill=&location=`, `/csv`, `/locations`, `/today`, `/{id}`; `POST /api/positions`; `PUT /api/positions/{id}`
- `GET|POST /api/skills`; `PATCH /api/skills/{id}` (`name`, `oldName`)
- Errors are problem details, some with a `code`.

### Between apps
- Callers use `/api/apps/**` with their own key (`PRODUCT_APPS_CALLERS_<NAME>_KEY`, `..._EMAIL`), acting on that person's company (default first admin); changes are logged under that name. `GET /api/apps/ping` names the key. A key under 32 characters stops the start.
- Partners: `PRODUCT_APPS_PARTNERS_<NAME>_URL`, `_KEY`. Missing or unusable key: left out. Usable key without address: start stops.

### Off unless set up
- **Today's rooms link** (`PRODUCT_APPS_PARTNERS_ROOMBOOKING_URL`, `..._KEY`).
- **Password reset by email** (`PUBLIC_ADDRESS`, `MAIL_FROM`, `SPRING_MAIL_*`): single-use 30-minute link; second factor still asked.
- **Company sign-in** (`SSO_*`, `COOKIE_SAME_SITE=lax`): added users of one email domain; replaces the password.

## Data
PostgreSQL, row level security per company; migrations in `backend/src/main/resources/db/migration/` (to `V5`). Room bookings aren't stored.
- `companies`; `users` (second-factor secret encrypted with `APP_SECRET_KEY`); recovery code and reset token hashes.
- `history` (actor empty for System; also starter's `action`, `subject`).
- `skills`; `positions` (with order number and version); `position_skills` (the only rows the app may delete).

Personal data: staff names, work emails, who changed what; bookers' names and titles are shown, not stored.

## How it is built and run
- Java 21, Spring Boot, `JdbcClient` (`backend/`); React, TypeScript, Tailwind, TanStack Query (`frontend/src/features/`).
- Shared: `history/History.java` (records changes, same `CompanyScope`), `web/CsvDownload.java` (only CSV writer), `web/CleanText.java`, `apps/PartnerGet.java` (safe bounded GET), `apps/PartnerApps.java` (older client, 10 s).
- A new table needs `company_id`, row level security, grants and sample rows in `backend/src/test/resources/db/sample/`.
- First users: `setup` makes a company and 8 `@example.com` users if none; a normal start makes one admin from `FIRST_ADMIN_EMAIL`, `FIRST_ADMIN_PASSWORD` if no user (not on AWS).
- AWS: Terraform in `infra/` (ECS Fargate, RDS, CloudFront, Mumbai). A person starts every release. Production: 2 copies, sticky sign-in; a restart ends that copy's sessions.
- Tests: JUnit, `*.test.tsx`, `e2e/`.

## What it can't do, and known gaps
- No room booking from here, other days or room filters. No email invitations or notices, password change by choice, early unlock, deletion or data time limit.
- Text search on users only; filters aren't in the page address.
- Only Deactivate and authenticator reset ask first.
- A usable partner key without an address stops the whole app.
- `PartnerApps.client()` sends a partner key to any address, even unencrypted.
- A Room Booking failure (502) counts toward the server-errors alarm (over 10 in 5 minutes).
- The release login can't read the Room Booking key, but can start a container that receives it. AWS trusts the GitHub environment, not the branch; only a hand-set branch rule limits releases.
- `infra/README.md` doesn't describe the Room Booking address or key.
- With Docker on Linux, `compose.yaml` may not resolve `host.docker.internal`.
- A temporary password doesn't cancel an emailed reset link.
- If the only able admin loses phone and recovery codes, or the password, database access is needed.
- Positions download would fail above about 65,000 matches. In a spreadsheet splitting at semicolons, text after a semicolon may run as a formula (all CSVs).
- No test measures layout or save speed; no recorded 360 px check.
- Not tried: real browsers, load, backup restore, version rollback, the AWS setup, a real Room Booking. No outside availability check.
- Password reset by email and company sign-in tested only against stand-ins.
