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

## Decisions
1. A link works for 60 minutes and for one password change. A newer link makes older ones invalid. An expired, used or replaced link changes nothing, and the page says to ask for a new one.
2. Customers, staff and admins follow the same steps, without approval.
3. After a change with a link, all devices are logged out at once, and the person logs in with the new password. A staff member's current customer keeps their place in the queue.
4. If no account has the address, the page shows the same message as always, and no email is sent.
5. A deactivated account can't use this. The page shows the same message, no email is sent, and the account stays deactivated.
6. At most 5 links per hour can be requested for each address.
7. A new password follows today's registration rules and is typed twice. If it's refused, the page says why, and the link still works.
8. Whoever runs the app switches email on before this is used. While it's off, the page says that a reset by email isn't available. If sending fails, the page shows the usual message, the failure is recorded for whoever runs the app, and the person can ask again.
9. The account's owner gets an email when the password was changed. For staff, the organization admin gets one too.
10. Left out for now: help for people who can't open their mailbox or registered a wrong address, confirming email addresses, a limit on wrong passwords at login, and reset by SMS. The normal password change for people who are logged in stays as it is.
