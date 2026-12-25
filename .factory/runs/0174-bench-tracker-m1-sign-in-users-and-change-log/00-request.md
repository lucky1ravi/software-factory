# Bench Tracker M1: sign-in, users and change log

### What do you want?

Start "Bench Tracker", a new web app with a database, for about 30 staff of one made-up services company. It will later hold positions, candidates and employees between projects. Nothing exists yet. All data is made up.

Who needs it: every user signs in; the admin manages users and reads the change log.

What must happen:
- Sign in with work email and password, and sign out.
- Three roles: recruiter, delivery manager, admin. One role per user.
- The admin adds users, edits name, email and role, deactivates and reactivates them, and sets a temporary password. No email is sent.
- A change log records every change: who, which record, old and new value, when. The admin views it, filters it by date, user and kind of record, and downloads it.
- The user list and change log can be downloaded as CSV.
- Set up the first admin and made-up sample users.

Rules:
- No self sign-up. A temporary password must be changed at first sign-in.
- Passwords are stored hashed and never shown, logged or downloaded.
- Repeated failed sign-ins are slowed or locked for a time.
- A deactivated user loses access at once. The last active admin cannot be deactivated or given another role.
- Users are never deleted. Nobody can edit or delete change log entries.
- Only the admin sees user management and the change log; the server enforces this.
- CSV cells that a spreadsheet would run as a formula are made harmless.
- Make change logging and CSV download reusable: every later list and change uses them.

## Size, speed and personal data

- How many people will use it? About 30 staff
- What will it keep about people? Made-up names and work email of staff, and who changed what. Nothing about health, salary or identity numbers

### Which app is it about?

_No response_

### When do you need it?

_No response_

### New app name

Bench Tracker

### New app kind

Web app with sign-in and a database
