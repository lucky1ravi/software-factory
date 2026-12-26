# Threats: Bench Tracker M1, sign-in, users and change log

## In short
The design protects accounts, admin rights and the change log well. The main hole is that a stranger can stall the whole app with many sign-in tries at once, because each try holds a database row and connection during the slow password calculation. A badly typed setup secret could also put temporary passwords into the program log.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Sign in with password (starter's call, changed) | Anyone | Accounts, lock count, sign-ins | 1, 3 |
| Authenticator or recovery code (starter's call, changed) | A person whose password was just accepted | Sign-ins, recovery codes, lock count | 6 |
| New password (starter's call, changed) | A person signing in with a temporary password | Password hash | None: needs the accepted temporary password |
| Authenticator setup, start and confirm (starter's calls, changed) | A person signing in without an authenticator | Authenticator key, recovery codes | 5 |
| `GET /api/team*` | Admin | All users | None: admin only, one company |
| `POST /api/team*` | Admin | New users | 4 |
| `PATCH /api/team/{id}*` | Admin | Name, email, role | 4 |
| `POST /api/team/{id}/deactivate*` | Admin | Access of a user | None: admin only, last admin protected, logged |
| `POST /api/team/{id}/reactivate*` | Admin | Access of a user | None: admin only, old sign-ins stay ended |
| `POST /api/team/{id}/temporary-password*` | Admin, not for themselves | Password of a user | None: admin only, ends sign-ins, logged |
| `POST /api/team/{id}/reset-authenticator*` | Admin, not for themselves | Authenticator of a user | None: admin only, ends sign-ins, logged |
| `GET /api/team/csv*` | Admin | Names, emails, roles | None: admin only, cells made harmless |
| `GET /api/history*` | Admin | Change log | 4 |
| `GET /api/history/csv*` | Admin | Change log as a file | None: admin only, cells made harmless |
| Sign out and "who am I" (starter's calls) | A person signing in or signed in | Own sign-in, name, role | None: own data only |
| Password reset by email, company login (starter) | Nobody, not set up | Accounts | None: stay off |
| Setup command and `SETUP_PASSWORDS` | The person running setup | All first accounts | 2, 5 |
| Program log | Our own team | Errors, user ids | 2 |
| Table `account` | The app, our own team | Users, hashes, authenticator keys | None: hashes only, key protected as today |
| Table `history` | The app, our own team | Who changed what, names, emails | 4 |
| Downloaded CSV files | Whoever gets the file | Names, emails, changes | None: admin's own download, as required |

## Threats

### 1. High: A stranger can stall the whole app with sign-in tries
- Where: Sign in with password; "Main flow" and "Easy to get wrong" ("The user's row is locked while a try is checked")
- Kind: Block the service
- How: Someone who knows one work email sends a few hundred sign-in requests at once. Each takes a database connection and waits for the same row, while the one that holds it does the deliberately slow password calculation. The connection pool fills, and signed-in users' pages and saves wait or fail; locked accounts still cost a calculation, so the lock doesn't stop it. Unknown emails also use up the processor of the single small copy. This follows from the design and was not measured.
- Fix: Read the hash without a lock and do the password calculation with no transaction or database connection held. Then, in a short transaction, lock the row, check again the lock, active and that the hash is unchanged, and count or accept. Each app copy runs only a small fixed number of password calculations at once (such as 4, set by the load test); a further try waits at most 2 seconds without a database connection, then gets 503, is not counted, and the screen says to try again.
- Test: Given 300 wrong tries at once for one email, when a signed-in admin opens the user list during them, then it answers within 2 seconds, the account is locked once, and a correct password during the lock is refused.

### 2. Medium: A typing mistake in the setup secret can put passwords in the log
- Where: "Setting up the users", `SETUP_PASSWORDS`
- Kind: See data
- How: The person running setup types the JSON by hand and leaves out a quotation mark. The JSON reader's error can quote the text it could not read, which can be a password, and Spring logs a failed start with the whole error. Someone who reads the AWS logs gets the password, likely used again on the next run, and signs in to that account, an admin's included, adding their own authenticator.
- Fix: Setup catches every error from reading `SETUP_PASSWORDS` and reports only "SETUP_PASSWORDS is not valid JSON", without the reader's message or cause. It never logs the value.
- Test: Given a `SETUP_PASSWORDS` with a quotation mark missing before a known password, when setup runs, then it fails, creates nobody, and its whole output doesn't contain that password.

### 3. Low: Anyone who knows the emails can keep accounts locked
- Where: Sign in with password; REQ-7
- Kind: Block the service
- How: A script makes 5 wrong tries for each admin's email every 15 minutes. Neither admin can sign in, nobody can unlock them, and each lock adds a log entry. A person decided this rule ("no early unlock"), so it is not a fault of the design. The product owner should think about it again before real use.
- Fix: None now.
- Test: None.

### 4. Low: An admin can appear in the log under another person's name
- Where: `PATCH /api/team/{id}`, `POST /api/team`, table `history` (`who_name`)
- Kind: Deny an action
- How: An admin renames themselves to the other admin's name, or to "System", makes changes and renames back. The log screen and CSV show only the name. The renames are logged too, so a careful reader can still find out who it was.
- Fix: For a person, `who_name` holds name and email, such as "Asha Rao (asha@example.com)", and the name "System" is refused.
- Test: Given two admins with the same name, when one changes a user, then the entry shows that admin's email.

### 5. Low: Unused temporary passwords open accounts for as long as they are unused
- Where: Setup command; authenticator setup
- Kind: Fake identity
- How: Until a user first signs in, their account has no authenticator. Anyone who learns the temporary password, at any later time, sets their own password and authenticator. If setup was given one password for all 8, a sample user who knows it can take an admin account. A person decided that temporary passwords don't expire; the product owner should think about it again before real use.
- Fix: Setup refuses `SETUP_PASSWORDS` in which two users have the same password. The go-live list says that both admins sign in right after setup.
- Test: Given two users with the same supplied password, when setup runs, then nobody is created.

### 6. Low: A seen authenticator code may work a second time
- Where: Authenticator or recovery code
- Kind: Fake identity
- How: Someone who already knows a password watches the user type the code and enters it within its short time of validity. The design doesn't say that a used code is refused, and the starter's code was not there to check.
- Fix: The build checks that the starter keeps the time step of the last accepted code and refuses that step and older ones, and adds this if missing.
- Test: Given a code that just signed a user in, when it is entered again in a second sign-in, then it is refused.

## Handled well
- A failed try, its count and the lock are committed although the answer is an error, and the count goes to zero only after a complete sign-in.
- Every change of role, email or password, each reset and deactivation ends all sign-ins, half-finished ones included, in the same transaction.
- Changes in user management lock all active admins first and check again that the acting person is still an active admin.
- The app's database login can only read and add log rows, and a change that can't be logged is undone.
- `CsvDownload` is the only place that writes CSV and makes every cell harmless.
