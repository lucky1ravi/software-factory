# Threats: Room Booking

## In short
The design is sound on who may do what: the server checks the role and the owner, ends old sessions, and guards against overlaps. Two gaps need a small change: anyone on the internet can keep the small container busy with sign-in tries, and the first manager password may end up written in the go-live steps. Password guessing stays possible because the requirements leave the pause for later, so only made-up data should go in.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `POST /api/sign-in` | Everyone | Accounts, sessions, the container's processor | 1, 3, 4, 5 |
| `POST /api/sign-out` | Everyone | The caller's own session | None: protected against forged calls |
| `GET /api/me` | Signed in | Own name and role | None: only the caller's own data |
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
| `GET /health` | Everyone | Says only that the app runs | None: nothing private |
| Pages `/`, `/my-bookings`, `/rooms`, `/people` | Everyone | An empty page | None: no data until the server knows who it is |
| First start: makes the manager account | The app, whoever sets it up | The manager account | 2 |
| Secrets Manager (database and first manager password) | The app, our own team | Database and manager sign-in | 2 |
| Sessions in the container's memory | Everyone who reaches the app | Who is signed in, memory | 4 |
| Table `app_user` | The app, our own team | Names, email addresses, password hashes | None: only hashes, database closed to the internet and encrypted |
| Table `room` | The app, our own team | Room names and sizes | None: nothing private |
| Table `booking` | The app, our own team | Who meets when, and titles | None: made-up data, database closed to the internet |
| Database backups | Our own team | All tables | None: kept 7 days, the database is encrypted |
| Logs in CloudWatch | Our own team | Events of the app | 6 |
| Release with GitHub Actions and Terraform | Our own team | The hosted app | None: standard set-up, tests can't reach the hosted database |

## Threats

### 1. Medium: A bot can stop the app by sending sign-in tries
- Where: `POST /api/sign-in`
- Kind: Block the service
- How: A stranger sends a few sign-in tries each second, with any email and password. Each one costs a slow password check on a container with half a processor, so staff can no longer open days or book. Nothing limits the tries.
- Fix: Before any password check, the app allows at most 30 sign-in tries a minute from one caller address and answers 429 "Too many tries. Wait a minute." after that. The address is the last one in `X-Forwarded-For`, which the load balancer adds, and the counts are kept in memory and dropped after a minute.
- Test: Given 30 sign-in tries from one address within a minute, when the 31st arrives with a different made-up `X-Forwarded-For` entry in front, then it's answered 429 without a password check, and a try from another address is still checked.

### 2. Medium: The first manager password may be written down where others read it
- Where: The go-live steps under "What I assumed", and the first start
- Kind: Gain rights
- How: The design says that the go-live steps name the manager's email and first password. If the value is written there or in the code, anyone who reads it can sign in as the manager from the internet, as nothing makes the manager change it.
- Fix: The go-live steps say only where to put the password in Secrets Manager, never its value. It is made at random with at least 16 characters, is not in the code or Terraform files, and the last go-live step is that the manager sets a new one.
- Test: Given the finished code and go-live steps, when they are searched, then no manager password is in them; and given the go-live steps are done, when someone signs in with the first password, then it's refused.

### 3. Low: Passwords can be guessed over time
- Where: `POST /api/sign-in`
- Kind: Fake identity
- How: Someone who knows or guesses a work email tries common passwords of 8 characters, also on the manager account. The requirements put the pause after wrong tries under "Later", and the limit in threat 1 only slows this down.
- Fix: Nothing now, as the data is made up. The person who approves the requirements should decide on the pause again before real people's data goes in.
- Test: Given real data is planned, when go-live is checked, then the pause after wrong tries is built.

### 4. Low: Visitors who never sign in may fill the memory
- Where: Sessions in the container's memory
- Kind: Block the service
- How: Spring Security by default can start a session for a visitor who isn't signed in, to hold the token against forged calls. A bot that drops its cookie each time could pile up sessions that stay for 8 hours.
- Fix: Keep that token in its own cookie and start a session only at a successful sign-in.
- Test: Given 1,000 calls without cookies and without signing in, when they are done, then the app holds no new session.

### 5. Low: The time to answer can show which accounts exist
- Where: `POST /api/sign-in`
- Kind: See data
- How: The answer is the same for all refusals, but an unknown or switched-off email may be answered faster if no password is checked. A stranger can then learn which addresses have accounts.
- Fix: Run one password check for every try, against a dummy hash when there is no active account.
- Test: Given an unknown, a switched-off and an active email, when each is tried with a wrong password, then each runs exactly one password check.

### 6. Low: Nobody can tell later what the manager did to an account
- Where: `POST /api/people`, `POST /api/people/{id}/switch-off`, `POST /api/people/{id}/password`
- Kind: Deny an action
- How: The manager can set a person's password, sign in as them and book or cancel. No record says that the password was set, or when.
- Fix: Write one log line for each of these three actions, with the time and the two account numbers, and no email or password.
- Test: Given the manager sets a password, when the log is read, then one line shows who did it, for which account and when.

## Handled well
- Every call reads the account again, so a switched-off account or a new password ends old sessions at once.
- A new session number at sign-in, a cookie that scripts can't read, HTTPS only and protection against forged calls are on by default.
- The person is taken from the session, the role of a new account is always staff, and the cancel call checks the owner on the server.
- Locks in a fixed order and the database rule `booking_no_overlap` hold when calls come at once.
- There is no built-in password, and passwords, email addresses and titles stay out of the logs.
