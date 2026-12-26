# Design: Bench Tracker M1, sign-in, users and change log

## In short
We extend the starter app: its team feature becomes user management, and its history becomes the change log with old and new values. New are three roles, editing and reactivating users, filters, two CSV downloads and a setup command. It runs as one application with one PostgreSQL database on AWS in Mumbai. It costs about US$ 137 a month with a separate test environment, or about US$ 69 for production alone. What could go wrong most easily is the sign-in: a lock that isn't counted correctly, or an old sign-in that still works after a change.

**Not checked:** the starter's code was not among the files for this step, only its description (`starter.md`). Table names and web addresses marked with * are the names we expect. If the code uses another name for the same thing, the name in the code stays. The first build step compares the starter with "What the starter must do" below and corrects what differs.

## Tools
| For | Tool | Why |
| --- | --- | --- |
| Back end | Java 21 and Spring Boot, plain SQL with `JdbcClient` | In the starter |
| Screens | React, TypeScript, Tailwind, TanStack Query | In the starter |
| Database | PostgreSQL 16 | In the starter and our standard |
| Runs on | AWS Mumbai: Fargate, load balancer, S3 and CloudFront, set up with Terraform | Our standard; `infra/` is in the starter |
| Tests | The starter's: JUnit, frontend tests and `e2e/` | In the starter |

## New in the stack
None

## Parts
| Part | Today (starter) | After this |
| --- | --- | --- |
| Sign-in (`account/`) | Password, new password, authenticator, recovery codes, lock, 30-minute session | The same protections, with the exact order, message and counting of REQ-1 to REQ-8 |
| Team (`account/`, `features/team/`) | Add, reset sign-in, switch off | User management: also edit, reactivate, set a temporary password, protect the last admin, CSV |
| `History` | Lines of who did what and when | The shared change log: kind of record, record, field, old value, new value (adr/1-one-shared-change-log.md) |
| Change log screen | A history list | Pages of 50, filters, CSV, as in the prototype |
| `CsvDownload` (new class) | – | The only place that writes CSV. Later lists use it too |
| Setup command (new) | – | Creates the 8 sample users once. It replaces any way the starter has to make a first admin |
| Roles | Admin, Member | Admin, Recruiter, Delivery manager. No call can give anyone Member any more |
| Home page | – | Name, role, sign-out; links for the admin |
| `SecurityConfig` | Refuses what it doesn't name | Names the calls below, with "admin only" on all of user management and the change log |
| Company separation | Each row belongs to a company | Stays as it is. Setup creates one company |
| Password reset by email, company login | Off until set up | Stay off. No link to them is shown |

### What the starter must do
Its description promises most of this. The build checks each line and corrects what differs:
- Wrong passwords, authenticator codes and recovery codes add to one count, kept with the user and not with the typed email.
- The count goes to zero only after a complete sign-in, never after a correct password alone.
- Tries during a lock are not counted. When a lock has ended, the count starts at zero.
- A reset of the authenticator keeps the password. If the starter's reset also changes the password, it is split into the two calls below.
- `History` gets no lines for sign-ins, sign-outs, recovery codes used or downloads. If the starter writes such lines today, they go to the program log instead, with the user's id only.
- The setup screen shows a QR code and the key as text. If the starter has no QR code, the builder reports it and adds no package.

## Main flow

**Sign-in**
```mermaid
sequenceDiagram
  Person->>App: Email and password
  App->>App: Wait for a free calculation place, at most 2 seconds
  opt No place became free
    App-->>Person: 503, "Please try again". Not counted, ends here
  end
  App->>Database: Read the user's password hash, give the connection back
  App->>App: Slow password calculation, no connection held
  App->>Database: Short transaction: lock the user's row, check again, count or accept
  alt Refused
    App->>Database: Same transaction: at 5 wrong tries lock for 15 minutes and log it
    App-->>Person: Always the same message
  else Correct, authenticator set up
    App-->>Person: Ask for the code
    Person->>App: Authenticator or recovery code
    App->>Database: Same checks and the same count
  end
  opt The password is temporary
    Person->>App: New password
    App->>Database: Save the hash and a log entry
  end
  opt No authenticator set up
    Person->>App: Code from the newly set up app
    App->>Database: Save the authenticator, 10 hashed recovery codes and a log entry
    App-->>Person: 10 recovery codes, shown once
  end
  App-->>Person: Home page
```

**How a password is checked**

The password calculation is slow on purpose. It must never hold up the database, or a stranger could stall the app with many tries at once.
1. **Take a place.** Each copy of the app runs only a few password calculations at once: 4 to start with, and the load test sets the final number. A further try waits at most 2 seconds, without a database connection. Then it gets 503 `BUSY` and is not counted. At most 50 tries wait at once; any more get the 503 straight away, so that waiting tries can't use up the threads that serve everyone else.
2. **Read** the user's id, email, hash and state without a lock, and give the connection back.
3. **Calculate** with no transaction and no connection held, so outside `CompanyScope`. An unknown email gets the same calculation with a made-up hash. The place is given back afterwards, also after an error.
4. **Decide in one short transaction.** Lock the user's row and check again:
   - A lock runs: refuse, don't count.
   - The email or the hash has changed since step 2: refuse, don't count, because the calculation was about old data.
   - The password is wrong: count it. The fifth wrong try starts the lock and writes its log entry.
   - The user is deactivated: refuse.
   - Otherwise accept the password. The count goes to zero only when the whole sign-in is complete.

The same rule holds wherever the app calculates a password hash: a new password, a new user and a temporary password. There the hash is ready before the transaction starts and before any row is locked. The new password step also checks under the lock that the temporary password is still the same one; if not, the person signs in again. If the starter hashes recovery codes with the slow method too, they follow the same steps, and the lock on the row decides whether a code is still unused.

**The admin changes a user**
```mermaid
sequenceDiagram
  Admin->>App: Change the role
  App->>Database: Begin, lock all active admins, then the user
  App->>Database: Check that an active admin remains
  App->>Database: Save the role, end the user's sign-ins, add the log entry
  App->>Database: Commit all together, or nothing
  App-->>Admin: "Saved. They were signed out."
```

### What the log entries say
| Event | Who | Field | Old value | New value |
| --- | --- | --- | --- | --- |
| User added | Admin, or System at setup | User | empty | Added as Recruiter |
| Name, email or role changed | Admin | Name, Work email or Role | old | new |
| Deactivated, reactivated | Admin, or System at setup | Status | Active or Deactivated | Deactivated or Active |
| Temporary password set, password replaced | Admin, or the user | Password | empty | Password changed |
| Authenticator reset | Admin | Sign-in reset | Authenticator set up | Reset |
| Authenticator set up | The user | Authenticator | Not set up | Set up |
| Account locked | System | Account | Open | Locked for 15 minutes |

The kind of record is "User" for all of these. The screen shows an empty value as "—"; the CSV leaves it empty.

## API
All calls need the starter's protection against forged requests. A person who isn't signed in gets 401. A signed-in person without the right gets 403. "Admin" means an active admin. Errors carry the code named here and a sentence for the screen. 503 `BUSY` means that no calculation place became free: nothing was saved or counted, and the screen says "The app is busy. Please try again in a moment." It comes for any email, known or not, so it gives nothing away.

| Call | Who may use it | What it does | When it refuses | For |
| --- | --- | --- | --- | --- |
| Sign in with password (starter's call, changed) | Anyone | Starts a sign-in and says which step is next | 401 `SIGN_IN_FAILED`, one message for every cause; 503 `BUSY` | REQ-1, REQ-7 |
| Authenticator or recovery code (starter's call, changed) | A person whose password was just accepted | Checks the code | 401 `SIGN_IN_FAILED`, also when locked; 503 `BUSY` only if recovery codes use the slow method | REQ-2, REQ-3, REQ-7 |
| New password (starter's call, changed) | A person signing in with a temporary password | Saves their own password | 400 when under 12 or over 128 characters, or the same as the temporary one; 401 when the temporary password was changed meanwhile; 503 `BUSY` | REQ-8 |
| Authenticator setup, start and confirm (starter's calls, changed) | A person signing in without an authenticator, after any new password | Gives the key, then checks a code and returns 10 recovery codes | 400 for a wrong code; 403 while a new password is due, or when one is set up already; 503 `BUSY` only if recovery codes use the slow method | REQ-2, REQ-3 |
| `GET /api/team`* | Admin | All users by name: id, name, email, role, active, authenticator set up or not | 401, 403 | REQ-11 |
| `POST /api/team`* | Admin | Adds a user: name, email, role, temporary password | 400 for wrong input, 409 `EMAIL_IN_USE`, 503 `BUSY` | REQ-12 |
| `PATCH /api/team/{id}`* | Admin | Changes only the fields that are sent: name, email, role | 400, 404, 409 `EMAIL_IN_USE`, 409 `LAST_ADMIN` | REQ-13, REQ-17, REQ-18 |
| `POST /api/team/{id}/deactivate`* | Admin | Takes access away at once. Again: 204, nothing changes | 404, 409 `LAST_ADMIN` | REQ-14, REQ-18 |
| `POST /api/team/{id}/reactivate`* | Admin | Gives access back. Again: 204, nothing changes | 404 | REQ-15 |
| `POST /api/team/{id}/temporary-password`* | Admin, not for themselves | Sets a temporary password and signs the user out | 400, 404, 409 `OWN_ACCOUNT`, 503 `BUSY` | REQ-16, REQ-17 |
| `POST /api/team/{id}/reset-authenticator`* | Admin, not for themselves | Removes the authenticator and recovery codes and signs the user out. None set up: 204, nothing changes | 404, 409 `OWN_ACCOUNT` | REQ-4 |
| `GET /api/team/csv`* | Admin | `users.csv` with name, work email, role, status | 401, 403 | REQ-25 |
| `GET /api/history`* `?from&before&who&kind&page` | Admin | One page of 50 entries, the number of entries and of pages | 400 `DATES_WRONG` or a page below 1 | REQ-22, REQ-23 |
| `GET /api/history/csv`* `?from&before&who&kind` | Admin | `change-log.csv` with every entry that matches | 400 `DATES_WRONG` | REQ-24 |

- `from` is included and `before` is not. Both are moments in UTC. The browser works them out from the chosen days: the local start of the from date, and the local start of the day after the to date.
- `who` is a user's id or `system`. The screen fills this list from `GET /api/team` plus "System", and adds the email when two people have the same name.
- `kind` is free text in the call, so a later module adds a kind without changing this one.
- There is no call to delete a user, to change or delete a log entry, or to register. `SecurityConfig` refuses all of them.
- The starter's "who am I" call must return name and role. While a new password or the authenticator setup is due, only that step and sign-out work.

## Easy to get wrong
- **A failed try must be saved.** The answer is an error, but the count, the lock and its log entry must still be committed. An exception inside the transaction would undo them, and the lock would never come. The slow calculation runs before that transaction, never inside it. The user's row is locked only while the result is checked again and counted, so tries at the same moment all count, and a correct password that arrives after the fifth wrong one is still refused.
- **No one unlocks early.** Setting a temporary password, resetting the authenticator, reactivating, editing or finishing a setup never touches a lock that still runs. A sign-in resets the count only when no lock runs.
- **Two admins remove each other at the same moment.** Every change in user management first locks the rows of all active admins in id order, then the user's row, in one transaction. It then checks that the person acting is still an active admin, and that one remains. Any other order can make both wait for each other.
- **Old sign-ins must end for good.** A change of role, email or password, a reset and a deactivation end all sign-ins of that user in the same transaction, also half-finished ones that wait for a code. Checking only "is active" isn't enough: the old sign-in would work again after a reactivation. The last step of a sign-in locks the user's row and checks that nothing changed since the password was accepted.
- **Same message, same time.** For an unknown email, a locked or a deactivated user, the app still does one password calculation, so the time gives nothing away. Wrong passwords on a deactivated user count like any others.
- **Passwords leak through error texts.** Spring's message for wrong input can contain the refused value. The app must not log it, log request bodies, or send values back. The records that hold passwords, keys or recovery codes hide them when printed. The typed email of a failed sign-in isn't logged either.
- **Long passwords.** The common BCrypt method uses only the first 72 bytes, but we allow 128 characters. If the starter uses BCrypt, switch to the PBKDF2 encoder that Spring Security already contains. Test with two passwords of 128 characters that differ only in the last one.
- **Offline must fail, not wait.** By default TanStack Query holds calls back while offline and sends them later. Set it to try at once (`networkMode: 'always'`), and never repeat a save by itself. A refused email from the unique index becomes `EMAIL_IN_USE`, also when two saves arrive together.
- **An old form must not undo a newer change.** The edit screen sends only the fields that the admin changed. Otherwise correcting a name could give back a role that another admin just took away. Old values for the log are read after the row is locked.
- **CSV cells.** `CsvDownload` puts every cell in quotes and doubles the quotes inside. If a cell starts with `=`, `+`, `-`, `@`, a tab or a line break, also after spaces, it puts an apostrophe in front. The file is UTF-8 with a byte order mark, so that Excel reads accents. The server builds the whole file before it answers, and the browser saves it only when all of it has arrived.
- **Nothing left after sign-out.** Answers with data are marked "don't store". Signing out, or a 401, empties the screen's stored data and opens the sign-in page, also after the Back button. No screen may refresh itself on a timer, as that would keep an unused sign-in alive.
- **Setup runs again after an email was changed.** It must not look for its users by email. If the company has any user, it changes nothing. It runs in one transaction with a database lock, so half a setup or two at once can't happen.

## Setting up the users
- Setup is the same application, started with the argument `setup`. It ends when it is done. A normal start never runs it and needs no setup passwords.
- The names, emails and roles are in the code: 2 admins, 3 recruiters and 3 delivery managers, one of whom is deactivated. All emails end in `@example.com`.
- The 8 temporary passwords come in through the environment variable `SETUP_PASSWORDS`, as one JSON object from email to password. If one is missing or breaks the rules, setup creates nobody. It names the email, never the password.
- Setup reads the value as plain text and turns it into the list itself, not through Spring's settings classes, whose errors can show the value. It catches every reading error, a wrong shape included, and reports only "SETUP_PASSWORDS is not valid JSON", without the reader's message or cause. It then ends with a failure and creates nobody.
- Setup never logs the value or any part of it. The emails that it names come from its own list in the code. An unknown name in the value is reported without repeating it, as it could be a password typed in the wrong place.
- A test runs setup with a quotation mark missing before a known password, and one with a password in the place of an email. Both must fail, create nobody, and not show the password anywhere in the output.
- On AWS, the person running setup puts this value in a secret in Secrets Manager by hand, not through Terraform, whose state file would keep it. A separate one-off task in `infra/` reads it. Afterwards they delete the secret. This step belongs in the go-live list.
- Each environment has its own database, logins and setup passwords. The build and the tests can't reach production.

## Targets
| What | Target | How to test it |
| --- | --- | --- |
| User list, change log page, saves | 95% of calls in under 500 ms | Load test in `e2e/` with 30 people at once and 100,000 log entries |
| Each sign-in step | 95% in under 2 s; the password calculation is slow on purpose | Load test with 10 sign-ins at once; none may get 503 |
| Many wrong tries at once | A signed-in admin's user list answers in under 2 s; the account is locked once, with one log entry; a correct password during the lock is refused | Load test with 300 wrong tries at once for one email, and again with 300 unknown emails for the user list |
| CSV of the change log | 100,000 entries in under 10 s | Download in the load test |
| Time it may be down | At most 4 hours a month | An outside check on the app's address, with an alarm |
| Data that may be lost | At most the last 15 minutes; backups kept 7 days | Restore a backup into the test environment before go-live |

## What I assumed
- 30 users, at most 30 at once, and at most 100,000 log entries over the next years, later modules included.
- The first release of Bench Tracker is this one, so no real data exists yet.
- `infra/` matches our standards. The sizes in the cost estimate must be compared with it.
- A wrong code while setting up the authenticator doesn't count towards the lock: the person sees the key on that screen, so there is nothing to guess.
- A recovery code page that is closed too early can't be shown again. Another admin resets the authenticator, or the user keeps working with the app on the phone.
- The log keeps the names as they were at the time of the change. The filter uses the user's id, so it still finds a renamed person.
- Users are sorted by name in the server with the language rules of Java, so that "Chloé" stands in its right place in both the list and the CSV.
- 4 calculations at once and 50 waiting tries for each copy are starting values. Nothing was measured yet; the load test sets them.
- "The app is busy" isn't in the prototype. It appears where the other messages of the same screen stand.
- A new email is saved without spaces around it and in small letters.

## Not needed now
- A cache, a queue, a search engine or a second service: one database answers 30 people easily.
- An index for the change log filters: 100,000 rows are read fast enough. The load test shows if that changes.
- Email sending (SES): no email is sent.
- A call for one single user: the edit screen uses the list.
- Showing or ending a lock for the admin: nobody can unlock early.
- Automatic deletion of old data: the plan requires that before any real person's data is used.

## Requirements
| Requirement | How it's met |
| --- | --- |
| REQ-1 | The starter's sign-in; one error and one message for every refused try, with the same amount of work. Only a try that wasn't checked, because the app is busy, says so |
| REQ-2 | The code step after the password; setup is forced before any other page, by the server |
| REQ-3 | 10 codes stored hashed, returned once by the setup call; each is used up while the user's row is locked |
| REQ-4 | `reset-authenticator`: removes both, ends sign-ins, keeps the password, refuses the own account |
| REQ-5 | The starter's sign-out; the screen's data is emptied and answers aren't stored |
| REQ-6 | The starter's 30-minute session, checked by the server; no screen refreshes on a timer |
| REQ-7 | One count and one end time per user, checked and counted in a short transaction with a row lock at the password and code steps, after the slow calculation; no call clears them |
| REQ-8 | The new password step; until it is done the server refuses everything but sign-out. No end date for temporary passwords |
| REQ-9 | Home page with name and role from the "who am I" call; the links show for the admin only |
| REQ-10 | "Admin only" in `SecurityConfig` for every user and log call, both CSV files included; the "not allowed" page for others |
| REQ-11 | `GET /api/team`, all on one page; its own message when loading fails |
| REQ-12 | `POST /api/team` with checked input; a unique index on the email in small letters stops a second user |
| REQ-13 | `PATCH /api/team/{id}`; a changed name alone doesn't sign anyone out |
| REQ-14 | `deactivate`, which ends all sign-ins in the same transaction; a second call changes and logs nothing |
| REQ-15 | `reactivate`, which changes only the status; a second call changes and logs nothing |
| REQ-16 | `temporary-password`; refuses the own account and short passwords before anything changes |
| REQ-17 | All sign-ins of the user end in the same transaction as the change; email sending isn't set up |
| REQ-18 | The check for a remaining active admin, with all active admins locked |
| REQ-19 | No call and no button to delete; the app's database login may not delete users |
| REQ-20 | Hashes only; no secret in answers, logs, `History` or CSV; tests search all of these, and setup's output, also after a badly typed `SETUP_PASSWORDS` |
| REQ-21 | `History` writes in the same transaction as the change; if it fails, the change is undone and the admin sees an error |
| REQ-22 | `GET /api/history`, newest first, 50 a page; the browser shows local time |
| REQ-23 | The filters of `GET /api/history`; the browser turns local days into moments; wrong dates are refused |
| REQ-24 | `GET /api/history/csv` with the applied filter; times such as `2026-12-25T09:00:00Z` under "Time (UTC)" |
| REQ-25 | `GET /api/team/csv`, made from the same query as the list |
| REQ-26 | `CsvDownload` makes every cell safe, quotes it and marks the file as UTF-8 |
| REQ-27 | No call to change an entry; the app's database login may only read and add entries |
| REQ-28 | `History` and `CsvDownload` know nothing about users; a test uses each with a made-up kind and list |
| REQ-29 | The setup command with passwords from outside; it does nothing when users exist |
| REQ-30 | No register page and no such call; adding a user needs an admin |
| REQ-31 | The prototype's layout, with tables as cards on phones; tests at 360 px; a failed connection always shows a message |
