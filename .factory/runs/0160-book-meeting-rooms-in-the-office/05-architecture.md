# Design: Room Booking

## In short
We build one new application, Room Booking, with one PostgreSQL database. It serves the screens and answers their calls from one container on AWS in Mumbai. It costs about US$ 68 a month. Easiest to get wrong is two people booking the same time, so the app handles bookings of a room one by one, and the database itself refuses an overlap. The app is open to the internet, and this version has no pause after wrong passwords, so it should hold only made-up data for now.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot, with its own parts for web, security, data and health | Our standard |
| Front end | React with TypeScript, Vite and Tailwind | Our standard. The screens must tell people when the connection is lost (REQ-5.e, REQ-7.c), and plain server pages can't |
| Database | PostgreSQL 16 on Amazon RDS | Our standard |
| Runs on | One Fargate container behind a load balancer, in Mumbai | Our standard, but the front end is inside the container: adr/1-serve-everything-from-one-container.md |
| Set up and delivered with | Terraform and GitHub Actions | Our standard |
| Passwords and keys | AWS Secrets Manager | Our standard |
| Logs | Amazon CloudWatch | Our standard |
| Tests | JUnit and Playwright | Our standard |

The builder takes the versions from the official project pages. This design names none beyond our standards.

## New in the stack
- Flyway, which runs each database change exactly once: REQ-18.a fails without it. If the app put in the three first rooms at every start, a removed room would come back (adr/2-run-database-changes-with-flyway.md).
- `btree_gist`, an extension that comes with PostgreSQL 16: REQ-8 says "never". Without it, one later piece of code that forgets the lock could store an overlap. With it, the database refuses (adr/3-let-the-database-refuse-overlaps.md).

## Parts
| Part | Today | After this |
| --- | --- | --- |
| Screens (React) | Doesn't exist | Sign in, Rooms, My bookings, Manage rooms, People, and the page "Only the office manager can use this page", as in the prototype |
| Accounts (in the app) | Doesn't exist | Signs people in and out, adds people, switches off accounts, sets passwords |
| Rooms (in the app) | Doesn't exist | Adds and removes rooms |
| Bookings (in the app) | Doesn't exist | Shows a day, books and cancels. The only place that holds the office rules |
| Database | Doesn't exist | Keeps accounts, rooms and bookings |

Accounts, Rooms and Bookings are packages in one Spring Boot application, not separate services.

The pages have the addresses `/` (with `?day=2026-12-26` for a day), `/my-bookings`, `/rooms` and `/people`. The app answers each with the same empty page, which then asks for the data. A small switch in our own code picks the screen, so no routing library is needed.

## Main flow
```mermaid
sequenceDiagram
  Person->>App: Book Neem, 26 Dec, 09:00 to 10:00, "Team stand-up"
  App->>App: Signed in? Title, steps, hours and length right?
  App->>Database: Start a transaction. Lock the person, then the room
  App->>App: Read the clock now, after the locks
  App->>Database: Same booking there already? Start and day allowed? Room in use? Time free? Fewer than 3 to come?
  alt Everything is right
    App->>Database: Save the booking and commit
    App-->>Person: "Booked Neem, Sat 26 Dec, 09:00–10:00"
  else Something is wrong
    App->>Database: Undo
    App-->>Person: The reason, and "Nothing was booked"
  end
```

**Remove a room**
1. The manager sees how many future bookings will be cancelled, and confirms.
2. The app locks the room and counts again.
3. If the number differs from what the manager saw, nothing changes and the screen asks again with the new number.
4. Otherwise the app removes the room and cancels those bookings, all in one transaction.

Switching off an account works the same way, with a lock on the person.

## API
All calls exchange JSON, except the sign-in form. Days are `2026-12-26` and times are `09:00`, always in India time. A refusal has a fixed code, and a sentence for the screen. For every call except signing in and out:
- Someone who isn't signed in, or whose account is switched off, gets 401. The screen then drops all data and shows the sign-in page.
- A staff member gets 403 on a call that is only for the manager.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| `POST /api/sign-in` | Everyone | Takes email and password, and starts a session with a new number | 401 "Email or password is wrong": the same answer for a wrong password, an unknown email and a switched-off account. 429 "Too many tries. Wait a minute." after 30 tries in a minute from one caller address, before any password check | REQ-1, REQ-3, REQ-4 |
| `POST /api/sign-out` | Everyone | Ends the session on the server and deletes the cookie | Never | REQ-1 |
| `GET /api/me` | Signed in | Name and role | 401 | REQ-1 |
| `GET /api/days/{day}` | Signed in | Rooms in use with size and bookings (id, start, end, title, name of the person, mine or not, started or not). Also today's date, the time now, the last day that can be booked, the first start still open, and how many bookings I have to come | 400 for a day before today or more than 14 days ahead | REQ-5, REQ-6, REQ-11, REQ-12 |
| `POST /api/bookings` | Signed in | Books: room, day, start, end, title. If the same person already has exactly this booking, it returns that one | 400 for the title, the steps, 08:00 to 20:00, the end before the start, more than 2 hours, a day or start that isn't allowed. 409 when the time is taken, the person has 3 to come, or the room was removed | REQ-7 to REQ-12, REQ-18.d |
| `GET /api/my-bookings` | Signed in | My bookings from today on, earliest first, cancelled ones marked with the reason | 401 | REQ-13, REQ-16 |
| `POST /api/bookings/{id}/cancel` | The owner or the manager | Cancels until the start. If it's cancelled already, it says so and changes nothing | 403 for another person's booking, 404 when there is none, 409 when it has started | REQ-14, REQ-15 |
| `GET /api/rooms` | Manager | Rooms in use, how many future bookings each has, and whether a booking is going on | 403 | REQ-18 |
| `POST /api/rooms` | Manager | Adds a room: name and size | 400 for an empty name or a size that isn't a whole number of 1 or more, 409 for a name in use | REQ-17 |
| `POST /api/rooms/{id}/remove` | Manager | Takes the number of bookings that the manager confirmed. Removes the room and cancels its future bookings | 409 with the new number when it changed. A second call says that the room is removed already | REQ-18 |
| `GET /api/people` | Manager | Everyone, with email, role, switched off or not, and how many future bookings | 403 | REQ-2, REQ-3 |
| `POST /api/people` | Manager | Adds a staff account: name, email, first password | 400 for an empty name or email, or a password that is too short or too long. 409 for an email address in use | REQ-2 |
| `POST /api/people/{id}/switch-off` | Manager | Takes the confirmed number. Switches off the account and cancels its future bookings | 409 for the manager's own account, or with the new number when it changed. A second call says that it's off already | REQ-3 |
| `POST /api/people/{id}/password` | Manager | Sets a new password and ends all sessions of that person | 400 when it's too short or too long, 409 when the account is switched off | REQ-4 |

`GET /health` is for the load balancer only. It says that the app runs, and nothing else.

## Easy to get wrong
- **Two people book the same time:** the app locks the room's row before it looks for a clash, so the second person waits, and is then told that the time is taken. If code ever skips the lock, the database rule `booking_no_overlap` refuses. The app shows that refusal as "taken" too, not as an error.
- **One person sends two bookings at once:** the lock on the person's row makes the second one count the first. So a person with 2 bookings never gets 4.
- **Book is pressed twice, or tried again after a lost connection:** the button is off while a call runs. The server also looks for the same person, room, times and title, before it checks "taken" and the limit of 3. It returns the booking that is there, so nobody reads "taken" about their own booking.
- **Locks in a different order block each other:** the order is always person, room, then bookings by id. A removal takes the room, then its bookings. A switch-off takes the person, then their bookings. Each looks again under the lock whether the person or room is still active.
- **The clock:** "started", "ended" and "14 days ahead" come from the server's clock in the zone `Asia/Kolkata`, read after the locks. A booking has started when its start is now or earlier. It has ended when its end is now or earlier. The screens never use the device's date, and tests can set the clock.
- **Cancelling many bookings at once:** only the manager can do it, after confirming the exact number. It can't be undone in the app. The rows stay, with the time and the reason, so a developer can see what was cancelled. The daily backups are kept for 7 days.
- **A session that should have ended:** each call reads the account again. It refuses when the account is off, or when the password changed after the sign-in. If the manager changes their own password, they are signed out too, and sign in with the new one.
- **A bot that keeps trying to sign in:** each password check is slow on purpose, so many of them could stop the small container. Before any password check, the app counts the tries of each caller address, right or wrong. It checks at most 30 in any 60 seconds, and answers the rest with 429. The address is the last entry in `X-Forwarded-For`, which the load balancer adds. The entries before it can be made up by the caller, so they are never used. The counts are in the container's memory, and each is dropped after a minute. Refused tries don't count, so people get in again after a minute at most, unless a bot shares their address.
- **Going back after signing out:** no page or answer may be kept by the browser (`Cache-Control: no-store`). Signing out loads the sign-in page anew, and a page that comes back from the browser's memory first asks `/api/me`. If the call to sign out fails, the screen says "You may still be signed in. Try again."
- **Lost connection:** each call gives up after 10 seconds. When a person picks another day, the old day goes away at once, and a late answer for it is ignored. A failed booking says to check My bookings and try again, and never "booked".
- **Safe settings are on by default:** HTTPS only, a session cookie that scripts can't read, Spring Security's protection against forged calls, and titles and names shown as plain text. A developer switches off "HTTPS only" on purpose, on their own computer. There is no built-in password: without a manager account and without the secret, the app refuses to start.
- **A new version:** the new container starts beside the old one, and the load balancer keeps each person on one of them. Sessions are in the container's memory, so everyone signs in once more after a release or a restart. No booking is lost.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| Open a day | 95% of calls in under 500 ms | Load test with 50 people at once, 10 rooms and full days |
| Book or cancel | 95% of calls in under 500 ms | Load test with 50 people at once in different rooms |
| Sign in | 95% of calls in under 2 seconds, because checking a password is slow on purpose | Load test with 5 sign-ins at once, and at most 30 a minute. The other load tests spread their sign-ins in the same way, with the limit left on |
| Limit on sign-in tries | The 31st try in a minute from one address gets 429 without a password check | JUnit test: the 31st try has another made-up entry in front in `X-Forwarded-For` and is still refused. A try from another address is still checked |
| No overlap | Exactly 1 booking out of 20 calls at the same moment | JUnit test against a real PostgreSQL 16, repeated 50 times. Also with one person who has 2 bookings and sends 2 more |
| Screens | No sideways scrolling at 360 and 1366 pixels | Playwright runs the paths of the prototype at both widths |
| How long it may be down | At most 4 hours on a working day | Restore a backup into a new database once before go-live, and measure the time |
| How much data may be lost | At most 10 minutes | The same restore, to a chosen minute |

## What I assumed
- A small company: 50 people, 10 rooms at most, and about 100 bookings a week.
- The company has a domain name, and this app gets an address under it. The load balancer needs that for HTTPS. The go-live steps name the address, and the manager's name and email.
- One hosted installation is enough. Development and automatic tests use a throwaway PostgreSQL on the developer's computer or in GitHub Actions. They have their own passwords and no access to the hosted database.
- The first office manager is made at the first start. The password comes from Secrets Manager, and is ignored once a manager exists.
- The go-live steps say only where in Secrets Manager to put that first password, never its value. It is made at random, with 16 or more characters, and put there by hand before the first start. Its value is never in the code, the Terraform files or the steps. As the last go-live step, the manager signs in and sets a new one under People. After that, the first password is refused.
- People in the office may share one caller address. So after a release, when everyone signs in again, some of them may have to wait a minute.
- A password has 8 characters to 72 bytes, which is the most that the usual method (bcrypt) can check. Only its hash is stored. A longer one is refused with a clear message.
- A name has at most 100 characters, a room name 50 and an email address 254. Spaces around them are cut off. Capital letters make no difference when two emails or room names are compared.
- A person is signed out after 8 hours without a click.
- The container has a public address, because that avoids a paid gateway. It accepts calls only from the load balancer. The database has no public address, accepts calls only from the container, and is encrypted.
- `02-prd.md` leaves the pause after wrong passwords for "Later". That is fine for made-up data. The limit of 30 tries a minute protects the container, but only slows down guessing. Build the pause before real people's data goes in.

## Not needed now
- Redis, or a table for sessions: one container keeps them, and signing in again after a release does no harm.
- A queue, a timer or emails: "to come" and "ended" are worked out from the clock, and no requirement sends a message.
- A second container, or a database in two zones: the targets allow a restart or a restore.
- Alarms: for a test app in one office, people will notice. AWS restarts a container that stops answering.
- Screens that refresh by themselves: the server refuses a booking that no longer fits, and the screen then loads the day again.
- A way for the manager to get in after forgetting their own password: no requirement asks for it. Until then, a developer with access to the database has to set a new one.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | Sign-in and sign-out calls. Pages hold no data until `/api/me` says who it is, and nothing is kept by the browser |
| REQ-2 | `POST /api/people`, only for the manager, always makes a staff account. The database allows an email only once among active accounts |
| REQ-3 | `POST /api/people/{id}/switch-off` with the confirmed number. Each call checks the account again |
| REQ-4 | `POST /api/people/{id}/password` changes the hash and the password version, which ends the person's sessions |
| REQ-5 | `GET /api/days/{day}`. The first database change puts in Neem, Tulsi and Banyan. A failed load clears the rooms and says so |
| REQ-6 | The day call returns the name and title of each booking, and only to people who are signed in |
| REQ-7 | `POST /api/bookings` checks every rule on the server and gives the reason. The screen says "booked" only after the server's answer |
| REQ-8 | The lock on the room, the database rule against overlaps, and the check for the same booking. An end at 11:00 and a start at 11:00 don't overlap |
| REQ-9 | Checked in the booking call for everyone, and once more by the database |
| REQ-10 | Counted under the lock on the person: not cancelled, and the end is still to come. The same for the manager |
| REQ-11 | Checked in the booking call with the server's clock, for all seven weekdays. The same for the manager |
| REQ-12 | The server turns every day and time into India time. The screens show the text they get |
| REQ-13 | `GET /api/my-bookings`, which finds the person from the session and never from the call |
| REQ-14 | The cancel call locks the booking, then checks the owner, "already cancelled" and "started", in this order |
| REQ-15 | The same cancel call, which lets the manager cancel for anyone |
| REQ-16 | Each cancelled booking keeps its reason and its room, and stays in My bookings until its day has passed. The app has no way to send email |
| REQ-17 | `POST /api/rooms`, only for the manager. The database allows a name only once among rooms in use |
| REQ-18 | `POST /api/rooms/{id}/remove` with the confirmed number. The room is marked as removed, never deleted. A booking that is going on stays |
| REQ-19 | The layout of the prototype, tested at 360 and 1366 pixels |
