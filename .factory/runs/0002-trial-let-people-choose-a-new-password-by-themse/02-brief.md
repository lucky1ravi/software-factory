# Choose a new password by yourself

## Goal
Customers, staff and admins of smart-queue who forgot their password choose a new one themselves, with a link sent by email. Today they are locked out and nobody can help them.

## What we know
- Customers, staff and admins all need this.
- The link is sent by email.
- It has to be safe, because hospitals use the app.
- The app has no password reset today.
- Email is possible, but switched off by default.
- Email addresses are not confirmed, so an account can have a wrong one.
- Changing a password doesn't end open sessions today.
- Deactivating a staff member ends their session at once.
- Walk-in customers have no account, so this doesn't concern them.
- One installation serves many organizations, and nobody stands above them.
- No date was given.

## What conflicts
- Nothing.

## Questions
1. How long does a link work, and how often? (suggested: 30 minutes, for one password change. A newer link makes older ones invalid. An expired, used or replaced link changes nothing, and the page says to ask for a new one.)
2. Do staff and admins follow the same steps as customers, or does someone have to approve it? (suggested: the same steps for everyone, without approval.)
3. What happens to devices that are still logged in when the password is changed with a link? (suggested: all of them are logged out at once, and the person logs in with the new password. A staff member's current customer keeps their place in the queue.)
4. What does the page say if no account has the email address? (suggested: the same message as always, "If this address has an account, we have sent a link". No email is sent, so nobody can find out who has an account.)
5. Can someone with a deactivated account use this? (suggested: no. They see the same message, get no email, and the account stays deactivated.)
6. How many links can be requested for one address? (suggested: 3 per hour. After that, the page shows the same message, but no email is sent.)
7. What must a new password look like? (suggested: the same rules as at registration today, typed twice. If it's refused, the page says why, and the link still works.)
8. Email is off by default. Will whoever runs the app switch it on, and what do people see while it's off or sending fails? (suggested: they switch it on before this is used. While it's off, the page says that a reset by email isn't available. If sending fails, the page shows the usual message, the failure is recorded for whoever runs the app, and the person can ask again.)
9. Who is told that a password was changed? (suggested: only the account's owner, with one email right after the change. Admins aren't told.)
10. What do we leave out for now? (suggested: help for people who can't open their mailbox or registered a wrong address, confirming email addresses, a limit on wrong passwords at login, and reset by SMS. The normal password change for people who are logged in stays as it is.)
