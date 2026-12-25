# Bench Tracker M1: sign-in, users and change log

## Goal
About 30 staff of one made-up company sign in to a new web app; the admin manages users and sees who changed what. Later modules reuse the change log and CSV download.

## What we know
- Roles: recruiter, delivery manager, admin; one per user.
- Admin adds, edits, deactivates and reactivates users and sets temporary passwords; no email is sent.
- Temporary passwords must be changed at first sign-in; no self sign-up.
- Repeated failed sign-ins are slowed or locked.
- Deactivation removes access at once; the last active admin stays active and admin.
- Users and log entries are never deleted; entries are never edited.
- Only the admin sees users and the log. Both download as CSV.
- The ready-made starting app also asks for an authenticator code at sign-in.

## Decisions
1. Authenticator code at sign-in for everyone, with 10 recovery codes; the admin can reset it for a lost phone.
2. 5 wrong tries lock the account for 15 minutes; no early unlock.
3. A sign-in ends after 30 minutes without use.
4. Passwords have at least 12 characters. The admin types the temporary one, which works until replaced. Users change their password only when given a temporary one.
5. A change of role, email or password by the admin signs that person out at once; no message is sent.
6. Sample users: 2 admins, 3 recruiters, 3 delivery managers, one of them deactivated, all made up with example.com addresses.
7. The log holds changes to users and passwords (never the password), sign-in resets and account locks; not sign-ins or downloads.
8. Change log: newest first, 50 per page; filters for from and to date, person who made the change, and kind of record; download holds all filtered entries; local time on screen, UTC in CSV.
9. Recruiters and delivery managers see a home page with name, role and sign-out.
10. Current browsers on computers and phones from 360 px wide; online only.
