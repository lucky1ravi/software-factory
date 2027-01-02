# Architecture

## In short
The password reset is a module inside the one Spring Boot application of smart-queue. It adds two pages, four calls, two tables, one column and one background job, and its code uses nothing that the app doesn't have already. What is added around the app, such as copies, alarms and a place for secrets, is for running it safely (B8, B9, B21). At the start it handles about 20 resets a day, beside the 26 calls a second that the app itself gets at its busiest moment.

Five decisions shape it:

1. **Logins end through a number on the account.** Each call compares it, so one raised number ends every login at once (adr/1).
2. **The call to ask never looks for the account.** Only the email job does, so neither text nor time shows who has an account.
3. **One transaction changes everything.** Password, used link, ended logins, the customer's place and the notices are saved together or not at all.
4. **Emails wait in a table, not in a queue service.** A job with its own thread sends them every 5 seconds.
5. **It stays inside the app.** The queue lock lives in the memory of the app, and a second service couldn't take it.

What limits it first when it grows is not the reset. It is that only one copy of the app can run. By our estimate that copy carries 200 calls a second (A12), and after three years the busiest moment needs 78.

## What drives the design
Safety comes before comfort here, because hospitals use the app and a taken-over staff account shows who waits for which department.

| Goal | What it means for the design | Where it comes from |
| --- | --- | --- |
| Nobody learns who has an account | `request` does the same work for every address. The search for the account moves to the job. | REQ-2, REQ-3 |
| All devices are out at once | A login can't just run out. Each call that needs a login compares `session_version`, and live connections are closed. | REQ-8, adr/1 |
| No customer is lost at a counter | The reset takes the queue lock first and then the database lock, in the same order as a deactivation. Staff actions check the login again once they hold the lock. | REQ-9 |
| A link works once and for a short time | Each link has a row with the time of the request and of its use. It is checked again under a lock when saving. | REQ-5, REQ-6 |
| One address isn't flooded | Counting and saving happen inside one lock, so that two clicks at once can't both be number 5. | REQ-4 |
| A slow mail server holds nobody up | Nobody waits for an email. The job has its own thread and gives up on a server after 5 seconds. | REQ-10, REQ-13 |
| Nothing new inside the program | The code of the reset brings no new language, library or service, and it also works in H2. Around the app we do add services. Amazon SES delivers the emails (B13). The others are for running it safely: Amazon CloudWatch for alarms and logs (B8, B18), a second AWS account for copies (B9), GitHub Actions for the checks (B12), AWS Secrets Manager for passwords (B21), AWS Systems Manager for people's way to the server (B22), AWS KMS for the keys of the disk and the copies (B9, B24), and AWS CloudTrail for the record of who read the copies (B25). | Design, "New in the stack: None" |

## Limits that we accept
Most limits come from the app as it is. The weightiest is that it can run only once.

| Limit | Where it comes from | What it leads to |
| --- | --- | --- |
| Only one copy of the app can run | The queue is locked inside the app (code map) | Locks for counting and for the queue can stay in memory. Each release is a pause, and no second copy takes over |
| Java 21, Spring Boot 3.3, plain HTML with Bootstrap 5 | The app today | No React, although it is our standard. Two pages don't justify a second way of building pages |
| H2 has to work for development | The app today | Plain SQL only: no `SKIP LOCKED`, no partial index, no trigger in PL/pgSQL |
| A normal password change doesn't end open logins | Requirements, "Must stay the same" | In the program, only the reset raises `session_version`. Whoever runs the app can also raise it by hand (B10) |
| Nobody has told us how a login is kept | The code map doesn't say it (A7) | The login number was chosen because it works with server sessions and with signed tokens |
| One switch for all emails | The app today (A8) | D1 has to be decided before email is switched on |
| The code of the app wasn't at hand | Only the map of commit `a9cc0c2` was | Names of the account table and its columns are placeholders in this document (R9) |

## Quality targets
The targets for speed are those of the design. Those for availability and recovery are our proposal (A14), because nobody has named any.

| Quality | Target | How it is reached | How it is measured |
| --- | --- | --- | --- |
| Speed of asking | 95% of calls under 500 ms | One count and two inserts, no email, no search for the account | Load test, 20 people at once |
| Speed of saving | 95% of calls under 1 second | The hash is computed before the locks (B3) | Load test, 20 people at once |
| Delivery | 95% of links handed over in 30 seconds, all notices in 1 minute | Job every 5 seconds, notices first (B1) | `finished_at` minus `created_at`, local mail server |
| Secrecy of accounts | Middle values less than 20 ms apart | Same work for every address | 200 calls for each kind of address |
| Cost of the login check | At most 5 ms for each call | One read by primary key | Same calls before and after |
| Availability | 99.5% of opening hours, 75 minutes a month | Releases outside opening hours, restart by Docker, alarm after 2 minutes, or after 5 if only the database is gone | Check from outside every minute (B8), and the minutes without the line of the email job (B7) |
| Recovery | After a lost database back within 4 hours, at most 24 hours lost. A lost server and a lost region take longer, see "Recovery from a disaster" | Nightly copy in a second account (B9) | Practised twice a year with a clock |
| Security | 0 calls that accept an old login | Check in one filter for all calls | Automatic test of all calls (B14) |
| Ease of change | Ending logins after a normal password change needs 1 added step | `session_version` is raised in one method | Read in the review of M1 |
| Accessibility | Both pages can be used with the keyboard alone, and errors are read out | Real labels and a live region for messages, as Bootstrap 5 offers them | Tried by hand with a screen reader in M2 |

## Principles
These rules hold for every later change to this part.

| Principle | What it means here | What it prevents |
| --- | --- | --- |
| Refuse when in doubt | If the login number can't be read, the call counts as not logged in. | An error of the database opens the door. |
| Check again under the lock | What was true before the lock is asked again inside it: the link, the account, the login of a staff member. | Two saves with one link, or a logged-out staff member who gets a customer. |
| Queue lock first, then database lock | Every part that needs both takes them in this order. | Two parts that wait for each other for ever. |
| No database connection while waiting for a lock | The lock in memory is taken before the transaction starts (B4). | Ten waiting threads use up all connections and the one that works gets none. |
| Say nothing that helps a stranger | One sentence for every address, one for every link that doesn't work. | Lists of patients, built by trying addresses. |
| Secrets never reach a log | The secret stands after the `#`, travels in the body, and isn't logged. | A reader of the log takes over accounts. |
| Write only the columns you mean | A save of the profile doesn't write the password or the login number. | An older save brings the old password back. |

## The system and what is around it
People reach smart-queue with a browser, and the app itself calls only services of Amazon. A reset needs two of them. Amazon SES delivers each email, and AWS Secrets Manager gives the app its passwords for the database and for Amazon SES at every start (B21). The others are for running the app safely. All traffic from people uses HTTPS. The two lines without words are the work of whoever runs the app, who changes settings and starts releases, and the new version that comes from GitHub Actions.

```mermaid
flowchart TB
  accTitle: A reset needs Amazon SES, and each start needs Secrets Manager
  people([Customer, staff, admin<br/>in the browser]):::people -->|calls, live updates| app[smart-queue]:::service
  runner([Whoever runs the app<br/>settings and releases]):::people --> app
  app -->|emails| ses[Amazon SES<br/>Mumbai]:::outside
  ses -->|link, notices| box([Mailbox of a person]):::people
  app -->|log lines| cw[Amazon CloudWatch<br/>logs and alarms]:::outside
  app -->|nightly copy| s3[(Second AWS account<br/>30 copies)]
  pipe[GitHub Actions<br/>builds each new version]:::outside --> app
  sec[(Secrets Manager<br/>the app gets two passwords)] -->|at the start| app
```

The drawing can't show how long each one may be missing. Without Amazon SES, no link goes out from that moment. Without AWS Secrets Manager, a running app notices nothing, because it has its passwords in memory, but an app that starts reaches neither the database nor the mail server. "When something fails" has both cases.

The drawing leaves out three services of Amazon that the app never calls: AWS Systems Manager, through which people reach the server (B22), AWS KMS, which keeps the keys of the disk and the copies (B9, B24), and AWS CloudTrail, which records who read a copy (B25).

| Who or what | Direction | What crosses | Protection |
| --- | --- | --- | --- |
| Customer, Staff, Organization admin | In and out | Address, secret of the link, new password, answers, live updates | HTTPS (B17). The secret and the password are only in the body of a call |
| Display board and walk-in customers | Out | Who is being served, as today | No login needed. The reset doesn't touch them |
| Amazon SES | Out | Address, text, link, and the staff member's name for admins | TLS required, name and password from AWS Secrets Manager (B13, B21) |
| AWS Secrets Manager | In | The passwords of Amazon SES and `smartqueue_app` at each start of the app, and that of `smartqueue_backup` for each nightly copy (B21) | TLS. The server may read two of the three secrets. The third holds the logins for people, and only whoever runs the app can read it |
| Amazon CloudWatch | Out | Two kinds of logs (B18). The log of the app, where the lines of the reset hold no email address, link or account number (B7). And the access log of the web server, which holds the time, path and network address of each call, also of the calls of the reset | TLS, and a right of the server that can only write |
| Second AWS account | Out | The nightly copy of the database, the list of erasures, the rows of a person who asked for a copy of their data, and proof after a leak or for an authority (B9) | Encrypted. The server can write, but not read or delete |
| GitHub Actions | In | The new version, as a container image | The image is fetched by whoever runs the app. GitHub has no access to production |
| Whoever runs the app | In | Settings, commands, SQL | Personal login with a second step, 4 hours, recorded (B22) |

## Parts
The line runs around the reset module: only it and its email job write to the two new tables, and three other parts of the app open a small door for it. Those are the login check, the step that gives a customer back, and the closing of live connections.

| Part | Owns | Offers | Needs | How critical |
| --- | --- | --- | --- | --- |
| Pages | The login page with its new link, the page to ask, the page to choose | The way in for people | The four calls | Medium: without them nobody resets, but everybody can log in |
| Password reset | `password_link` | `status`, `request`, `check`, `complete` | Account table, rule check of the registration, login check, queue | Medium: see above |
| Email job | `password_email`, and the deletion in both tables | Nothing. It is never called | Account table, the email sending of the app | Medium: links and notices wait |
| Login check | `session_version` in the account table | "Is this login still good?", and "end all logins of this account" | Account table | **High: an error here locks out everybody or lets in old logins** |
| Queue and counters | Tokens, counters, the queue lock | "Give this staff member's customer back", taken out of the deactivation | Database | High: the daily work of every counter |
| Live updates | The open WebSocket connections | "Close the connections of this account" | Login check | Medium: pages no longer change by themselves |

```mermaid
flowchart TB
  accTitle: The reset changes other parts only through three small doors
  pages[Pages]:::service --> reset[Password reset<br/>limit, links, change]:::service
  reset -->|end all logins| check[Login check]:::service
  reset -->|give customer back| queue[Queue and counters<br/>holds the queue lock]:::service
  reset -->|close connections| live[Live updates]:::service
  reset --> own[(password_link<br/>password_email)]
  own --> job[Email job<br/>own thread, every 5 s]:::service
  check --> acc[(account<br/>session_version)]
```

What each part must not do:

- **Password reset** doesn't send emails and doesn't write to token tables. It saves the notices and calls the queue for the customer.
- **Email job** doesn't change passwords or accounts. It takes the lock on an account row only to make a new link.
- **Login check** never raises the number by itself.
- **Queue and counters** don't know why a customer is given back. A deactivation and a reset use the same step.

## Technology
Nothing inside the program is new for the team. The table names the existing tools that the reset uses, and the main ones that we add around the app for running it. Most of those are our standard. AWS Systems Manager (B22), AWS KMS (B9, B24) and AWS CloudTrail (B25) aren't on that list. They are parts of AWS that are switched on and set up, with no program of ours to run.

| For | Chosen | Why | Also considered |
| --- | --- | --- | --- |
| Program | Java 21, Spring Boot 3.3 | The app is built with it, and the reset needs its queue lock | A small service in Python: it couldn't take a lock in the memory of the app |
| Pages | Plain HTML, JavaScript, Bootstrap 5 | The app is built this way, without a build step | React, our standard: a second toolchain for two forms |
| Database | PostgreSQL 16 in production, H2 for development | In use. Version 16 is our standard; the code map names no version (A10) | Redis for links with an end time: a new server for 20 links a day |
| Waiting emails | Table `password_email` and a job inside the app | Saved in the same transaction as the password, so no password change is saved without its notice | Amazon SQS: cheap, but the message could go out although the transaction failed |
| Delivering emails | Amazon SES over SMTP | Our standard, and the app already sends by SMTP settings | Another provider: possible by changing settings |
| Random secret and hash | `SecureRandom` and SHA-256 of Java | Part of the platform. 32 random bytes need no slow hash | BCrypt for links: slow, and it can't be searched by value |
| Logs and alarms | Amazon CloudWatch | Our standard (B8, B18) | Prometheus and Grafana: two more programs to run, for ten alarms |
| Checks before a release | GitHub Actions, JUnit, Playwright | Our standard (B12) | Checks by hand: 302 existing tests and checks are too many for that |

302 = 32 Java tests + 191 API checks + 79 browser checks.

## The screens
Two small pages and one link on the login page are new. They keep nothing in the browser: the secret of a link lives in a variable of the page and is gone when the page closes.

**How the code is organised.** Each page is an HTML file with one script of its own, served by the app, like the pages of today. The address, the texts of errors and the codes (B20) are the only things the two scripts share with the rest.

**The page to ask for a link** calls `GET /api/password-reset/status` first.

- *While loading:* the form is there, but its button is off.
- *Email is off:* the form is replaced by "A reset by email isn't available."
- *Sent:* the form is replaced by the usual sentence. To ask again, the person goes back to the form.
- *No connection:* "We can't reach smart-queue. Check your connection and try again." The typed address stays.

**The page to choose a password** reads the secret after the `#`, removes it from the address bar (B5), and calls `check`.

- *Without a secret,* for example after reloading the page: "Open the link in your email again, or ask for a new one." The link isn't used up by opening it.
- *Link doesn't work:* "Ask for a new link", with a button to that page.
- *Password refused:* the reason stands beside the field, both fields are emptied, and the link still works.
- *Saving:* the button is off after the first press.
- *Lost answer:* the page calls `check` again. If the link no longer works, it says: "Your password may have been changed. Try to log in with the new one."

**How a session is held** isn't changed by the reset. After it, an old login gets the answer of somebody who isn't logged in, and the page goes to the login page.

| Attack or fault | What stops it here |
| --- | --- |
| A script in the page steals the secret or the password | Only scripts of our own server may run (B5). The page shows text from the server as text, never as HTML |
| The secret stays in the history of a shared computer in a waiting room | The page removes it from the address bar. What the browser noted before that is worth nothing after 60 minutes or one use |
| The secret travels to another site with the "Referer" header | The part after the `#` is never sent, and the header is switched off (B5) |
| Another site shows our page in a frame and catches the clicks | `frame-ancestors 'none'` forbids frames (B5) |
| Another site sends the form for the person (CSRF) | The calls don't use the login of the browser. Without the secret, a foreign form can only ask for a link, which everybody may |
| A program that checks emails opens the link | Opening uses nothing up. Only `complete` does |
| A copy of an old page comes from the cache | `Cache-Control: no-store` on pages and answers (B5) |
| A double click | The button goes off, and the second save gets 410 |

## The API
Four calls are new, and all of them work without a login. Each existing call keeps its form. The first part of the path, `/api`, follows the usual form of the app and is adapted if the app uses another one.

**Order of checks.** Cheap checks come first, so that a flood costs little. A check that says something about a link comes before one that says something about the password.

| Order | Check | Answer when it fails |
| --- | --- | --- |
| 1 | Is the body at most 4 KB? (B6) | 413 `TOO_LARGE` |
| 2 | `request`: is email on, and is the public web address set with `https`? | 503 `EMAIL_OFF` |
| 3 | `request`: is there a complete address of at most 254 characters? | 400 `ADDRESS_INVALID`, with the reason |
| 4 | `request`: was the counting lock free within 2 seconds? (B4) | 503 `BUSY` |
| 5 | `request`: are there fewer than 5 saved requests for the address in the last 60 minutes? | 202, like a success. Nothing is saved |
| 6 | `check`, `complete`: does the secret have the right form (B6), and does the link work? | 410 `LINK_INVALID`, one text for all reasons |
| 7 | `complete`: are the two passwords equal, and do they follow the rules of the registration? | 400 `PASSWORDS_DIFFER` or `PASSWORD_RULE`, with the rule. The link still works |
| 8 | `complete`: was the queue lock free within 3 seconds? (B4) | 503 `BUSY`. Nothing was changed |
| 9 | `complete`: does the link still work, now under the lock of the account row? | 410 `LINK_INVALID` |

| Call | Who may use it | What it does | Can it be repeated | Errors |
| --- | --- | --- | --- | --- |
| `GET /api/password-reset/status` | Everyone | Says whether a reset by email is available. True only if email is on and the public web address is set correctly | Yes, it changes nothing | None of its own |
| `POST /api/password-reset/request` | Everyone | Takes `email`, trims it, puts it in lower case, and saves one row for the limit and one waiting email. Always 202 with the same text | Yes. Up to the 5th request in 60 minutes, each one is saved and counts, and for an active account it leads to a newer link. From the 6th on, nothing is saved, and the last link stays the newest | 400, 413, 503 |
| `POST /api/password-reset/check` | Whoever has the link | Takes `token` and says whether the link works | Yes, it changes nothing | 410, 413 |
| `POST /api/password-reset/complete` | Whoever has the link | Takes `token`, `password`, `passwordRepeat`. Changes the password and ends all logins of the account. Doesn't log the person in | No harm is done: the second call gets 410, and the password of the first one counts | 400, 410, 413, 503 |

**Form of an error.** The form that the app uses today, with a code beside the text (B20). The code map doesn't show that form. Pages decide by the code, never by the text.

**Pages and filters** aren't needed: no call returns a list.

**Callers of today** notice nothing: no existing call gets another path, field or answer. An old login gets the answer that "not logged in" has now. If Spring Security asks for a CSRF token on `POST` calls, the two pages take it from the same place as the login page.

## Inside the server
The reset follows the layers of Spring: a controller for the calls, a service for the rules and transactions, and repositories for the SQL. Transactions and locks belong to the service, and nowhere else.

| Layer | Does | Must not |
| --- | --- | --- |
| Login filter | Runs before every call that needs a login. Compares the login number with `session_version` | Skip a call because its path isn't known. The default is "login needed" |
| Controller | Takes the JSON, checks size and form, turns results into codes | Hold rules, open a transaction, or log a body |
| Service | Takes locks, starts the transaction, checks link, limit and password, writes, and calls the queue | Send emails, or wait for a lock with a database connection in its hand |
| Repository | Runs one SQL statement | Decide anything |
| Email job | Runs as its own caller of the service, on its own thread | Hold a database transaction open while it talks to the mail server |

```mermaid
flowchart TB
  accTitle: Only the service layer holds rules, locks and transactions
  page([Call from a page]):::people --> filter[Login filter<br/>compares the login number]:::entry
  filter --> ctrl[Controller<br/>size, form, codes]:::service
  ctrl --> svc[Service<br/>rules, locks, transaction]:::service
  job[Email job<br/>own thread]:::service --> svc
  svc --> q[Queue service<br/>gives the customer back]:::service
  svc --> repo[Repository<br/>SQL only]:::service
  q --> repo
  repo --> db[(PostgreSQL)]
```

The four new calls pass the filter without a login, because they stand on its short list of open calls.

**Input** is checked twice: the form in the controller, the meaning in the service. The pages check as well, but only to help the person.

**Two things at the same moment.** Each case that the design knows has one place that decides it:

| Case | What decides |
| --- | --- |
| Two requests for one address at once | The counting lock. The count includes the row of the first, because the lock is kept until the database has saved |
| Two saves with one link | The lock on the account row. The second one finds `used_at` filled, and gets 410 |
| A save of the profile that began before the reset | It writes only its own columns, or takes the lock on the row first. Otherwise it would write the old password back |
| A login during the reset | It reads password and number together. A login with the old password gets the old number and is refused at its next call |
| "Call next" and a reset of the same staff member | The queue lock. Whichever comes second sees what the first one did: the press is refused, or the new customer is given back. See "Main flows" |
| A staff member is deactivated during their reset | The queue lock and then the lock on the account row. If the deactivation is first, `complete` gets 410. If the reset is first, the account is deactivated right after it, with the new password in it |
| The email job makes a newer link while the older one is being used | The lock on the account row. If the job is first, `complete` gets 410. If `complete` is first, the password is changed, and the newer link works as well, until it is used or 60 minutes old |
| A live connection opens during a reset | The number is compared a second time after the connection was entered in the list (B15) |

## Work in the background
There is one job, the email job. It wakes up every 5 seconds on a thread of its own, sends what waits, and once an hour deletes what is older than 7 days.

| Job or event | Started by | Tried again | Never twice because | If it keeps failing |
| --- | --- | --- | --- | --- |
| Send a link | A row in `password_email` with the kind LINK and the status WAITING | No. The person asks again, which makes a new link | The row is set to SENDING and saved before the email goes out | FAILED with a reason. At 5 failures in 10 minutes an alarm goes off |
| Send a notice | A row with OWNER_NOTICE or ADMIN_NOTICE, saved together with the new password | No. The failure is recorded, and the new password still counts | As above, and the unique rule on `password_link_id, kind, recipient_account_id` allows only one row | The same alarm. Whoever runs the app can tell the person by hand |
| Delete old rows | The clock, once an hour, also while email is off (B2) | At the next hour | Deleting twice does no harm | Alarm when a row is older than 8 days |
| Close live connections | The end of a reset, after the transaction was saved | No | Closing a closed connection does nothing | The connection stays open until the page is closed. It can only watch: each action is a call, and that is refused |

**How one email goes out:**

1. Take the next row: notices first, then links, each with the lowest `id` first (B1). If email is off, set it to FAILED (B2).
2. For a link: look for an active account with the address. If there is none, set the row to NOT_NEEDED. If the request is already 60 minutes old, set it to FAILED with the reason `LINK_TOO_OLD`.
3. Lock the account row, make the secret, and save its hash in `password_link`. From now on the older link is invalid. Set the row to SENDING and save.
4. Hand the email to the mail server, without an open transaction. Give up after 5 seconds without an answer.
5. Save SENT or FAILED with the time. Then start again at step 1, until nothing waits.

**After a crash,** WAITING rows are sent as if nothing had happened. SENDING rows become FAILED, for two reasons. The email may have gone out already. And the secret of a link was only in memory, so the same link can't be made a second time.

**A job that hangs** writes no line for a minute (B7). After 5 minutes without one, an alarm goes off. A restart of the app is the remedy. The figures in the line come from the database, so the same alarm also goes off when the database is gone. Then a restart of the app doesn't help, and the first look goes to PostgreSQL.

**What speaks against trying again by itself:** a person who waits asks again within a minute, and then an old link would arrive after the new one and not work. At more than about 10 failed notices a month, a second try for notices would be worth it.

## Main flows
Four flows deserve a close look. The third is the heart of the design, because it touches login, queue and email in one transaction.

### Asking for a link
Look at what is missing here: the call never asks whether the account exists.

```mermaid
sequenceDiagram
  accTitle: The call saves the request without looking for the account
  actor P as Person
  participant A as App
  box data What we keep
  participant D as Database
  end
  P->>A: request with the address
  A->>A: Take the counting lock
  Note over A,D: One transaction
  A->>D: Count the last 60 minutes
  alt Fewer than 5
    A->>D: Save request and waiting email
  else 5 or more
    A->>A: Save nothing
  end
  A-->>P: 202, always the same text
```

The count is:

```sql
select count(*) from password_link
 where email = :address and requested_at > :now_minus_60_minutes;
```

The time comes from the clock of the app, in UTC. The lock is kept until the database has saved. The 6th request is a little faster than the others, because it saves nothing. That shows only that somebody asked five times, for known and unknown addresses alike.

**If it fails:** the lock isn't free within 2 seconds: 503 `BUSY`. The database doesn't answer: an error, nothing is saved, and the request doesn't count.

### Sending the link
This happens up to 5 seconds later, and the person doesn't wait for it.

```mermaid
sequenceDiagram
  accTitle: Only the job learns whether there is an account
  participant J as Email job
  box data What we keep
  participant D as Database
  end
  box outside Another company
  participant M as Amazon SES
  end
  J->>D: Next waiting email
  J->>D: Active account with this address?
  alt No account
    J->>D: NOT_NEEDED
  else Active account
    Note over J,D: One transaction
    J->>D: Lock account, save hash, SENDING
    J->>M: Email with the link
    M-->>J: Accepted, or an error
    J->>D: SENT, or FAILED with the reason
  end
```

**If it fails:** before the transaction, the row stays WAITING and is taken again. After it, the row ends as FAILED. The link from before is invalid in this case, because the newer one replaced it. The person asks again, within the 5 in an hour.

### Saving the new password
The note marks what is saved together. Everything slow stands before it, and everything that only informs stands after it.

```mermaid
sequenceDiagram
  accTitle: Password, logins, queue and notices change in one step
  actor P as Person
  participant A as Password reset
  participant Q as Queue
  box data What we keep
  participant D as Database
  end
  participant L as Live updates
  P->>A: complete with secret and password
  A->>D: Does the link work?
  A->>A: Check rules, compute the hash
  A->>Q: Take the queue lock
  Note over A,D: One transaction starts
  A->>D: Lock account, check the link again
  A->>D: Save password, raise the number
  A->>Q: Give the customer back
  A->>D: Mark the link, save the notices
  Note over A,D: The transaction is saved
  A->>L: Close connections of the account
  A-->>P: Password changed, please log in
```

The link works if this finds a row. Names of columns in `account` are placeholders:

```sql
select l.id, l.account_id
  from password_link l
  join account a on a.id = l.account_id
 where l.token_hash = :hash
   and l.used_at is null
   and l.requested_at > :now_minus_60_minutes
   and a.active = true
   and lower(a.email) = l.email
   and not exists (select 1 from password_link n
                    where n.account_id = l.account_id
                      and n.token_hash is not null
                      and n.id > l.id);
```

| It fails here | What is left |
| --- | --- |
| Link doesn't work, or password is refused | Nothing changed. In the second case the link still works |
| Queue lock not free within 3 seconds | 503 `BUSY`, nothing changed, the link still works |
| Anywhere inside the transaction | The database takes everything back. The old password and the old logins still work |
| The app stops after saving, before the connections are closed | They end with the app |
| The answer gets lost on the way | The password is changed. The page calls `check` and tells the person to try the new password |

A live connection could open in the instant of the reset: its login was checked before, and it is entered in the list after the closing. So the number is compared once more after it was entered (B15).

### "Call next" in the same instant as a reset
Both want the queue lock, and one of them gets it first. The drawing shows the harder case, in which the reset is first.

```mermaid
sequenceDiagram
  accTitle: A logged-out staff member can't get another customer
  actor S as Staff at the counter
  participant A as Staff actions
  participant R as Password reset
  participant Q as Queue lock
  box data What we keep
  participant D as Database
  end
  S->>A: Call next
  A->>A: Login is still good
  R->>Q: Takes the lock first
  A->>Q: Waits
  R->>D: New password, customer given back
  R->>Q: Releases the lock
  A->>Q: Gets the lock
  A->>D: Is the login still good?
  A-xS: Not logged in
```

If "call next" is first, the staff member gets the customer, and the reset gives that customer back a moment later. The test runs both in parallel 1,000 times and then asks the database: is there a token with CALLED or SERVING at the counter of a person whose login has ended? The answer has to be 0.

## Sign-in, roles and sessions
A person proves who they are with address and password, as today, or once with the link from their mailbox. The link doesn't log anybody in: it only lets them set a password.

| Subject | Rule | Where it is enforced |
| --- | --- | --- |
| Login | Address and password, one login page for all. The login remembers the value of `session_version` that was read together with the password | Login of the app |
| Every later call | The remembered number must be the same as the one of the account. A login without a number counts as 0 | Login filter, before the controller |
| Calls without a login | Only the ones on a short list: those that are open today, such as login, registration and the display board, and the four new calls. Everything else needs a login | Login filter. Test of all calls (B14) |
| Reset | Raises `session_version` by 1. All logins end, also on the device of the reset | Service, in the transaction of the password |
| Normal password change | Doesn't raise the number, as today | Nothing is built. A test makes sure of it |
| Roles | Customer, staff and admin keep the rights they have. A reset never changes a role | Existing checks of the app |
| A staff member leaves | The admin deactivates the account: the session ends at once, as today. Links of the account stop working, because the link check asks for an active account | Deactivation, and the service at `check` and `complete` |
| A role changes | Works as today. The code map doesn't say whether it counts at once for an open login | Existing app. Open point, see R9 |
| Live connections | Closed for this account after a reset. New ones check the number twice (B15) | Live updates |
| Wrong passwords at login | No limit, as today (R15) | Nowhere |

**The cost of the check.** Each call reads one row by its key, unless the app reads the account there already. At the busiest moment after three years that is 78 reads a second. PostgreSQL answers such a read in well under 1 ms from memory, and the target leaves 5 ms.

**With a server session,** the number lies in the session. **With a signed token,** it is one more entry in the token. In both cases logins from before the release have no number, count as 0, and stay valid until the first reset.

## Keeping customers and people apart
One installation serves several organizations, and the organizations are the customers that have to be kept apart. The reset changes one account, and touches other people in two places, both of them when a staff member resets. The active admins of the same organization get a notice (REQ-11), and the customer at that person's counter goes back to waiting at the same place (REQ-9). Neither crosses from one organization to another.

```mermaid
flowchart LR
  accTitle: Each step narrows the call down to one account
  a[Web server<br/>HTTPS only]:::entry --> b[Login filter<br/>current login, or an open call]:::entry
  b --> c[Secret of the link<br/>stands in for the login]:::service
  c --> d[Service<br/>active, same address]:::service
  d --> e[Query for admins<br/>same organization only]:::service
  e --> f[(Rows of<br/>this account)]
```

The drawing follows a reset by a staff member. The login filter lets `check` and `complete` pass without a login, and the secret of the link takes its place. `status` and `request` reach no account at all. Every call of the app that needs a login is held to one account by the login filter, as today.

| Layer | How it is kept apart | How it is tested |
| --- | --- | --- |
| Address | One web address for all organizations. The link names no organization and no account | Read the email: it holds only our address and the secret |
| Session | A login belongs to one account. The reset ends logins of this account only | Two accounts are logged in, one is reset, and the other goes on working |
| Call | `check` and `complete` take no account number, only the secret. So there is no number to change | Try `complete` with added fields such as `account_id`: they have no effect |
| Query | The admins for a notice are found through the organization of the staff member: same organization, role admin, active | Two organizations: a reset in A sends nothing to the admin of B (REQ-11.b) |
| Queue | Only the customer at the counter of this staff member is given back. The reset of a customer or an admin without a counter changes no token | Two staff members serve somebody, and one resets: the other customer stays where they are (REQ-9.a, REQ-9.b) |
| Database | A foreign key ties each link that was made, and each notice, to one account. An email with a link hangs on its request, and through it on the account. A request for an unknown address or a deactivated account has no account and no link, so it leads nowhere. There is no separate schema for an organization | Migration test |
| Files | The reset has none | Nothing to test |
| Search | Nobody can search links or requests in the app | No call for it exists in the list of all calls (B14) |
| Background work | The job takes one row at a time and reads the recipient again for each | Ten resets in two organizations at once, then compare every recipient |
| Logs | The lines of the reset hold no organization, address or account number (B7) | Search the log of a test run for all test addresses |
| Exports | No export of the app shows the two new tables | Compare the exports before and after |
| Support | Whoever runs the app sees the rows, across all organizations. A developer can see them for 4 hours to find a fault, after a yes from the client's management | The record of the access (B22) |

```sql
select a.id from account a
 where a.organization_id = :organization_of_the_staff_member
   and a.role = 'ADMIN' and a.active = true;
```

If an organization has no active admin, nobody but the owner gets a notice. Customers don't belong to one organization, so no admin hears about their reset (REQ-11.c).

## Limits and overload
Each address has a limit for links. The three `POST` calls have one for size (B6), and the two that take a lock, `request` and `complete`, have one for time (B4). `status` and `check` only read and wait for no lock, so they need none for time. There is no limit for a person, a device or an organization: the design leaves it out, and D2 asks whether that is right.

| What is limited | Limit | What the caller gets | Why this value |
| --- | --- | --- | --- |
| Links for one address | 5 in 60 minutes | The usual 202. Nothing is sent | The client's answer (REQ-4) |
| Life of a link | 60 minutes, 1 change | 410 `LINK_INVALID` | The client's answer (REQ-5) |
| Size of a `POST` call | 4 KB (B6) | 413 `TOO_LARGE` | The longest honest call is `complete`, with a secret of 43 characters and two passwords: under 1 KB |
| Wait for the counting lock | 2 seconds (B4) | 503 `BUSY` | At about 10 ms for each request, 200 requests would have to wait in front |
| Wait for the queue lock | 3 seconds (B4) | 503 `BUSY`, the link still works | At about 20 ms for each action, 150 would have to wait in front |
| One transaction of the reset | 5 seconds (B4) | An error, nothing is saved | Long before a person gives up, and short enough for the counters |
| Wait for the mail server | 5 seconds | Nobody waits. The row becomes FAILED | The design. It keeps the job moving |
| Requests of one network | 0 limits in this release | As many answers as they ask for | D2 suggests 20 in 10 minutes, in front of the app |

**What a flood would do.** The counting lock lets about 100 requests a second through (1 second / 10 ms). One program that sends 10 a second writes 864,000 rows a day into each of the two tables, about 560 MB. Unknown addresses lead to no email. For known addresses, 5 emails with a link go out to each in an hour. The alarm comes after 6 minutes at the latest, 5 for counting and 1 for the message (B8), and then whoever runs the app blocks the sender in the web server.

| Order | What gives way | What people notice |
| --- | --- | --- |
| 1 | New requests for a link, with `BUSY` | "Please try again in a moment" on the page to ask |
| 2 | Links that wait: notices go first (B1) | The link comes later than 30 seconds |
| 3 | The reset as a whole: whoever runs the app switches email off. That needs a restart | The whole app is away for about 2 minutes. After that, the page to ask says "A reset by email isn't available" |
| 4 | Must go on: login, calling customers, the display board | Nothing, as long as steps 1 and 2 are enough. If these three suffer from the reset, step 3 comes at once, also in opening hours. Then they stop for the 2 minutes of the restart, and work again without the load of the reset |

## Files in and out
Doesn't apply: the reset takes no uploads, makes no downloads, and its emails are plain text without attachments or pictures.

## Where it runs
We plan with one server in AWS Mumbai that runs everything with Docker Compose (A10). The app is delivered that way today, and nobody has described a live installation, so D3 has to confirm it.

```mermaid
flowchart TB
  accTitle: The web server is the only door from the internet
  net([Browsers]):::people -->|port 443| web
  subgraph server [One server in Mumbai]
    web[Web server<br/>HTTPS, port 443]:::entry --> app[smart-queue<br/>1 copy, 10 connections]:::service
    app --> ml[Waiting-time service<br/>Python]:::service
    app --> db[(PostgreSQL 16<br/>no open port)]
  end
  app -->|port 587, TLS| ses[Amazon SES<br/>Mumbai]:::outside
  app -->|log lines| cw[CloudWatch<br/>180 days]:::outside
  db -->|copy at 02:00| copy[(Second account<br/>Hyderabad, 30 days)]
```

| Piece | What it is for | Size at the start | Grows when | Reachable from |
| --- | --- | --- | --- | --- |
| Server | Runs all programs below | 2 processor cores, 4 GB memory, 40 GB disk (A10) | Processor above 60% for an hour: 4 cores | Internet on port 443. Port 80 only sends people on (B17) |
| Web server in front | HTTPS, access log, later the limit of D2 | 1 copy, under 100 MB memory | Not with this load | Internet |
| smart-queue | Pages, calls, queue, reset, email job | 1 copy, about 1.5 GB memory | Only by a larger server: it can't have a second copy | Web server |
| Waiting-time service | Corrects the waiting time. The reset doesn't use it | 1 copy, about 0.5 GB memory | With the load of the app | smart-queue |
| PostgreSQL 16 | All data | About 1 GB memory. Under 0.5 MB of new data after three years, beside about 1.4 GB of existing growth (A16) | Disk above 80% | smart-queue, and people on the server (B22) |
| AWS Secrets Manager | The passwords (B21) | 3 secrets | Not with the load | The server, for two of the secrets. Whoever runs the app, for the third as well |
| Second AWS account | The nightly copies, the list of erasures, the files for people who asked for a copy of their data, and proof (B9). The record of who read or deleted them (B25) | 30 copies, about 3 GB at the start. All the rest is tiny beside them, unless an image of the disk is kept as proof | With the database | The server, for writing only. Whoever runs the app, for reading, with a personal login (B22). The client's management, who alone can delete by hand |
| Amazon CloudWatch | Logs and alarms | 10 alarms, about 3.2 GB of logs a month | With the calls | Whoever runs the app |

The drawing leaves out AWS Secrets Manager, because the app and the nightly copy read it only when they start. The sizes in memory are estimates that nobody has measured. Together they make about 3.1 GB of the 4 GB.

**The path of a request:** the browser finds the server by its name and opens HTTPS on port 443. The web server ends the encryption and passes the call on inside the server. The login filter looks at it, the controller and the service work, and the answer goes back the same way. The mail server isn't part of it.

**Why not the company standard,** containers on Fargate behind a load balancer: the app can run only once, so the load balancer would have nothing to balance. See "Choices and what else was possible".

## Environments and settings
Three environments run the same program. They differ in their data, in where emails go, and in who may change them.

| What differs | Development | Test installation (B11) | Production |
| --- | --- | --- | --- |
| Database | H2 or PostgreSQL | PostgreSQL 16 | PostgreSQL 16 |
| Emails | Mail catcher, or off | Mail catcher. For the trial in M3 the real Amazon SES, only to mailboxes opened for the trial | Amazon SES |
| Web address | `http` on localhost is allowed | `https` | `https` |
| Data | Made up | Made up. On the day of a practised recovery a real nightly copy, with email off and the installation closed like production | Real |

| Setting | What it does | Secret | Kept in |
| --- | --- | --- | --- |
| Email on or off (exists) | Switches the sending of all emails (A8) | No | Settings of the installation |
| Public web address of the app (new) | The first part of each link. Missing or not `https`: the app starts, records an error, and the reset is unavailable | No | Settings of the installation |
| Mail server, port and sender (exists) | Where emails are handed over, and who they come from. TLS is required (B13) | No | Settings of the installation |
| Name and password for the mail server (exists) | Proves the app to Amazon SES | **Yes** | AWS Secrets Manager (B21) |
| Address of the database (exists) | Where the app connects | No | Settings of the installation |
| Password of `smartqueue_app` | Proves the app to PostgreSQL | **Yes** | AWS Secrets Manager (B21) |
| Passwords of the other logins of PostgreSQL | For the nightly copy (`smartqueue_backup`), and for people (`smartqueue_migrate`, `smartqueue_read`, `postgres`). The app never gets them | **Yes** | AWS Secrets Manager (B21). The server can't read the three for people |
| Key that signs logins, if the app uses signed tokens (A7) | Protects logins from forgery | **Yes** | As today. If it stands in a file, it moves to AWS Secrets Manager too |

The limits are constants in the code and no settings, because a typing mistake in a setting would quietly remove a protection. The 5 links an hour (REQ-4) and the 60 minutes (REQ-5) were approved as requirements. The 7 days until rows are deleted come from the data model, and D4 has to confirm them.

## From code to production
Every change to the program or to the structure of the database passes eight stages, and the first six are automatic. Settings, updates of the server and repairs of data by hand don't pass them: "Releasing and going back" says who approves the first two, and "Recovery from a disaster" has the third. None of them exists in the code map except the tests, so B12 builds the chain. The scan of packages also runs every night on the version in production, because a hole can become known without any change of ours.

```mermaid
flowchart LR
  accTitle: A new version passes six automatic stages and two people
  a[Build<br/>Java 21]:::service --> b[Tests<br/>Java, API, browser]:::entry
  b --> c[Old logins<br/>every call is tried]:::entry
  c --> d[Migration<br/>PostgreSQL 16 and H2]:::entry
  d --> e[Secrets and packages<br/>are scanned]:::entry
  e --> f[Test installation<br/>load and journeys]:::service
  f --> g{{Second developer<br/>reads the change}}:::waiting
  g --> h[Production<br/>after a yes]:::good
```

| Stage | What it checks | Stops the change when |
| --- | --- | --- |
| Build | The program compiles, and the container image is made | Anything doesn't compile |
| Tests | The 302 checks of today, and a test for each example from REQ-1.a to REQ-13.b | One fails |
| Old logins (B14) | Every call that needs a login, with a login from before a reset | One call answers, or a new call is on no list |
| Migration | The three steps on PostgreSQL 16 and on H2, first on an empty database and then on one with data. After it, the old version is started and its tests run | A step fails, or the old version does |
| Secrets and packages | Passwords in the code, and known holes in packages | A secret is found, or a hole of the severity High or Critical |
| Test installation | The load tests and the four journeys in a browser | A target is missed |
| Second developer | Reads the change, above all every new log line and every query without a limit | No yes |
| Production | The client's management says yes, and whoever runs the app releases | It is within opening hours, or the nightly copy is older than 26 hours |

## Releasing and going back
The old version stops before the new one starts, because two copies would each have their own queue lock. That is about 2 minutes without the app, outside opening hours.

| Kind of change | How it goes live | Who approves | How it is undone |
| --- | --- | --- | --- |
| Program | Make a nightly copy by hand, stop the old version, start the new one, call `status`, log in once | Second developer, then the client's management | Start the old image again and end all logins (B10): 15 minutes |
| Database | The migration runs with `smartqueue_migrate` between stopping and starting. It only adds things, so the old version works with it | Second developer, then the client's management | Nothing to undo: the column and the tables stay. Removing them is a release of its own |
| Setting of the installation | Change the value and restart: 5 minutes, and the app is away for about 2 of them. Outside opening hours, except in the cases below the table | Whoever runs the app. Only the first switching on of email in production waits until the client's management has decided D1 | Set the old value and restart: 5 minutes |
| Values of the alarms (B8) | Changed in Amazon CloudWatch. They count at once, without a restart | Whoever runs the app | Set the old value: 5 minutes |
| How long logs and nightly copies stay (B9, B18) | Changed with the main login of the AWS accounts. It counts at once, without a restart, and is recorded (B25) | Client's management | Set the old time: 5 minutes. What a shorter time has deleted meanwhile doesn't come back |
| Limits, texts, rules | A release like any program | Second developer, then the client's management, as for a program. Most of them are requirements, and the 7 days of D4 touch the law | As for a program |
| Server or its programs | Once a month, tried on the test installation first, then outside opening hours. For a hole that is High within 7 days, and for a Critical one within 2 days, also in this order | Whoever runs the app | Go back to the image of the disk made just before: 30 minutes. The image holds real data and is deleted after 7 days (B10) |

**When a setting can't wait until closing time.** Only one copy of the app runs, so each restart stops login, calling and the display board for about 2 minutes. In opening hours, whoever runs the app accepts that only in these cases, and tells the organization admins first if there is time (B10):

- Login, calling customers or the display board suffer from the reset. Then email is switched off at once.
- Accounts or data are in danger: after a leak, when a secret has got out, when a hole is Critical, when a reset changes the wrong account, or when emails reach strangers.
- The public web address is missing or wrong, so that nobody can reset a password. This restart waits for a quiet moment of the day.

An outage of Amazon SES isn't one of them. Switching email off would only make the page tell the truth. It wouldn't bring a single link, and it would stop every counter, now and once more when email is switched on again.

**Why all logins have to end when going back:** the old version doesn't know the login number. A login that a reset has ended would work again in it, if logins survive a restart. So whoever goes back empties the store of sessions or changes the key that signs them. Everybody logs in once more.

## Seeing what happens
The reset writes counting lines without any personal data (B7), and ten alarms call a person (B8). Five of the alarms look at these lines: "Emails wait", "The job is silent", "Many requests", "Many refused links" and "Old rows stay". "Emails fail" looks at the log lines of failed emails. The other four look elsewhere: at the check from outside, the age of the newest copy, the disk, and the figures of Amazon SES. Before this, the app had no alarms that we know of.

**What a line looks like:** `2027-03-02T09:14:07Z password_reset result=saved`. It never holds an address, an account number, a name, a link, a hash or a password. The line of a failed email holds the time, the kind and the type of the error with the server's code.

| Signal | What it tells | Where it is seen |
| --- | --- | --- |
| Requests by result | How much the reset is used, and whether somebody floods it | Log lines `saved`, `over_limit`, `invalid`, `email_off`, `busy` |
| Refused links | Old links that people open, or somebody who tries | Log lines `link_refused` |
| Refused passwords | Whether people stumble over the rules or the second typing. Many of them mean that the page explains the rules badly | Log lines `password_refused` |
| Completed changes | Whether people finish | Log lines `changed` |
| Emails by status | Whether Amazon SES takes them, and why not | Table `password_email`, and log lines of failures |
| Age of the oldest waiting email | Whether the job keeps up, and whether the app reaches the database. If the line is missing, the job hangs or the database is gone | The line of the job each minute |
| Time of each call | The targets of 500 ms and 1 second | Access log of the web server |
| Answer from outside | Whether people can reach the app: the target of 99.5%, together with the signal above. `status` answers from memory, so it can look healthy while the database is gone | Check of `status` every minute |
| Accounts that bounce | Wrong addresses, and our good name as a sender | Account at Amazon SES |

| Alarm | Goes off when | Who gets it | First step |
| --- | --- | --- | --- |
| App not reachable | 2 checks from outside fail in a row, so after 2 minutes | Whoever runs the app | Look whether the server answers, then the log of the app |
| Emails fail | 5 rows become FAILED in 10 minutes | Whoever runs the app | Read `failure_reason`, then try the name and password for the mail server |
| Emails wait | The oldest WAITING email is older than 120 seconds | Whoever runs the app | Look whether the mail server is slow |
| The job is silent | 5 minutes without its line. This is also the alarm for a lost database | Whoever runs the app | Look whether PostgreSQL answers. If it does, restart the app, outside a rush if possible. If not, see "When something fails" |
| Many requests | More than 100 in 5 minutes. A normal day has 20 | Whoever runs the app | Find the network address in the access log, and block it in the web server |
| Many refused links | More than 50 in 10 minutes | Whoever runs the app | As above. Guessing can't succeed, but the sender tries something |
| Old rows stay | A row of `password_link` is older than 8 days | Whoever runs the app | Look for errors of the hourly deletion |
| No nightly copy | The newest copy is older than 26 hours | Whoever runs the app | Make one by hand, then look for the cause |
| Disk fills up | 90% of the disk is used | Whoever runs the app | Find what grows: logs, tables or a flood |
| Emails bounce | More than 5% of emails come back | Whoever runs the app | See which emails they are. With D1 as a yes, old addresses are likely |

An alarm goes out by email and to a phone through Amazon, not through the email sending of the app. Outside opening hours, "app not reachable" can wait until two hours before opening.

## When something fails
No single failure changes a password by halves. Most failures of the reset leave the login with an existing password untouched.

| What fails | What people see | What happens by itself | What a person does | Back within |
| --- | --- | --- | --- | --- |
| Amazon SES is down | The usual sentence, but no link | Emails become FAILED with a reason. Alarm after 5 | Waits for Amazon. If it lasts for more than an hour, tells the organization admins. If it isn't over at closing time, switches email off then, so that the page tells the truth. Not in opening hours, because the restart would stop every counter | When Amazon is back. Then people ask again |
| Amazon SES is slow | Links that still wait come late. For an email that was given up, the person usually gets no link, and has to ask again | The job gives up on an email after 5 seconds without an answer. It becomes FAILED and isn't tried again, also if it is a notice. Notices go first. The alarm "Emails wait" goes off, and after 5 failures in 10 minutes "Emails fail" too | Looks at the alarm and at the state of Amazon SES. If it lasts for more than an hour, goes on as when Amazon SES is down | Waiting emails go out by themselves once Amazon SES is quick again. For one that was given up, when the person asks again |
| Amazon SES accepts, but the email bounces | No link | The row says SENT. Amazon counts the bounce | Corrects the address of a staff member through the admin | When the address is right |
| The email job hangs | No link | Alarm after 5 minutes | Restarts the app | 15 minutes |
| The app crashes | "We can't reach smart-queue" | Docker starts it again. WAITING emails are sent, SENDING ones become FAILED | Looks for the cause in the log | 5 minutes |
| PostgreSQL is down | The whole app shows errors | Nobody gets in, because the login number can't be read. Alarm "The job is silent" after 5 minutes | Starts it again, or brings back the copy | 15 minutes for a restart, 4 hours with the copy |
| PostgreSQL is slow | Pages take long. Saving ends after 5 seconds with an error | Transactions are taken back | Looks for the query that takes the time | 1 hour |
| The queue lock hangs | Counters can't call, a reset says "try again" | The reset gives up after 3 seconds | Restarts the app | 15 minutes |
| The clock of the server is wrong | Links end too early or too late | Nothing | Sets the clock. Links from before don't count, people ask again | 30 minutes |
| The setting of the web address is missing | "A reset by email isn't available" | The app starts, records an error, and sends no links | Sets it and restarts, in opening hours at a quiet moment | 15 minutes, plus the wait for the quiet moment |
| The certificate for HTTPS has run out | The browser warns | The check from outside fails, alarm after 2 minutes | Renews it | 1 hour |
| AWS Secrets Manager is down | Nothing while the app runs. If the app has to start just then, the whole app is gone | The running app keeps its passwords in memory. A starting one can't reach the database, and Docker tries again. If a nightly copy fails for this reason, the alarm comes when the newest copy is 26 hours old | Restarts and releases nothing until Amazon is back. Then makes the missing copy by hand | When Amazon is back |
| CloudWatch is down | Nothing | No alarms, and lines may be missing | Looks at the log on the server | When Amazon is back |
| The waiting-time service is down | Nothing at the reset | The app uses its simple formula, as today | Restarts it | 15 minutes |
| The server is lost | The whole app is gone | Alarm after 2 minutes | Sets up a new one, loads the copy | 8 hours |

The times are estimates and count within opening hours, when somebody is there.

## Room to grow
The reset can grow ten times, to 5,000 requests a month, without a change of the design (A5). The one copy of the app comes first to its end, at about 200 calls a second, and we expect 78 after three years.

```text
Calls     260 sessions / 10 s = 26 a second;  after three years 780 / 10 = 78
Limit     2 cores / 10 ms of computing = 200 a second (A12), so 78 are 39 %
Queue     160 visits x 4 actions = 640 an hour = 0.18 a second x 20 ms = 0.4 % of the time
Hashes    a fifth of 900 logins in one hour = 180 x 100 ms = 18 s of computing an hour
```

| Resource | Needed at the start | Needed after three years | Its limit | Next step |
| --- | --- | --- | --- | --- |
| Calls of the app, busiest moment | 26 a second | 78 a second | About 200 a second, not measured (A12) | At 120 a second: 4 cores. After that, the queue lock has to move into the database, which is a project of its own |
| Queue lock | 0.4% of the time | 1.1% of the time | At about 50%, people would feel it | None in sight |
| Connections to the database | 0.5 of 10 in use | 1.6 of 10 in use | 10 in the pool, 100 on the server | A pool of 20 |
| Emails a day, if D1 is a yes | 1,640 | 4,920 | What Amazon grants our account, 200 before its release | Ask Amazon for more when half is used |
| Links in one run of the job | 20 in 4 seconds | 20 in 4 seconds | About 125 in 25 seconds, for the target of 30 | Send two at a time |
| Rows in both new tables | 420 | 1,260 | Several million, with the two indexes | None in sight |

Connections in use: 26 calls a second x 20 ms in the database = 0.5.

Ten times the requests are 5,000 / 25 days = 200 a day, and 100 in the busiest hour if half of them fall into it. Even if all 100 came at the same moment, they would stay under the 125 links that one run of the job sends in time.

## Recovery from a disaster
The worst case that we practise is a lost database: back within 4 hours, with everything since 02:00 gone. Two worse ones are planned for but not practised as a whole: a lost server, back within 8 hours, and a lost region, back within 24 hours. They lose the same data. Whoever runs the app starts each recovery. For a broken release, a lost database, a lost server and a lost region, they don't have to ask anybody first. Copying a single row back is different, because it changes the data of a running app. That needs a yes from the client's management, and a statement that a second person has read (B10).

```mermaid
flowchart LR
  accTitle: A lost database is back after about two hours
  a[Alarm<br/>5 minutes]:::bad --> b[Look and decide<br/>25 minutes]:::waiting
  b --> c[New empty database<br/>30 minutes]:::service
  c --> d[Load the copy<br/>20 minutes]:::service
  d --> e[End logins, empty links<br/>repeat erasures, 10 minutes]:::entry
  e --> f[Compare and try<br/>25 minutes]:::waiting
  f --> g[Open again<br/>5 minutes]:::good
```

5 + 25 + 30 + 20 + 10 + 25 + 5 = 120 minutes. The alarm takes 5 minutes because the check from outside may not notice a lost database: `status` answers from the memory of the app. The alarm that is sure to come is "The job is silent". The 10 minutes are 5 for the two statements below and 5 for the erasures, at about a minute for each of at most five. Nobody has measured any of these yet, so the promise is 4 hours.

| What was lost | Back within | Data that can be lost | Steps |
| --- | --- | --- | --- |
| A row deleted by mistake | 2 hours | Changes to this row since 02:00 | Load the copy beside the running database, get the yes of the client's management, copy the row with a statement that a second person has read, compare the count, and delete the loaded copy the same day (B10). People go on working |
| A broken release | 15 minutes | None | Stop it, start the old image, end all logins (B10), log in once |
| The database | 4 hours | Everything since 02:00, at most 24 hours | The steps of the drawing |
| The server | 8 hours | Everything since 02:00, at most 24 hours | New server from the written set-up, secrets from AWS Secrets Manager, load the copy, end all logins, empty the links, repeat the erasures, compare, move the name to the new address |
| The region Mumbai | 24 hours | Everything since 02:00, at most 24 hours | As for the server, in Hyderabad, where the copies are. Secrets are made new, and the sender for emails is set up there, which may take longer than 24 hours. Until then the reset is off |

**Why "end all logins" stands between loading and opening:** the copy holds login numbers and links of the last night. A login that was ended at 11:00 could match the older number again, and a link that was used today would look unused. So each number goes up by 1,000, and the links are emptied:

```sql
update account set session_version = session_version + 1000;
delete from password_link;
```

Adding 1 wouldn't be enough: after two resets on that day, the new number could be the same as that of an ended login.

**Why the erasures are repeated before opening:** the copy also holds people who were erased after it was made. Without this step they would be back. Each erasure of the last 30 days has left a file with its date and account number in the folder `erasures/` of the second AWS account, where it outlives the database and the server (B9). Whoever runs the app goes through those that are younger than the copy and erases these accounts again, with the steps of the database design, "Erasure, correction and copies" (B10).

| What is practised | How often | Passed when |
| --- | --- | --- |
| Bringing back the whole database on the test installation | Twice a year, and once in M3 | Done within 4 hours, and an old login is refused. The rows of each table are as many as on the list beside the copy (B9), with two exceptions: `password_link` and `password_email` are empty, and the accounts that were erased again are missing, with the rows that hang on them |
| Going back to the version before | At M1, then twice a year | Done within 15 minutes, and everybody has to log in again |
| Bringing back a single row | Once a year, the first time within a year after M4 | Done within 2 hours, and no other row has changed |

The copies for a practice hold real data. So the test installation is closed like production for that day: email is off, only whoever runs the app can reach it, and the copy is deleted the same day (B11). The development team helps with the written steps and doesn't see the data.

A lost server and a lost region aren't practised as a whole. The practice with the database covers the largest part of both, but not a new server, the move of the name, or a new sender for emails in Hyderabad.

## Choices and what else was possible
Six choices would be expensive to change later. Only the first has a record of its own; the others were made in the design or by these documents.

### How all logins of an account end
| Option | For | Against |
| --- | --- | --- |
| A number on the account, compared on each call | Works at once, also after a restart. Works with sessions and signed tokens. Nobody is logged out at the release | Each call reads the account. A call that skips the check stays open. All logins or none |
| All logins in a database table | A list of devices would be possible, and single ones could be ended | Everybody has to log in again, and the way of logging in changes. Much larger |
| A list of logins in memory | Simple, no column | Lost at a restart. Only safe with server sessions, and we don't know whether the app uses them (A7) |
| Logins that run out after a few minutes | No check in the database | An old login works for some minutes more. REQ-8 says at once |

**Chosen: the number (adr/1).** It is the smallest change that meets "at once", whichever way the app keeps a login today. A table of all logins would meet it too. It lost because it replaces today's way of keeping a login: everybody has to log in again, and the change is much larger. We accept that a single device can't be logged out. If people ask for a list of their devices, the table of logins comes back into question.

### Where the account is looked for
| Option | For | Against |
| --- | --- | --- |
| In the job, after the answer | The call has the same work for every address, so its time shows nothing | The link comes up to 5 seconds later. Rows are also saved for unknown addresses |
| In the call, with a waiting time added | No row for unknown addresses | The added time has to hide every difference, also under load. That is hard to prove |

**Chosen: in the job.** Equal work is easier to prove than equal time. We accept rows with addresses of people who have no account, for 7 days.

### How emails leave the app
| Option | For | Against |
| --- | --- | --- |
| A table and a job inside the app | No password change is saved without its notice. Failures are in the same table | The job stops with the app. Notices that still wait are lost with the database, and the steps after a leak delete them |
| Amazon SQS and a second program | Goes on while the app is stopped | A message could go out for a change that wasn't saved. One more program for 40 emails a day |
| Sending inside the call | Simplest | A slow mail server holds the person up, and the time shows who has an account |

**Chosen: the table.** At more than about 5 emails a second, a job with several threads is the next step, and a queue service still isn't.

### Where the reset lives
| Option | For | Against |
| --- | --- | --- |
| Inside the app | Takes the queue lock, and uses the same transaction | Each change is a release of the whole app, with a pause of 2 minutes |
| A service of its own | Could be released alone | Can't take a lock in the memory of the app. The customer's place and the password couldn't be saved together |

**Chosen: inside the app.** It would be looked at again if the queue lock ever moves into the database.

### Where it all runs
| Option | For | Against |
| --- | --- | --- |
| One server with Docker Compose | The app is delivered that way today. Few parts, one place to look | The database is on the same server. Up to 24 hours are lost with it |
| Fargate, load balancer and managed PostgreSQL, our standard | The database can go back to any minute, and survives the server | About US$33 a month for the database and US$23 for the load balancer, before the containers. The app still runs only once |
| One server, and only the database managed | Takes away the largest loss | About US$33 a month |

**Chosen for the start: one server (A10), until D3 is decided.** We accept the loss of up to a day. As soon as a hospital relies on it all day, the third option is the better one. 

The load balancer costs 730 hours x (0.0239 + 0.008) = US$23.29 a month: US$0.0239 an hour for the load balancer itself, and US$0.008 an hour for one unit of capacity, which is enough for 25 new connections a second. Both are prices for Mumbai from our price list, taken from Amazon's public one on 23 December 2026. So are those of the managed database: 730 x 0.042 for a db.t4g.small, plus 20 GB x 0.131 = about US$33.

### How one sender is held back
| Option | For | Against |
| --- | --- | --- |
| A limit for each address, and an alarm | Approved (REQ-4). Nobody is shut out because they share a network with others | A program with many addresses isn't stopped |
| Also a limit for each network in the web server | Stops simple floods without touching the app | A hospital's Wi-Fi is one network for hundreds of people. No protection against many networks |
| A puzzle such as a captcha | Stops simple programs | Hard for people with poor sight, and one more company that sees the visitors |

**Chosen in the design: the first.** We suggest the second (D2), with a value well above normal use.

| No | Decision | Reason | What we accept with it | State |
| --- | --- | --- | --- | --- |
| adr/1 | A number on the account ends all logins | At once, and with every kind of login | One read for each call. A forgotten check stays open (R1) | Proposed. D7 asks for approval |
| C1 | The job looks for the account, not the call | Time and text show nothing | Up to 5 seconds more until the link comes | In the design, no record |
| C2 | A table and a job send the emails | Saved together with the password | Sending pauses while the app is stopped | In the design, no record |
| C3 | The reset is part of the app | It needs the queue lock | A pause with every release | In the design, no record |
| C4 | One server with Docker Compose | The way the app is delivered today | Up to 24 hours lost with the database (R13) | Assumed (A10), D3 |
| C5 | A limit for each address only | No requirement asks for more | A flood needs a person (R3) | In the design, no record. D2 asks about it |

## Technical risks and open points
The numbers are those of the solution design, which lists all risks of the project. Here stand the ones that come from the technology.

| No | Risk or open point | Severity | What we do about it | Owner |
| --- | --- | --- | --- | --- |
| R1 | A call that needs a login skips the check of the login number, so an old login stays usable there | High | A test tries every call with an old login and stops the release if one answers (B14) | Development team |
| R3 | Somebody floods the page with many addresses. Strangers get emails, and our sender gets a bad name | High | Alarm at more than 100 requests in 5 minutes (B8). D2 asks for a limit in front of the app | Whoever runs the app |
| R6 | A customer hangs at a counter because "call next" and a reset come in the same instant | Medium | Both take the locks in the same order. Tested with 1,000 tries | Development team |
| R8 | After a nightly copy was loaded or the old version started, ended logins work again | High | Written steps end all logins before the app opens (B10). Practised twice a year | Whoever runs the app |
| R9 | The code differs from what the design assumes, for example in how a login is kept, and the work grows | Medium | M1 starts with a look at the code against A6, A7 and A11, and reports before anything is built | Development team |
| R11 | Saving takes longer than 1 second when 20 people save at once | Low | Measured in M2. The remedy is a server with four cores | Development team |
| R12 | The app runs as one copy on one server, so a failure stops everything | Medium | Alarm after 2 minutes, or after 5 if only the database is gone, automatic restart, practised recovery. D3 asks whether this is enough | Whoever runs the app |
| R14 | Whoever can open a person's mailbox can take over the account, because there is no second step | Medium | The owner gets a notice, and for staff the admins too. A link lives 60 minutes | Client's management |
| R15 | Somebody guesses a password at login, because wrong tries aren't limited | High | Left out of this release by the requirements. We suggest a request of its own before large hospitals join | Client's management |
| R16 | The migration works in H2 but fails in PostgreSQL | Low | Each change runs it on both (B12) | Development team |

**Not measured yet:** the time for a hash (A11), the calls that the app can answer (A12), the time to hand over an email (A9), and every time of a recovery. M1 measures the hash and the going back to the old version, M2 the calls, and M3 the emails and the return of the whole database. The time for a single row is measured at its first practice, within a year after M4. The 8 hours for a lost server and the 24 hours for a lost region stay estimates.

## Words used
These are the technical terms of this document, as they are meant here.

| Term | Meaning |
| --- | --- |
| Login number | The column `session_version`. A login remembers it and is refused when the two numbers differ |
| Secret | The 32 random bytes in a link, written as 43 characters. The calls name it `token`. It has nothing to do with the tokens of the queue |
| Token | A ticket in the queue, such as A-57 |
| Queue lock | A lock in the memory of the app. Whoever holds it may change the order of the queue |
| Counting lock | A second lock in memory, only for counting requests for a link |
| Transaction | Several changes in the database that are saved together or not at all |
| Hash | A fingerprint that can be compared but not turned back |
| Foreign key | A rule of the database that a row must belong to an existing row of another table |
| WebSocket | A connection that stays open, so that the server can change a page by itself |
| Access log | The list of calls that the web server writes, with time, path and network address |
| Pool | The connections to the database that the app keeps open and shares out |
| Image | The program packed with everything it needs, ready to start |
| SMTP, TLS | The language in which emails are handed over, and the encryption around it |
| CSRF | An attack in which a foreign page sends a form in the name of a person who is logged in |
