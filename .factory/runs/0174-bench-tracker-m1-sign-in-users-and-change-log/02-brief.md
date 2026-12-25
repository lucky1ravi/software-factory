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

## Questions
1. Keep the authenticator-app code at sign-in? (suggested: yes, for everyone, with 10 recovery codes; the admin can reset it for a lost phone)
2. What happens after failed sign-ins? (suggested: 5 wrong tries lock the account for 15 minutes; no early unlock)
3. When does a sign-in end by itself? (suggested: after 30 minutes without use)
4. What are the password rules? (suggested: at least 12 characters; the admin types the temporary one, which works until replaced; users change their password only when given a temporary one)
5. When the admin changes a signed-in person's role, email or password, what happens? (suggested: that person is signed out at once; nobody is sent a message)
6. Which sample users are set up, and how is a locked-out admin helped? (suggested: 2 admins, so one can help the other, 3 recruiters and 3 delivery managers, one of them deactivated, all with made-up @example.com addresses)
7. Besides changes to users and passwords (never showing the password), what goes in the log? (suggested: sign-in resets and account locks; not sign-ins or downloads)
8. How does the change log list work? (suggested: newest first, 50 per page; filter by a from and to date, the person who made the change, and kind of record; download holds all filtered entries; times in the viewer's local time, UTC in CSV)
9. What do recruiters and delivery managers see in M1? (suggested: a home page with their name, role and sign-out)
10. Which devices must work? (suggested: current browsers on computers and on phones from 360 px wide; online only)
