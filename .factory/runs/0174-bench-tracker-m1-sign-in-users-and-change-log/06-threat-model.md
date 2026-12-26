# Threats: Bench Tracker M1, sign-in, users and change log

## In short
This second look finds the design safe enough to build: both earlier holes, the stalled app and passwords in the setup log, are closed on paper. What is left is Low, mostly that a stranger can get in the way of signing in, by flooding it or by locking known accounts. The starter's code was not there to read, and nothing was run or measured.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| Sign in with password (starter's call, changed) | Anyone | Accounts, lock count, sign-ins | 1, 2 |
| Authenticator or recovery code (starter's call, changed) | A person whose password was just accepted | Sign-ins, recovery codes, lock count | 5 |
| New password (starter's call, changed) | A person signing in with a temporary password | Password hash | None: needs the accepted temporary password, checked again under the lock |
| Authenticator setup, start and confirm (starter's calls, changed) | A person signing in without an authenticator | Authenticator key, recovery codes | 4 |
| `GET /api/team`* | Admin | All users | None: admin only, one company |
| `POST /api/team`* | Admin | New users | 3 |
| `PATCH /api/team/{id}`* | Admin | Name, email, role | 3 |
| `POST /api/team/{id}/deactivate`* | Admin | Access of a user | None: admin only, last admin protected, logged |
| `POST /api/team/{id}/reactivate`* | Admin | Access of a user | None: admin only, old sign-ins stay ended |
| `POST /api/team/{id}/temporary-password`* | Admin, not for themselves | Password of a user | None: admin only, ends sign-ins, logged |
| `POST /api/team/{id}/reset-authenticator`* | Admin, not for themselves | Authenticator of a user | None: admin only, ends sign-ins, logged |
| `GET /api/team/csv`* | Admin | Names, emails, roles | None: admin only, cells made harmless |
| `GET /api/history`* `?from&before&who&kind&page` | Admin | Change log | 3 |
| `GET /api/history/csv`* `?from&before&who&kind` | Admin | Change log as a file | None: admin only, cells made harmless |
| Sign out and "who am I" (starter's calls) | A person signing in or signed in | Own sign-in, name, role | None: own data only |
| Password reset by email, company login (starter) | Nobody, not set up | Accounts | None: stay off |
| Setup command and `SETUP_PASSWORDS` | The person running setup | All first accounts | 4 |
| Program log | Our own team | Errors, user ids | None: no passwords, request bodies, typed emails or setup values |
| Table `account` | The app, our own team | Users, hashes, authenticator keys | None: hashes only, key protected as today |
| Table `history` | The app, our own team | Who changed what, names, emails | 3 |
| Downloaded CSV files | Whoever gets the file | Names, emails, changes | None: admin's own download, as required |

## Threats

### 1. Low: A flood of sign-in tries keeps others from signing in while it lasts
- Where: Sign in with password; "How a password is checked", step 1
- Kind: Block the service
- How: A script sends sign-in tries with made-up emails without pause. It fills the calculation places and the waiting places, so staff who try to sign in, and an admin who sets a password, mostly get "The app is busy". People already signed in keep working, nothing is counted or shown, and it ends when the flood ends. The product owner should think about a limit for each sender's address before real use.
- Fix: None now.
- Test: None.

### 2. Low: Anyone who knows the emails can keep accounts locked
- Where: Sign in with password; REQ-7
- Kind: Block the service
- How: A script makes 5 wrong tries for each admin's email every 15 minutes. Neither admin can sign in, nobody can unlock them, and each lock adds a log entry. A person decided this rule ("no early unlock"), so it is not a fault of the design. The product owner should think about it again before real use.
- Fix: None now.
- Test: None.

### 3. Low: An admin can appear in the log under another person's name
- Where: `PATCH /api/team/{id}`, `POST /api/team`, table `history` (`who_name`)
- Kind: Deny an action
- How: An admin renames themselves to the other admin's name, or to "System", makes changes and renames back. The log screen and CSV show only the name. The renames are logged too, so a careful reader can still find out who it was.
- Fix: For a person, `who_name` holds name and email, such as "Asha Rao (asha@example.com)", and the name "System" is refused.
- Test: Given two admins with the same name, when one changes a user, then the entry shows that admin's email.

### 4. Low: Unused temporary passwords open accounts for as long as they are unused
- Where: Setup command; authenticator setup
- Kind: Fake identity
- How: Until a user first signs in, their account has no authenticator. Anyone who learns the temporary password, at any later time, sets their own password and authenticator. If setup was given one password for all 8, a sample user who knows it can take an admin account. A person decided that temporary passwords don't expire; the product owner should think about it again before real use.
- Fix: Setup refuses `SETUP_PASSWORDS` in which two users have the same password. The go-live list says that both admins sign in right after setup.
- Test: Given two users with the same supplied password, when setup runs, then nobody is created.

### 5. Low: A seen authenticator code may work a second time
- Where: Authenticator or recovery code
- Kind: Fake identity
- How: Someone who already knows a password watches the user type the code and enters it within its short time of validity. The design doesn't say that a used code is refused, and the starter's code was not there to check.
- Fix: The build checks that the starter keeps the time step of the last accepted code and refuses that step and older ones, and adds this if missing.
- Test: Given a code that just signed a user in, when it is entered again in a second sign-in, then it is refused.

## Handled well
- The slow password calculation holds no database connection or row lock, and only a few run at once. The short transaction afterwards checks the lock, the email and the hash again.
- A failed try, its count and the lock are committed although the answer is an error, and the count goes to zero only after a complete sign-in.
- Every change of role, email or password, each reset and deactivation ends all sign-ins, half-finished ones included, in the same transaction.
- Setup reads `SETUP_PASSWORDS` as plain text and never repeats any part of it, also when it can't be read.
- The app's database login can only read and add log rows, and a change that can't be logged is undone.
