# Room Booking

A web app for one office to book meeting rooms. Test app with made-up data only. Spring Boot (Java 21), React, PostgreSQL 16; one container serves both the API and the screens. All days and times are India time (Asia/Kolkata), by the server's clock.

## People
- **Staff member:** sees rooms and bookings, books, cancels their own bookings.
- **Office manager:** all of that, plus rooms, accounts and cancelling anyone's booking. Made once from `FIRST_ADMIN_EMAIL` and `FIRST_ADMIN_PASSWORD` (name "Office manager"). The app can't add another manager. Accounts added in the app are always staff.

## What it does

### Sign in (not signed in)
Email and password; no self sign-up. Every failure (wrong, unknown, switched off, locked) says "Email or password is wrong". 5 wrong passwords lock the account for 15 minutes; a correct sign-in resets the count. At most 30 tries a minute per caller address (second-to-last `X-Forwarded-For` entry), held in memory: "Too many tries. Wait a minute." Sign out is on every screen.

### Menu
Rooms, My bookings; the manager also has Manage rooms and People. Staff who open `/rooms` or `/people` see "Only the office manager can use this page"; the API refuses them.

### Rooms (`/`, `?day=YYYY-MM-DD`)
- Day picker: today and the next 14 days, all weekdays. Other days are refused and the screen goes to today.
- Each room in use: name, size, a bar from 08:00 to 20:00, bookings with time, title, who booked ("(you)" on own), and free times. Today, past time shows as "Already started, can't be booked".
- "No rooms yet" when there are none. If loading fails, nothing is shown as free.
- **Book <room>** opens a dialog: room, day, start, end, title; shows "You have N of 3 bookings to come". No button when a room has no free time left.
- The manager has **Cancel** on every booking that hasn't started.

### My bookings (`/my-bookings`)
Own bookings from today on, earliest first: day, time, title, room, and "N of 3 bookings still to come". Cancelled ones stay, struck through, with the reason: by you, by the office manager, room removed (or account switched off). **Cancel** until the start. "You have no bookings" when empty.

### Manage rooms (`/rooms`, manager)
- Rooms in use with size and number of bookings to come.
- **Add a room:** name (1 to 50 characters, unique among rooms in use, ignoring case), size (whole number, 1 or more). A removed room's name can be used again. Names and sizes can't be changed.
- **Remove:** shows how many bookings will be cancelled and asks to confirm, also for 0. If the number changed meanwhile, nothing happens and it asks again. Future bookings are cancelled; one going on and past ones are kept. Can't be undone.

### People (`/people`, manager)
- All accounts, switched-off ones marked.
- **Add a person:** name (1 to 100 characters), email (up to 254, stored lower case, unique among active accounts), first password. The manager gives it to them outside the app.
- **Set password:** for any active account, also their own. Ends all that person's sessions and any lock.
- **Switch off:** not their own account. Shows how many future bookings will be cancelled and asks to confirm (asks again if the number changed). The person is signed out and can't sign in; started and past bookings are kept. Can't be undone; the email can be used for a new account.

## Rules
- Passwords: at least 8 characters, at most 72 bytes; stored as BCrypt (cost 12).
- Booking: steps of 30 minutes, 08:00 to 20:00, end after start, at most 2 hours, title 1 to 100 characters (spaces around it don't count).
- Start must be later than now; today and up to 14 days ahead.
- At most 3 bookings per person that are not cancelled and not ended. Same limits for the manager.
- Bookings of one room never overlap (app check under locks, and a database exclusion constraint). One may start when another ends. A person may hold two rooms at the same time.
- Sending the identical booking again returns the existing one.
- Cancel: own, or any for the manager, until the start. Cancelling a cancelled booking changes nothing and says so.
- Who sees what: everyone signed in sees all names and titles on the day view; signed out, no data. Only the manager sees email addresses and the account list.
- Sessions: in memory, end after 8 hours unused, at restart, on switch-off or new password. Cookies are same-site strict; anti-forgery token on changes.
- No email or other messages are sent.

## Calls
`POST /api/sign-in` (form), `POST /api/sign-out`, `GET /api/me`, `GET /api/days/today`, `GET /api/days/{day}`, `POST /api/bookings`, `POST /api/bookings/{id}/cancel`, `GET /api/my-bookings`; manager: `GET|POST /api/rooms`, `POST /api/rooms/{id}/remove`, `GET|POST /api/people`, `POST /api/people/{id}/password`, `POST /api/people/{id}/switch-off`. `/health` and `/actuator/health/**` are open.

## Data
PostgreSQL, changes run by Flyway.
- `app_user`: name, email, password hash and version, role (`staff`, `manager`), failed tries, lock, switched-off time.
- `room`: name, size, removed time.
- `booking`: room, person, title, start, end, cancelled time, reason (`owner`, `manager`, `room_removed`, `account_off`).
- The app's database login can read, add and change these, not delete. Nothing is purged.
- Tables from the starter (`V1` to `V3`: companies, users, history and so on) remain unused.
- `V5` adds Neem (4), Tulsi (8), Banyan (20).

## Running it
Locally: `docker compose up --build`, port 8080. AWS: Terraform in `infra/` (CloudFront, firewall, load balancer with sticky sessions, ECS Fargate, RDS, secrets, logs, alarms; Terraform 1.11 or newer), released by a GitHub workflow. The sign-in limit and sessions assume one container.

## What it can't do, and known gaps
- No own password change, forgotten-password email, second factor, company sign-in, history of changes, switching an account on again, changing a room or a booking, seeing past days, or head counts.
- A forgotten manager password needs database access. Anyone who knows an email can lock that account for 15 minutes.
- No decision on how long data is kept; no cap on password checks at once.
- The browser journey test is skipped and none covers the new screens.
- `.env.example`, `compose.yaml` and `infra/README.md` still name starter settings and features (`APP_SECRET_KEY`, `FIRST_COMPANY`, 12 characters, mail, company sign-in). Unused mail and sign-in packages may remain.
- Terraform not yet applied to a real account; load targets untested.
