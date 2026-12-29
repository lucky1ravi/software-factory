# App: Room Booking

# Room Booking

A web app for one office to book meeting rooms. Test app with made-up data only. Spring Boot (Java 21), React, PostgreSQL 16; one container serves both the API and the screens. All days and times are India time (Asia/Kolkata), by the server's clock.

## People
- **Staff member:** sees rooms and bookings, filters rooms by video screen, books up to 2 hours at once, cancels their own bookings.
- **Office manager:** all of that, but books up to 3 hours at once, and manages rooms (including the screen mark), accounts and anyone's bookings. Made once from `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` (name "Office manager"). The app can't add another manager. Accounts added in the app are always staff.

## What it does

### Sign in (not signed in)
Email and password; no self sign-up. Every failure (wrong, unknown, switched off, locked) says "Email or password is wrong". 5 wrong passwords lock the account for 15 minutes; a correct sign-in resets the count. At most 30 tries a minute per caller address (second-to-last `X-Forwarded-For` entry), held in memory: "Too many tries. Wait a minute." Sign out is on every screen.

### Menu
Rooms, My bookings; the manager also has Manage rooms and People. Staff who open `/rooms` or `/people` see "Only the office manager can use this page"; the API refuses them.

### Rooms (`/`, `?day=YYYY-MM-DD`)
- Day picker: today and the next 14 days, all weekdays. Other days are refused and the screen goes to today.
- Each room in use: name, size, "Video screen" if it has one (nothing otherwise), a bar from 08:00 to 20:00, bookings with time, title, who booked ("(you)" on own), and free times. Today, past time shows as "Already started, can't be booked".
- Tick **Only rooms with a screen**: filters in the page, without a server call. Stays when the day changes; off after a reload or leaving the screen (not in the link or browser storage).
- "No rooms yet" when there are none, ticked or not. "No rooms with a screen" when ticked and none has one. If loading fails, only the error shows and nothing is shown as free.
- Text names the person's own limit ("Up to 2 hours" or "3 hours"), at most 3 bookings to come.
- **Book <room>** opens a dialog: room (all rooms in use, also when filtered; no screen mark), day, start, end, title; shows "At most N hours" and "You have N of 3 bookings to come". Opening it also reloads the day. At 3, before anything is sent, it says "You already have 3 bookings to come. Cancel one in My bookings to book another." and **Book room** is off; after a try, the server's answer shows and the button works again. No Book button when a room has no free time left.
- The manager has **Cancel** on every booking that hasn't started.

### My bookings (`/my-bookings`)
Own bookings from today on, earliest first: day, time, title, room, and "N of 3 bookings still to come". Cancelled ones stay, struck through, with the reason: by you, by the office manager, room removed (or account switched off). **Cancel** until the start. "You have no bookings" when empty.

### Manage rooms (`/rooms`, manager)
- Rooms in use with size, number of bookings to come and "Video screen" if set.
- **Add a room:** name (1 to 50 characters, unique among rooms in use, ignoring case), size (whole number, 1 or more), tick "Has a video screen" (off at first). A removed room's name can be used again. Names and sizes can't be changed.
- **Add screen / Take screen off:** saved at once, without a question. Bookings are not touched and nobody is told. A removed room gives "Not saved. <name> has been removed." After an unclear failure the list is reloaded to see whether the change arrived.
- **Remove:** shows how many bookings will be cancelled and asks to confirm, also for 0. If the number changed meanwhile, nothing happens and it asks again. Future bookings are cancelled; one going on and past ones are kept. Can't be undone.

### People (`/people`, manager)
- All accounts, switched-off ones marked.
- **Add a person:** name (1 to 100 characters), email (up to 254, stored lower case, unique among active accounts), first password. The manager gives it to them outside the app.
- **Set password:** for any active account, also their own. Ends all that person's sessions and any lock.
- **Switch off:** not their own account. Shows how many future bookings will be cancelled and asks to confirm (asks again if the number changed). The person is signed out and can't sign in; started and past bookings are kept. Can't be undone; the email can be used for a new account.

## Rules
- Passwords: at least 8 characters, at most 72 bytes; stored as BCrypt (cost 12).
- Booking: steps of 30 minutes, 08:00 to 20:00, end after start, title 1 to 100 characters (spaces around it don't count).
- Longest booking: staff 2 hours, office manager 3 hours, chosen on the server by the signed-in role. The database allows 3 hours for anyone, so only the app holds staff to 2.
- Start must be later than now; today and up to 14 days ahead.
- At most 3 bookings per person that are not cancelled and not ended, for staff and manager alike.
- Bookings of one room never overlap (app check under locks, and a database exclusion constraint). One may start when another ends. A person may hold two rooms at the same time.
- Sending the identical booking again returns the existing one.
- Cancel: own, or any for the manager, until the start. Cancelling a cancelled booking changes nothing and says so.
- Who sees what: everyone signed in sees all rooms, screen marks, names and titles on the day view; signed out, no data. Only the manager sees email addresses and the account list, and changes rooms.
- Sessions: in memory, end after 8 hours unused, at restart, on switch-off or new password. Cookies are same-site strict; anti-forgery token on changes.
- No email or other messages are sent.

## Calls
`POST /api/sign-in` (form), `POST /api/sign-out`, `GET /api/me`, `GET /api/days/today`, `GET /api/days/{day}`, `POST /api/bookings`, `POST /api/bookings/{id}/cancel`, `GET /api/my-bookings`; manager: `GET|POST /api/rooms`, `POST /api/rooms/{id}/screen` (`{"screen": true|false}`; 400 without a value, 404 no such room, 409 removed), `POST /api/rooms/{id}/remove`, `GET|POST /api/people`, `POST /api/people/{id}/password`, `POST /api/people/{id}/switch-off`. Room and day answers include `screen`; adding without it means no screen. `/health` and `/actuator/health/**` are open.

## Data
PostgreSQL, changes run by Flyway.
- `app_user`: name, email, password hash and version, role (`staff`, `manager`), failed tries, lock, switched-off time.
- `room`: name, size, `has_screen` (default false), removed time.
- `booking`: room, person, title, start, end, cancelled time, reason (`owner`, `manager`, `room_removed`, `account_off`). Database rules include `booking_length` (end after start, at most 3 hours) and `booking_no_overlap`.
- The app's database login can read, add and change these, not delete. Nothing is purged.
- Tables from the starter (`V1` to `V3`: companies, users, history and so on) remain unused.
- `V5` adds Neem (4), Tulsi (8), Banyan (20). `V6` adds the screen mark and the 3-hour database rule.

## Running it
Locally: `docker compose up --build`, port 8080; `.env` needs the two database passwords and the first manager's email and password. AWS: Terraform in `infra/` (CloudFront, firewall, load balancer with sticky sessions, ECS Fargate, RDS, secrets, logs, alarms; Terraform 1.11 or newer), released by a GitHub workflow. The sign-in limit and sessions assume one container.

## What it can't do, and known gaps
- No own password change, forgotten-password email, second factor, company sign-in, history of changes, switching an account on again, changing a room's name or size, changing a booking, seeing past days, head counts, or room equipment other than a video screen.
- A forgotten manager password needs database access. Anyone who knows an email can lock that account for 15 minutes.
- No decision on how long data is kept; no cap on password checks at once.
- The browser journey test is skipped and none covers Room Booking's screens. The pipeline's load test doesn't sign in.
- `.env.example` and `infra/README.md` still describe starter features (12-character password, change at first sign-in, mail, company sign-in). The AWS settings still pass `FIRST_COMPANY` and a secret key that the app ignores. Unused mail and sign-in packages may remain.
- Terraform not yet applied to a real account (per `infra/README.md`); load targets untested.

# App: Bench Tracker

# Bench Tracker today

Bench Tracker is a web app for the staff of one services company. It has sign-in, user management, positions, a shared skills list, a change log and CSV downloads. It has no modules yet for candidates, bench people, matches or a dashboard. All data is made up.

## People

- **Admin:** manages users; adds, edits, views and downloads positions; views, adds and renames skills; reads and downloads the change log.
- **Recruiter:** adds, edits, views and downloads positions; views and adds skills.
- **Delivery manager:** views and downloads positions; views and adds skills.
- **Member:** a role left from the starter. Stored rows may hold it; no call gives it. No access to positions or skills.

One role per user. Each user belongs to one company, and a company never sees another's data.

## What it does

### Screens
- **Sign-in:** email and password, then as needed an authenticator or recovery code, a new password or authenticator setup. No way to register.
- **Home and top bar:** name and role; "Positions" and "Skills" for admin, recruiter and delivery manager; "User management" and "Change log" for admins.
- **Positions** (`#/positions`): table (cards on a phone) of code name, title, skills, location, status, date opened; newest date opened first, then added last; 50 per page. Filters: one status, one skill (all skills offered), one location (those in use), combined; a change goes to page 1. Filters and page stay while a position is open, and are dropped on leaving Positions or reloading. "No positions match" or "There are no positions yet." "Download CSV" for all three; "Add position" for admin and recruiter.
- **One position** (`#/positions/:id`): the six values; "Edit" for admin and recruiter. Unknown or another company's: "Position not found".
- **Add and edit position** (`#/positions/add`, `#/positions/:id/edit`; admin, recruiter): code name, title, skills (pick, remove, or add a new one, which is saved to the shared list at once), location (typed freely), status (preset "open"), date opened (preset to today in India). All refusals are listed above the form and typed values stay. If someone else saved first: "Load the new values".
- **Skills** (`#/skills`): all skills by name ignoring capitals; add one; admins rename, with "Load the new name" if someone renamed it first.
- **User management** (`#/team`, admin): all users by name, with email, role, Active or Deactivated; Add user; Edit; Deactivate (not oneself; asks first); Download CSV. Search by one piece of name or email (accents count).
- **Add user** (`#/team/add`): name, work email, role, temporary password. No email is sent.
- **Edit user** (`#/team/:id`): name, email, role; temporary password and authenticator reset (not for oneself); reactivate.
- **Change log** (`#/history`, admin): newest first, 50 per page, viewer's local time: time, changed by, record, field, old, new. Filters: from and to date (both included), changed by (anyone, System or a user), kind (Position, Skill, User). Download CSV.
- Someone without the right to a screen sees "You can't open this page" (the text under it mentions only the admin's pages).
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
- A session ends after 30 minutes without use; sessions are in memory.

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

**Text** of positions and skills is trimmed (also non-breaking spaces and tabs) and stored in NFC; control and invisible characters are refused. Locations are compared ignoring capitals and surrounding spaces; the filter shows the spelling of the position added first.

**Change log**
- One entry per changed field: who (name and email, or "System"), kind, record, field, old, new, time.
- Users: added, name, work email, role, status, password changed (never the value), authenticator set up, sign-in reset, account locked (System), setup's users (System).
- Positions (record "code name, title"): Code name, Title, Skills, Location, Status, Date opened (as "27 Dec 2026"); six entries for a new one.
- Skills: "Name", one entry per add or rename.
- Not logged: sign-ins, sign-outs, recovery codes used, password link requests, downloads.
- A change that can't be logged is not made. Entries can't be edited or deleted: the database refuses the app's login.

**CSV**
- UTF-8 with byte order mark, every cell quoted; cells starting (after spaces) with `=`, `+`, `-`, `@`, tab or line break get a leading `'`. Built in memory.
- `users.csv`: Name, Work email, Role, Status; all users. `change-log.csv`: Time (UTC), Changed by, Kind of record, Record, Field, Old value, New value; all entries matching the filter. `positions.csv`: Code name, Title, Skills (joined by "; "), Location, Status, Date opened (2026-12-27); every match of the list's filters, all pages, in list order.

**Access:** `/api/team/**` and `/api/history/**` are admin only. Each positions and skills call is named with its roles in `SecurityConfig`; other calls under `/api/positions/**` and `/api/skills/**` are refused, as is what is not named at all.

### Calls
- Under `/api`: `me`, `sign-out`, `sign-in/**`, `team/**`, `history`, `history/csv`.
- `GET /api/positions?page=&status=&skill=&location=`, `GET /api/positions/csv`, `/locations`, `/today`, `/{id}`; `POST /api/positions`; `PUT /api/positions/{id}`
- `GET|POST /api/skills`; `PATCH /api/skills/{id}` (`name`, `oldName`)
- Errors are problem details, some with a `code`: `SIGN_IN_FAILED`, `BUSY`, `EMAIL_IN_USE`, `LAST_ADMIN`, `OWN_ACCOUNT`, `DATES_WRONG`, `POSITION_ADDED`, `POSITION_CHANGED`, `SKILL_EXISTS`, `SKILL_CHANGED`, `SKILL_NOT_FOUND`, `SKILL_LIMIT`. A database failure is a plain 500, logged without stored values.

### Off unless set up
- **Password reset by email** (`PUBLIC_ADDRESS`, `MAIL_FROM`, `SPRING_MAIL_*`): link works once for 30 minutes, ends open sessions; the second factor is still asked.
- **Company sign-in** (`SSO_*`, `COOKIE_SAME_SITE=lax`): only added users of one email domain; stands in for the password.

## Data
PostgreSQL, row level security per company. Changes in `backend/src/main/resources/db/migration/` (up to `V5`).
- `companies`.
- `users`: company, email, name, role, password hash, must change password, locked second-factor secret (encrypted with `APP_SECRET_KEY`), failed tries, lock end, sign-in reset count, active.
- Recovery code hashes; password reset tokens (hashed).
- `history`: company, actor (empty for System), who name, kind, record id and name, field, old, new, time; also the starter's `action` and `subject`.
- `skills`: company, name, comparison key. `positions`: company, number (order added), code name, title, location and its key, status, date opened, version. `position_skills`: the links; the app may delete only these.

Personal data: names and work emails of staff, and who changed what.

## How it is built and run
- **Server:** Java 21, Spring Boot, `JdbcClient`, in `backend/`. **Screens:** React, TypeScript, Tailwind, TanStack Query, in `frontend/src/features/`.
- **Shared parts:** `history/History.java` (records every change, in the same `CompanyScope`), `web/CsvDownload.java` (only writer of CSV), `web/CleanText.java` (cleaning, comparison keys).
- A new table needs `company_id`, row level security, grants and sample rows in `backend/src/test/resources/db/sample/`.
- **First users:** `setup` creates a company and 8 `@example.com` users while there is none; a normal start creates one admin from `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` when there is no user (not on AWS).
- **AWS:** Terraform in `infra/` (ECS Fargate, RDS, CloudFront, Mumbai). A person starts every release. The app needs `TASK_COUNT` 1.
- **Tests:** JUnit, `*.test.tsx`, `e2e/` (tour data in `e2e/tour-data.mjs` has the longest values).

## What it can't do, and known gaps
- No modules beyond users, positions, skills and the change log. No email invitations or notices, no password change by choice, no early unlock, no deletion, no time limit on stored data.
- Text search is on the user list only. Filters take one value each and are not in the page address.
- Only Deactivate and the authenticator reset ask first.
- Only one app copy works (sessions in memory); `infra/README.md` still gives 2 for production.
- A temporary password does not cancel an emailed reset link.
- If the only admin who can act loses phone and recovery codes, or the password, database access is needed.
- The positions download would fail above about 65,000 matches. In a spreadsheet splitting at semicolons, text after a semicolon may run as a formula (all CSV files).
- No test measures layout or save speed; no recorded check at 360 px.
- Not tried: real browsers, load, backup restore, going back a version, the AWS setup. No outside availability check.
- Password reset by email and company sign-in are tested only against stand-ins.
