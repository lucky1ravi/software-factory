# Threats: choose a new password by yourself

## In short
The design is strong where reset links usually fail: the secret, the link's address, hiding who has an account, and ending old logins. Two holes remain to close: a normal password change that is under way during a reset can overwrite the new password, and a bot can fill the line for link requests so that real people get no email.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `GET /api/auth/password-reset` | Everyone | Whether a reset by email is available | None: nothing private |
| `POST /api/auth/password-reset` | Everyone | Work in the background, new links, emails | 2, 3, 6 |
| `POST /api/auth/password-reset/check` | Whoever has the link | Whether the link works | None: 32 random bytes can't be guessed, and every refusal looks the same |
| `POST /api/auth/password-reset/confirm` | Whoever has the link | Password, logins, the queue | 1, 3, 5 |
| Every existing call that needs a login (changed) | People who are logged in | All that their role allows, including the normal password change | 1, 4 |
| Live connections (WebSocket) | People who are logged in | Live updates | None: closed at the reset, and opened again only with a valid login |
| Login page, page to ask for a link, page to choose a password | Everyone | The calls above | None: no text from one person is shown to another |
| Link in the email | Whoever can read the email | The page to choose a password | 3, 4 |
| Notices to owner and admin | The app sends them | Owner's and admin's mailbox, staff member's name | None: only to the owner and the admin of the same organization, with no password or link |
| Work at midnight | Runs by itself | Old links | None: deletes only old rows |
| Sending `DUE` notices at start | Runs by itself | Notices | None: at worst a notice comes twice |
| Table `password_reset_link` | The app, our own team | Who asked for a link, and when | 5 |
| Column `login_version` | The app, our own team | Which logins still count | None: a number that gives no access |
| Log of failed emails | Whoever runs the app | Account numbers, times, reasons | None: no link, password or address |
| Settings for email and the public address | Whoever runs the app | Where links point and how emails leave | None: never taken from a request |

## Threats

### 1. Medium: A password change that is already under way can undo the reset
- Where: The existing normal password change, together with `POST /api/auth/password-reset/confirm`
- Kind: Change data
- How: Someone who knows the old password and is logged in sends the normal password change again and again while the owner resets. One call passes the login check and the check of the current password before the reset is saved, then waits for the lock on the account. After the reset it writes the intruder's password, so the intruder can log in again and the owner is locked out. The design says that this call locks the account, but not that it checks again under the lock.
- Fix: The normal password change takes the lock on the account first, then reads the account again and checks the login number and the current password before it saves. Any other existing call that changes how someone logs in does the same.
- Test: Given a password change from an old login that has passed the login check and is held before the lock, when a reset is saved first and the change then continues, then it answers 401, and the password from the reset still works.

### 2. Medium: A bot can stop reset emails for everyone
- Where: `POST /api/auth/password-reset`
- Kind: Block the service
- How: A bot sends requests for many made-up addresses, faster than the background threads handle them. The limited line fills, and the requests of real people are dropped while the page still says that a link was sent. Each dropped request also adds a log entry. Anyone can register, so the bot can also create accounts with other people's addresses and have 5 emails an hour sent to each, at our cost and to the harm of our name as a sender. The limit for each address stops neither.
- Fix: Before a request enters the line, count requests for each sender's network address in the app's memory, for example at most 30 in 10 minutes (many people in one hospital can share an address). Above that, answer 429 with the same text for every email address. Take the sender's address from a forwarding header only when our own proxy set it.
- Test: Given 30 requests from one sender in 10 minutes, when it sends the 31st, then the answer is 429 and nothing enters the line. A request from another sender for an active account still gets its email.

### 3. Low: A wrongly registered address gives a stranger the account
- Where: `POST /api/auth/password-reset`, and email in general
- Kind: Gain rights
- How: Addresses aren't confirmed. If someone typed another person's address at registration, that person can now reset the password and see the appointments, or run the organization if it's an admin. Once email is on, the other notifications may reach them too. The requirements leave confirming addresses out of scope. The approver should think about this again, because hospitals use the app.
- Fix: Nothing in this work. Plan the confirming of email addresses.
- Test: None until it's planned.

### 4. Low: An open link survives a normal password change
- Where: The existing normal password change, table `password_reset_link`
- Kind: Gain rights
- How: Someone who got hold of a link, for example from a forwarded email, can still use it for up to 60 minutes after the owner changed the password the normal way.
- Fix: The normal password change sets `ended_at` on the account's open links, in the same transaction. The requirements don't forbid it.
- Test: Given an open link, when the owner changes the password the normal way, then the link answers 410.

### 5. Low: Little shows later that a password was reset
- Where: `POST /api/auth/password-reset/confirm`, table `password_reset_link`
- Kind: Deny an action
- How: Someone with access to another person's mailbox resets the password, acts as that person and deletes the notice. The link is deleted after 1 to 2 days, and the log records only failed emails. A hospital then can't show when the password was changed.
- Fix: Write one log entry for each saved reset, with the time, the account's number and the sender's network address, without the link or the password.
- Test: Given a saved reset, then the log has one such entry, without the secret of the link.

### 6. Low: The design doesn't say which spelling of the address gets the link
- Where: `POST /api/auth/password-reset`
- Kind: Gain rights
- How: If login treats different spellings as the same address, a stranger could type a look-alike of someone's address that matches their account. If the email went to the typed text, the stranger would get the link.
- Fix: Send the link to the address saved on the account, never to the text from the request.
- Test: Given an account that is found with another spelling of its address, when a link is requested that way, then the email goes to the saved address.

## Handled well
- The link is built from a fixed public address, never from the request.
- Only the hash of the secret is saved, and the secret stands after `#` and is never logged.
- The answer goes out before the app looks for the account, so text and time don't show who has one.
- The new password, the login number, the end of the link and the customer's return are saved in one transaction, after checking the link again under the lock.
- A login keeps the number read together with the password, and counter actions check it again under the queue lock.
