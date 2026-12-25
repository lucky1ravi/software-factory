# Threats: Room Booking

## In short
The design is safe enough for a test app with made-up data: the server checks the role and the owner, and both earlier Medium gaps (unlimited sign-in tries and the first manager password) are now closed in the design. What is left is Low. The one to remember is that passwords can be guessed over time, so the pause after wrong tries is needed before real data goes in.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `POST /api/sign-in` | Everyone | Accounts, sessions, the container's processor | 1, 2, 3, 5 |
| `POST /api/sign-out` | Everyone | The caller's own session | None: protected against forged calls |
| `GET /api/me` | Signed in | Own name and role | 4 |
| `GET /api/days/{day}` | Signed in | Rooms, names and titles for today to 14 days ahead | None: the requirements show this to everyone signed in |
| `POST /api/bookings` | Signed in | Bookings | None: every rule is checked on the server, under locks |
| `GET /api/my-bookings` | Signed in | Own bookings | None: the person comes from the session |
| `POST /api/bookings/{id}/cancel` | The owner or the manager | Bookings | None: owner or role is checked on the server |
| `GET /api/rooms` | Manager | Rooms and booking counts | None: staff get 403 |
| `POST /api/rooms` | Manager | Rooms | None: staff get 403, the name is shown as plain text |
| `POST /api/rooms/{id}/remove` | Manager | Rooms and their future bookings | None: staff get 403, the number is confirmed |
| `GET /api/people` | Manager | Names, email addresses, roles | None: staff get 403, no hash is shown |
| `POST /api/people` | Manager | Accounts | 6 |
| `POST /api/people/{id}/switch-off` | Manager | Accounts and their future bookings | 6 |
| `POST /api/people/{id}/password` | Manager | Passwords and sessions | 6 |
| `GET /health` | The load balancer | Says only that the app runs | None: nothing private |
| Pages `/`, `/my-bookings`, `/rooms`, `/people` | Everyone | An empty page | None: no data until the server knows who it is |
| First start: makes the manager account | The app, whoever sets it up | The manager account | None: random password from Secrets Manager, replaced at go-live |
| Secrets Manager (database and first manager password) | The app, our own team | Database and manager sign-in | None: set by hand, never in code, Terraform or the go-live steps |
| Sessions in the container's memory | Everyone who reaches the app | Who is signed in, memory | 4 |
| Sign-in try counts in the container's memory | The app | Caller addresses, for one minute | 2, 3 |
| Table `app_user` | The app, our own team | Names, email addresses, password hashes | None: only hashes, database closed to the internet and encrypted |
| Table `room` | The app, our own team | Room names and sizes | None: nothing private |
| Table `booking` | The app, our own team | Who meets when, and titles | None: made-up data, database closed to the internet |
| Database backups | Our own team | All tables | None: kept 7 days, the database is encrypted |
| Logs in CloudWatch | Our own team | Events of the app | 6 |
| Release with GitHub Actions and Terraform | Our own team | The hosted app | None: standard set-up, tests can't reach the hosted database |

## Threats

### 1. Low: Passwords can be guessed over time
- Where: `POST /api/sign-in`
- Kind: Fake identity
- How: Someone who knows or guesses a work email tries common passwords of 8 characters, also on the manager account. The limit of 30 tries a minute only slows this down, and still allows thousands of tries a day from one address.
- Fix: Nothing now, as the data is made up and the requirements put the pause after wrong tries under "Later". The person who approves should decide on the pause again before real people's data goes in.
- Test: Given real data is planned, when go-live is checked, then the pause after wrong tries is built.

### 2. Low: Someone in the office can stop others from signing in
- Where: `POST /api/sign-in`
- Kind: Block the service
- How: A colleague or a guest on the office network, which may share one caller address, sends 30 tries each minute. Others behind that address then get 429 when they try to sign in, for as long as it goes on.
- Fix: Nothing now. It takes someone inside the office, people who are signed in keep working, and the design says this itself.
- Test: Given 30 tries in a minute from one address, when a person who is already signed in from it books a room, then the booking is made.

### 3. Low: A bot with many addresses can still slow the app
- Where: `POST /api/sign-in`
- Kind: Block the service
- How: The limit counts each address by itself. A stranger who sends from many addresses at once can keep the half processor busy with password checks.
- Fix: Nothing now, for a test app in one office. Before real use, decide whether to cap the password checks that run at the same time.
- Test: Given such a cap is built, when many addresses try at once, then a signed-in person can still open a day.

### 4. Low: Visitors who never sign in may fill the memory
- Where: Sessions in the container's memory
- Kind: Block the service
- How: Spring Security by default can start a session for a visitor who isn't signed in, to hold the token against forged calls or to remember the refused call. A bot that drops its cookie each time could pile up sessions that stay for 8 hours.
- Fix: Keep that token in its own cookie, don't remember refused calls, and start a session only at a successful sign-in.
- Test: Given 1,000 calls without cookies and without signing in, when they are done, then the app holds no new session.

### 5. Low: The time to answer can show which accounts exist
- Where: `POST /api/sign-in`
- Kind: See data
- How: The answer is the same for all refusals, but an unknown or switched-off email may be answered faster if no password is checked. A stranger can then learn which addresses have accounts.
- Fix: Run one password check for every try that is within the limit, against a dummy hash when there is no active account.
- Test: Given an unknown, a switched-off and an active email, when each is tried with a wrong password, then each runs exactly one password check.

### 6. Low: Nobody can tell later what the manager did to an account
- Where: `POST /api/people`, `POST /api/people/{id}/switch-off`, `POST /api/people/{id}/password`
- Kind: Deny an action
- How: The manager can set a person's password, sign in as them and book or cancel. No record says that the password was set, or when.
- Fix: Write one log line for each of these three actions, with the time and the two account numbers, and no email or password.
- Test: Given the manager sets a password, when the log is read, then one line shows who did it, for which account and when.

## Handled well
- Every call reads the account again, so a switched-off account or a new password ends old sessions at once.
- The sign-in limit runs before any password check and uses only the last entry in `X-Forwarded-For`.
- The first manager password is random, set by hand, never written down in code or steps, and replaced at go-live.
- The person is taken from the session, a new account is always staff, and the cancel call checks the owner on the server.
- Locks in a fixed order and the database rule `booking_no_overlap` hold when calls come at once.
