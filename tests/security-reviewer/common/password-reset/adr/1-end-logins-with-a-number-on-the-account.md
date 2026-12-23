# 1. End all logins of an account with a number that every call checks

Status: proposed

## Context
REQ-8 says that a reset logs out all devices at once, and that their next action isn't carried out. Today a password change leaves open logins alone, and that must stay so for the normal change. Deactivating a staff member already ends their session at once, but it closes the account, which a reset must not do.

The code map doesn't say how the app keeps a login. The decision touches every call that needs a login, for customers, staff and admins, so it's expensive to change later. The app runs as one copy, for about 5,000 accounts.

## Decision
Each account has a number, `session_version`. A login remembers the number that the account had when it started. Every call that needs a login compares the two, and an older number counts as not logged in. A reset raises the number in the same transaction that changes the password. The normal password change doesn't raise it.

## Alternatives considered
The costs are what each option adds to the hosting.

| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| A number on the account (chosen) | 0 | A call that skips the check stays open | Chosen |
| Keep all logins in a database table, and delete those of the account | 0 | Everyone has to log in again at the switch, and the way of logging in changes | It would also allow a list of devices, but no requirement asks for one. It's a much larger change |
| Keep a list of open logins in the memory of the app, and end those of the account | 0 | The list is lost at a restart. If logins survive a restart, they can't be ended any more | Simple, but only safe if logins are server sessions, which we don't know |
| Let logins run out after a few minutes and renew them | 0 | An old login works for some minutes more | REQ-8 says at once |

## Consequences
- Good: all devices are out as soon as the password is saved, also after a restart of the app.
- Good: it works with server sessions and with signed tokens, and nobody is logged out when the new version starts.
- Good: logging out after a normal password change, which is planned for later, needs only the same step there.
- Bad: every call that needs a login reads the account from the database, unless the app does that already.
- Bad: it ends all logins of an account or none. A single device can't be logged out this way.
- Bad: connections for live updates stay open after their first check, so the reset has to close them separately.
