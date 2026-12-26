# Handover: Room Booking, booking the office's meeting rooms

## For users
- **Everyone** signs in with an email address and a password, picks a day and sees every room with its size, what is booked, who booked it and what is free.
- You can book today (times not yet started) and the next 14 days, any day of the week, between 08:00 and 20:00, in half hours. A booking needs a short title.
- One booking is at most 2 hours. You can have at most 3 bookings still to come. A booking stops counting when it ends or is cancelled.
- **My bookings** shows yours from today on. You can cancel until a booking starts. If the office manager cancelled it, or removed the room, it says so there. No email is sent.
- **The office manager** also adds and removes rooms, cancels anyone's booking, adds people and gives them a first password, sets new passwords and switches off accounts. The limits apply to the manager too.
- All times are India time. It is made for phones and laptops. It is a test app: use only made-up data.

## How to show it
1. Sign in as the office manager. You see today's rooms: Neem (4), Tulsi (8) and Banyan (20) on a new installation.
2. Open **People**, add a made-up name, email and a first password of 8 or more characters. It says the person can now sign in.
3. Sign out and sign in as that person. Pick tomorrow, press **Book Tulsi**, choose 10:00 to 11:00, enter "Team stand-up", press **Book room**. The booking shows under the person's name.
4. Press **Book Tulsi** again, choose 10:30 to 11:30 with another title. It says the time is taken and nothing is booked.
5. Open **My bookings** and press **Cancel**. It shows "Cancelled by you" and the time is free again.
6. Book once more, sign out, sign in as the manager, pick that day and press **Cancel** on the booking. The person's **My bookings** would show "Cancelled by the office manager".
7. Open **Manage rooms**, add a room, then press **Remove**. It says how many bookings will be cancelled before you confirm.

## How to run it
On your own computer (from `README.md`): copy `.env.example` to `.env`, fill it in, run `docker compose up --build`, and open http://localhost:8080, where the sign-in page shows.

On AWS: follow the release plan for the first start (Terraform, then the **Release** workflow) and `infra/README.md`. These documents do not record that it has been done. You need Terraform 1.11 or newer.

| Setting | What it is for |
| --- | --- |
| `FIRST_ADMIN_EMAIL`, `FIRST_ADMIN_PASSWORD` | Make the office manager at the first start. 8 characters to 72 bytes. Ignored once a manager exists, and the email can't be changed in the app. The log says "Made the first office manager." |
| `DB_URL`, `DB_APP_USER`, `DB_APP_PASSWORD`, `DB_OWNER_USER`, `DB_OWNER_PASSWORD` | The database. The app's own login must not be a superuser or own the tables |
| `COOKIE_SECURE` | Leave at its default except on your own computer without HTTPS |
| `APP_SECRET_KEY`, `FIRST_COMPANY` | No longer used by the app. `compose.yaml` still asks for `APP_SECRET_KEY` |

- **First password:** the app does not ask you to change it. Set a new one at once under **People**, **Set password** on your own account.
- **Data:** people, rooms and bookings are in PostgreSQL. The app never deletes them. The database needs the `btree_gist` extension, which the first start switches on. On AWS, backups are kept 7 days; a restore has not been tried.
- **Jobs:** none.
- **Restarts:** everyone has to sign in again. A session also ends after 8 hours without use.
- **If a first start fails:** correct the setting and start again. A missing manager is made at the next start. A `terraform apply` or database change that stops half-way has not been tried.
- **Health:** `/actuator/health/readiness` answers 200 when the app is ready.

## When something goes wrong
| What you see | Likely cause | What to do |
| --- | --- | --- |
| "Email or password is wrong" | A wrong entry, a switched-off account, or a 15-minute lock after 5 wrong tries (the message is the same) | Wait 15 minutes, or the manager sets a new password, which also ends the lock |
| "Too many tries. Wait a minute." | More than 30 sign-in tries in a minute from one address, such as the whole office behind one | Wait a minute |
| "That time is taken: …" | Someone booked it first | Pick another time or room |
| "You already have 3 bookings to come. The limit is 3." | The limit | Cancel one, or wait until one ends |
| "… today has already started. Pick … or later." | The start time has passed | Pick a later time |
| "… was removed by the office manager." | The screen is old | Close the box and pick another room |
| "The connection was lost, so we can't say that this is booked." | Network | Check **My bookings** before trying again |
| "… now has N bookings to cancel. Check this and confirm again." | Bookings changed while the manager was asked | Check the number and confirm again |
| The app doesn't start: "There is no office manager yet" | The two first-manager settings are empty | Set them and start again |
| The app doesn't start and the log names `btree_gist` | The database does not allow the extension | Get a developer |
| The manager is locked out or forgot the password | Nobody else can reset it in the app | Wait 15 minutes for a lock. For a forgotten password, someone with database access has to help |

## What is not done
**Left out on purpose:** self sign-up, email or other messages, asking how many people are coming, other limits for the manager. **For later:** changing your own password, switching an account back on, changing a room's name or size, changing a booking without cancelling it.

**Removed from the starting code:** two-step codes and recovery codes, company sign-in, password reset by email, the team page and the history of changes. Its old database tables remain, unused. Sign-in is weaker than before, which is acceptable only with made-up data.

**Known to be missing or untested:**
- There is no browser journey test of the new screens; the old one is skipped. The release plan says the screens were never checked in a real browser, so try them on a phone and a laptop.
- Terraform has not been applied to a real AWS account. The load targets and the database change on Amazon RDS are untried.
- Anyone who knows an email address can lock that account for 15 minutes.
- There is one office manager, and the app has no way to add another.
- Before any real people's data: decide how long data is kept, and on a cap on password checks running at once.
- While writing this handover, no tests or commands were run.

**Documents still describing the starting code** (not changed here):
- `.env.example`: says 12 characters and a change at first sign-in, and lists `APP_SECRET_KEY`, `FIRST_COMPANY`, mail and company sign-in settings, which the app no longer uses.
- `compose.yaml`: requires `APP_SECRET_KEY` and passes `FIRST_COMPANY`.
- `infra/README.md`: says the first password is changed at first sign-in, and has a section on password by email and company sign-in, which no longer exist.

## Documents
| Document | What changed in it |
| --- | --- |
| `README.md` | Rewritten where it described the starting code: what the app is, first sign-in, the office's rules, the browser test, what is protected, what is not there |
