# Notes on the prototype

## What I chose
- Name and look: "Bench Tracker", white with one petrol colour. No company name or brand was given.
- Sample users: 30. They are the 8 that setup creates plus 22 added later, so the list and the log are full. The log has 120 entries.
- Sample sign-in: the sign-in fields are filled in. The authenticator and six-digit code is 482913. A wrong password or code is refused, and 5 wrong tries lock the sample account. Time does not pass, so the lock lasts until the page is reloaded or another screen is picked from the dark bar.
- A new password is typed once, with no "repeat password" field.
- Deactivating a user and resetting an authenticator ask for confirmation first.
- On your own account, the temporary password and reset controls are replaced by a short reason.
- The "Sign-in ended" page does not say whether time ran out or the account was changed.
- Downloads save no real file. A message says what the file would hold.
- A lost connection is shown on sign-in, adding a user and the CSV download.
- Picking a screen or role in the dark bar starts the sample data again.

## Not in the prototype
- REQ-20: passwords are stored hashed and kept out of logs and files; it happens on the server.
- REQ-21: every change is recorded; the log screen shows the result, and a failed log write is not shown.
- REQ-26: formula cells in CSV files are made harmless; no real file is made.
- REQ-27: log entries cannot be changed; the screen offers no edit or delete, and the server part is not shown.
- REQ-28: shared change logging and CSV download; this is in the code.
- REQ-29: setup of the first admins and sample users; it happens once, outside the app.
- The real 30-minute timer and 15-minute lock timer.

## Changes
- First version.
- User list and log: buttons, tags, roles and field names no longer break, and Status and Action have fixed room.
- Edit user: each message now shows under its own button and scrolls into view.
- Phone: more room for the recovery code numbers and for card values; emails break before the "@".
- Change log: 3 account locks, and recent entries are a mix of other changes. Still 120 entries.
