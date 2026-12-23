# Threats: choose a new password by yourself

## In short
The design is safe enough to build: no High or Medium threat is left, and counting requests for each sender in the database keeps the limit exact. The point the approver should still think about is that addresses aren't confirmed, so a wrongly registered address gives a stranger the account.

## Ways in
| Way in | Who can use it | What it reaches | Threats |
| --- | --- | --- | --- |
| `GET /api/auth/password-reset` | Everyone | Whether a reset by email is available | None: nothing private |
| `POST /api/auth/password-reset` | Everyone | Counts of senders, work in the background, new links, emails | 1, 2, 3, 4, 7 |
| `POST /api/auth/password-reset/check` | Whoever has the link | Whether the link works | None: 32 random bytes can't be guessed, and every refusal looks the same |
| `POST /api/auth/password-reset/confirm` | Whoever has the link | Password, logins, the queue | 5, 6 |
| Every existing call that needs a login (changed) | People who are logged in | All that their role allows | None: an older login is refused, also in counter actions under the queue lock |
| The existing normal password change, and any other call that changes how someone logs in (changed) | People who are logged in | Password and other ways to log in | 5 |
| Live connections (WebSocket) | People who are logged in | Live updates | None: closed at the reset, and opened again only with a valid login |
| Login page, page to ask for a link, page to choose a password | Everyone | The calls above | None: no text from one person is shown to another |
| Link in the email | Whoever can read the email | The page to choose a password | 1, 5 |
| Notices to owner and admin | The app sends them | Owner's and admin's mailbox, staff member's name | None: only to the owner and the admin of the same organization, with no password or link |
| Work at midnight | Runs by itself | Old links and old counts of senders | None: deletes only old rows |
| Sending `DUE` notices at start | Runs by itself | Notices | None: at worst a notice comes twice |
| Table `password_reset_link` | The app, our own team | Who asked for a link, and when | 6 |
| Table `password_reset_sender` | The app, our own team | Network addresses of recent requests | None: no account or email address in it, and rows last about a day at most |
| Column `login_version` | The app, our own team | Which logins still count | None: a number that gives no access |
| Log of failed emails | Whoever runs the app | Account numbers, times, reasons | None: no link, password or address |
| Settings for email, the public address, the proxy and the limit | Whoever runs the app | Where links point, how emails leave, who counts as a sender | 3 |

## Threats

### 1. Low: A wrongly registered address gives a stranger the account
- Where: `POST /api/auth/password-reset`, and email in general
- Kind: Gain rights
- How: Addresses aren't confirmed. If someone typed another person's address at registration, that person can now reset the password and see the appointments, or run the organization if it's an admin. Once email is on, the other notifications may reach them too. The requirements leave confirming addresses out of scope. The approver should think about this again, because hospitals use the app.
- Fix: Nothing in this work. Plan the confirming of email addresses.
- Test: None until it's planned.

### 2. Low: A bot with many addresses can still disturb reset emails
- Where: `POST /api/auth/password-reset`
- Kind: Block the service
- How: A bot that uses very many network addresses stays under the limit for each sender and can fill the line, so that real requests are dropped. It can also register accounts with other people's addresses and have up to 5 links an hour sent to each. This takes much effort, and the design names the first part as accepted.
- Fix: Nothing now. Watch the log for a full line, and add a captcha if it happens.
- Test: None until it's planned.

### 3. Low: People who share an address also share the limit
- Where: `POST /api/auth/password-reset`, the setting that names the proxy
- Kind: Block the service
- How: Someone in the same hospital network sends 30 requests every 10 minutes, and nobody else there can ask for a link. If there is a proxy and whoever runs the app didn't name it, any visitor can do this to everyone. Only asking for a link stops, and the design tells whoever runs the app to name the proxy.
- Fix: When a forwarding header arrives from a connection that isn't the named proxy, write one warning to the log, without repeating it for every request.
- Test: Given no named proxy, when a request arrives with a forwarding header, then the log warns that a proxy may be missing from the settings, and the limit still counts the connection's address.

### 4. Low: Refused requests still make the database work
- Where: `POST /api/auth/password-reset`, table `password_reset_sender`
- Kind: Block the service
- How: A bot sends very many requests at once from one address. Each one, also a refused one, waits for the lock on the same row while it holds a database connection, and removes old rows. A heavy flood could use up the connections that the rest of the app needs. It takes much traffic, and each wait is short.
- Fix: First read the sender's row without a lock, and answer 429 at once if its 10 minutes are still running and it has reached the limit. Lock and count only otherwise.
- Test: Given a sender at the limit and its row locked by a test, when that sender asks again, then it gets 429 without waiting.

### 5. Low: An open link survives a normal password change
- Where: The existing normal password change, table `password_reset_link`
- Kind: Gain rights
- How: Someone who got hold of a link, for example from a forwarded email, can still use it for up to 60 minutes after the owner changed the password the normal way.
- Fix: The normal password change sets `ended_at` on the account's open links, in the same transaction. The requirements don't forbid it.
- Test: Given an open link, when the owner changes the password the normal way, then the link answers 410.

### 6. Low: Little shows later that a password was reset
- Where: `POST /api/auth/password-reset/confirm`, table `password_reset_link`
- Kind: Deny an action
- How: Someone with access to another person's mailbox resets the password, acts as that person and deletes the notice. The link is deleted after 1 to 2 days, and the log records only failed emails. A hospital then can't show when the password was changed.
- Fix: Write one log entry for each saved reset, with the time, the account's number and the sender's network address, without the link or the password. The data model then has to say that this address is logged.
- Test: Given a saved reset, then the log has one such entry, without the secret of the link.

### 7. Low: The design doesn't say which spelling of the address gets the link
- Where: `POST /api/auth/password-reset`
- Kind: Gain rights
- How: If login treats different spellings as the same address, a stranger could type a look-alike of someone's address that matches their account. If the email went to the typed text, the stranger would get the link.
- Fix: Send the link to the address saved on the account, never to the text from the request.
- Test: Given an account that is found with another spelling of its address, when a link is requested that way, then the email goes to the saved address.

## Handled well
- Every call that changes how someone logs in locks the account, reads it again and checks the login number before it saves.
- The limit for each sender is counted under a lock in the database, before the waiting line, and a forwarding header counts only from our own named proxy.
- The answer goes out before the app looks for the account, so text and time don't show who has one.
- The link is built from a fixed public address, only the hash of its secret is saved, and the secret stands after `#` and is never logged.
- The new password, the login number, the end of the link and the customer's return are saved in one transaction, after checking the link again under the lock.
