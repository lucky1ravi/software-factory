# Room Booking

A web app for one office to book meeting rooms. Test app with made-up data only. Spring Boot (Java 21), React, PostgreSQL 16; one container serves both the API and the screens. All days and times are India time (Asia/Kolkata), by the server's clock. Bench Tracker, another app, can read today's bookings.

## People
- **Staff member:** sees rooms and bookings, filters rooms by video screen, books up to 2 hours at once, cancels their own bookings.
- **Office manager:** all of that, but books up to 3 hours at once, and manages rooms (including the screen mark), accounts and anyone's bookings. Made once from `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` (name "Office manager"). The app can't add another manager. Accounts added in the app are always staff.
- **Another app (Bench Tracker):** its server reads today's bookings with its key. It can do nothing else.

## What it does

### Sign in (not signed in)
Email and password; no self sign-up. Every failure (wrong, unknown, switched off, locked) says "Email or password is wrong". 5 wrong passwords lock the account for 15 minutes; a correct sign-in resets the count. At most 30 tries a minute per caller address (second-to-last `X-Forwarded-For` entry), held in memory: "Too many tries. Wait a minute." Sign out is on every screen.

### Menu
Rooms, My bookings; the manager also has Manage rooms and People. Staff who open `/rooms` or `/people` see "Only the office manager can use this page"; the API refuses them.

### Rooms (`/`, `?day=YYYY-MM-DD`)
- Day picker: today and the next 14 days, all weekdays. Other days are refused and the screen goes to today.
- Each room in use: name, size, "Video screen" if it has one (nothing otherwise), a bar from 08:00 to 20:00, bookings with time, title, who booked ("(you)" on own), and free times. Today, past time shows as "Already started, can't be booked".
- Tick **Only rooms with a screen**: filters in the page, without a server call. Stays when the day changes; off after a reload or leaving the screen.
- "No rooms yet" when there are none. "No rooms with a screen" when ticked and none has one. If loading fails, only the error shows and nothing is shown as free.
- Text names the person's own limit ("Up to 2 hours" or "3 hours"), at most 3 bookings to come.
- **Book <room>** opens a dialog: room (all rooms in use, also when filtered), day, start, end, title; shows "At most N hours", "You have N of 3 bookings to come", and in small grey text "Your name and title also show in Bench Tracker." At 3 bookings it says "You already have 3 bookings to come. Cancel one in My bookings to book another." and **Book room** is off; after a try, the server's answer shows and the button works again. No Book button when a room has no free time left.
- The manager has **Cancel** on every booking that hasn't started.

### My bookings (`/my-bookings`)
Own bookings from today on, earliest first: day, time, title, room, and "N of 3 bookings still to come". Cancelled ones stay, struck through, with the reason: by you, by the office manager, room removed (or account switched off). **Cancel** until the start. "You have no bookings" when empty.

### Manage rooms (`/rooms`, manager)
- Rooms in use with size, number of bookings to come and "Video screen" if set.
- **Add a room:** name (1 to 50 characters, unique among rooms in use, ignoring case), size (whole number, 1 or more), tick "Has a video screen" (off at first). A removed room's name can be used again. Names and sizes can't be changed.
- **Add screen / Take screen off:** saved at once. Bookings are not touched and nobody is told. A removed room gives "Not saved. <name> has been removed." After an unclear failure the list is reloaded.
- **Remove:** shows how many bookings will be cancelled and asks to confirm, also for 0. If the number changed meanwhile, it asks again. Future bookings are cancelled; one going on and past ones are kept. Can't be undone.

### People (`/people`, manager)
- All accounts, switched-off ones marked.
- **Add a person:** name (1 to 100 characters), email (up to 254, stored lower case, unique among active accounts), first password, given to them outside the app.
- **Set password:** for any active account, also their own. Ends all that person's sessions and any lock.
- **Switch off:** not their own account. Shows how many future bookings will be cancelled and asks to confirm (asks again if the number changed). The person is signed out and can't sign in; started and past bookings are kept. Can't be undone; the email can be used for a new account.

### Call for other apps (no screen)
`GET /api/apps/bookings/today`, header `Authorization: Bearer <key>` exactly once.
- 200, JSON, `Cache-Control: no-store`: `{"bookings": [...]}`, each with exactly `room`, `start`, `end` (`HH:mm` India time), `title` (as typed, plain text), `bookedBy` (name).
- All of today's bookings not cancelled, ended ones too, by start, then room name ignoring capitals, then booking id. Removed rooms and switched-off people are not left out or marked, so two entries of one room name may overlap. No pages.
- 401 without a correct key (a session doesn't count; also when no usable key is set). 404 with the key for any other path or method under `/api/apps/`. 500 if the list can't be read or the call can't be recorded; then no bookings are sent.
- The key is setting `APPS_BENCHTRACKER_KEY`, read at start: 32 or more visible ASCII characters, no spaces; anything else counts as none. Only its hash is kept in memory. No session, cookie or anti-forgery token. The key opens nothing outside `/api/apps/`.

## Rules
- Passwords: at least 8 characters, at most 72 bytes; BCrypt (cost 12).
- Booking: steps of 30 minutes, 08:00 to 20:00, end after start, title 1 to 100 characters (spaces around it don't count).
- Longest booking: staff 2 hours, office manager 3 hours, chosen on the server by role. The database allows 3 hours for anyone.
- Start must be later than now; today and up to 14 days ahead.
- At most 3 bookings per person that are not cancelled and not ended.
- Bookings of one room never overlap (app check under locks, and a database exclusion constraint). One may start when another ends. A person may hold two rooms at the same time.
- Sending the identical booking again returns the existing one.
- Cancel: own, or any for the manager, until the start. Cancelling a cancelled booking changes nothing and says so.
- Who sees what: everyone signed in sees all rooms, screen marks, names and titles on the day view; signed out, no data. Bench Tracker's key gives today's five facts above. Only the manager sees email addresses and the account list, and changes rooms.
- Call record: one entry per call under `/api/apps/` with time, app (`benchtracker` or `unknown`) and result (`answered`, `refused`, `failed`); no names, titles or keys. A list goes out only after its entry is saved. At most 100 `unknown` entries per India day; calls past that are refused without one. When very many unknown calls arrive at once, some get no entry. A refused call stays refused if it can't be recorded. Entries older than one year are deleted (1 minute after start, then every 6 hours). Which person in Bench Tracker looked is not recorded. Logs hold no key, name or title.
- Sessions: in memory, end after 8 hours unused, at restart, on switch-off or new password. Cookies are same-site strict; anti-forgery token on changes.
- No email or other messages are sent.

## Calls
`POST /api/sign-in` (form), `POST /api/sign-out`, `GET /api/me`, `GET /api/days/today`, `GET /api/days/{day}`, `POST /api/bookings`, `POST /api/bookings/{id}/cancel`, `GET /api/my-bookings`; manager: `GET|POST /api/rooms`, `POST /api/rooms/{id}/screen` (`{"screen": true|false}`; 400 without a value, 404 no such room, 409 removed), `POST /api/rooms/{id}/remove`, `GET|POST /api/people`, `POST /api/people/{id}/password`, `POST /api/people/{id}/switch-off`. Room and day answers include `screen`. For apps: `GET /api/apps/bookings/today`. `/health` and `/actuator/health/**` are open.

## Data
PostgreSQL, changes run by Flyway.
- `app_user`: name, email, password hash and version, role (`staff`, `manager`), failed tries, lock, switched-off time.
- `room`: name, size, `has_screen`, removed time.
- `booking`: room, person, title, start, end, cancelled time, reason (`owner`, `manager`, `room_removed`, `account_off`). Database rules include `booking_length` and `booking_no_overlap`.
- `app_call` (`V7`): `called_at`, `app`, `result`.
- The app's database login can't delete; on `app_call` it can only read and add, and run `delete_old_app_calls()`, which removes entries older than one year. Nothing else is purged.
- Tables from the starter (`V1` to `V3`) remain unused.
- `V5` adds Neem (4), Tulsi (8), Banyan (20). `V6` adds the screen mark and the 3-hour rule.

## Running it
Locally: `docker compose up --build`, port 8080; `.env` needs the two database passwords and the first manager's email and password, and `APPS_BENCHTRACKER_KEY` for the call. AWS: Terraform in `infra/` (CloudFront, firewall, load balancer with sticky sessions, ECS Fargate, RDS, secrets, logs, alarms; Terraform 1.11 or newer), released by a GitHub workflow. The sign-in limit assumes one container.

## What it can't do, and known gaps
- No own password change, forgotten-password email, second factor, company sign-in, history of changes, switching an account on again, changing a room's name or size, changing a booking, seeing past days, head counts, or equipment other than a video screen.
- Other apps get today only; they can't book or cancel. No screen for keys or for the call record.
- A forgotten manager password needs database access. Anyone who knows an email can lock that account for 15 minutes.
- Only the call record has a retention period; no cap on password checks at once.
- `infra/` does not create or pass `APPS_BENCHTRACKER_KEY`, so on AWS there is no key and Bench Tracker's page says "Today's bookings can't be loaded".
- `infra/firewall.tf` has request sampling on in three places: with a real key, AWS console users could read it.
- `infra/web.tf` has two `stickiness` blocks in one target group.
- On AWS the call record can't be read by whoever runs the app: only the app reaches the database.
- `.env.example` lacks `APPS_BENCHTRACKER_KEY=`, and still describes starter features (12-character password, change at first sign-in, mail, company sign-in), as does `infra/README.md`. AWS settings still pass `FIRST_COMPANY` and an unused secret key.
- The Bench Tracker line in the Book dialog is small grey text, easy to overlook; its fit at 360 px is unchecked.
- `infra/README.md` sets production to 2 containers, against the one-container assumption.
- Between CloudFront and the load balancer traffic is plain HTTP.
- One browser walk (`e2e/walks.mjs`) books a room; the older journey test with accessibility check is skipped. The pipeline's load test doesn't sign in.
- Terraform not yet applied to a real account (per `infra/README.md`); load targets untested.
- In Bench Tracker, which reads the call (its code not checked): the "You can't open this page" text names only admin pages, also for a Member refused "Today's rooms"; with two copies and sessions in memory, a deactivated or demoted person may keep access on the other copy, and a reactivated one an old session.
