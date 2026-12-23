# 1. End all logins of an account with a number on the account

Status: proposed

## Context
REQ-8 says that a password change with a link logs out all devices at once, for customers, staff and admins. Today, only deactivating a staff member ends a session. A normal password change must still leave sessions open.

The code map doesn't say whether the app keeps sessions on the server or uses signed login tokens. The answer must work with both. One copy of the app runs, for an assumed 5,000 accounts.

## Decision
Each account has a number, `login_version`. A login remembers the number that was read together with the password. Every call that needs a login compares the two, and refuses an older login with 401 and the reason `PASSWORD_CHANGED`. A reset with a link raises the number in the same transaction that saves the new password. A normal password change leaves it alone.

After the change, the app also closes the live connections of the account.

## Alternatives considered
| Option | Cost a month | Risk | Why not |
| --- | --- | --- | --- |
| Keep a list of open sessions in the app's memory and end those of the account | US$0 | A login with the old password that finishes during the change can be missed | The least work if the app has sessions on the server, but it doesn't work with signed tokens, and it can't be saved together with the password |
| Save every login as a row in the database and delete the rows of the account | US$0 | Changes how everyone logs in, and probably logs everyone out once | It could also show people their devices and end a single one, but no requirement asks for that |

## Consequences
- Good: the new password and the logout are saved together, or neither is.
- Good: it works on any number of devices, after a restart, and later with more than one copy of the app.
- Good: "Log out all devices after a normal password change too", which is planned for later, needs only the same step there.
- Bad: every call that needs a login reads the account from the database, if it doesn't do that already. That is one quick read by key.
- Bad: it ends all logins or none. It can't log out a single device.
- Bad: live connections don't pass through this check once they're open, so they must be closed separately. With two copies of the app, closing them must reach both.
